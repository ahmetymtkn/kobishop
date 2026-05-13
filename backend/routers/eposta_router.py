# E-posta bağlantı rotası.
# IMAP bilgilerini doğrular, okunmamış mailleri çeker, AI ile özetler ve DB'ye kaydeder.

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from database.db import get_db
from services.auth import aktif_isletme
from services.ai_agent import eposta_ozetle
from services.imap_service import okunmamis_emailleri_cek, imap_sunucu_bul

eposta_router = APIRouter(prefix="/eposta", tags=["eposta"])

class EpostaForm(BaseModel):
    email: str
    sifre: str  # Gmail için Uygulama Şifresi gerekir (hesap şifresi değil)

@eposta_router.post("/baglan")
async def baglan(form: EpostaForm, isletme_id: int = Depends(aktif_isletme)):
    # 1. IMAP sunucusunu tespit et ve bağlantıyı test et
    # 2. Okunmamış mailleri AI ile özetle
    # 3. Bağlantı bilgilerini kaydet (arka plan döngüsü bu bilgileri kullanır)
    # 4. Mail varsa bildirim oluştur
    try:
        sunucu = imap_sunucu_bul(form.email)
        emailler = okunmamis_emailleri_cek(form.email, form.sifre, sunucu)
        ozet = await eposta_ozetle(emailler)
        db = await get_db()
        await db.execute("""
            INSERT INTO eposta_oturumlari (isletme_id, email, sifre, imap_sunucu)
            VALUES (?,?,?,?)
            ON CONFLICT(isletme_id) DO UPDATE SET email=excluded.email, sifre=excluded.sifre
        """, (isletme_id, form.email, form.sifre, sunucu))
        if emailler:
            await db.execute("""
                INSERT INTO bildirimler (isletme_id, kaynak, baslik, aciklama)
                VALUES (?, 'eposta', ?, ?)
            """, (isletme_id, f"{len(emailler)} yeni e-posta", ozet))
        await db.commit()
        await db.close()
        return {"mail_sayisi": len(emailler), "ozet": ozet}
    except ValueError as e:
        # IMAP bağlantı veya giriş hatası
        raise HTTPException(status_code=400, detail=str(e))
