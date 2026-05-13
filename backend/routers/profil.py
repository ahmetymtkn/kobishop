# İşletme profili rotaları: bilgileri getirme ve güncelleme.
# E-posta ve şifre bu endpoint üzerinden değiştirilemez (güvenlik).

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from database.db import get_db
from services.auth import aktif_isletme

profil_router = APIRouter(prefix="/profil", tags=["profil"])

class ProfilForm(BaseModel):
    isletme_adi: Optional[str] = ""
    telefon: Optional[str] = ""
    sehir: Optional[str] = ""
    sektor: Optional[str] = ""
    website: Optional[str] = ""
    instagram: Optional[str] = ""
    satis_linki: Optional[str] = ""
    diger_iletisim: Optional[str] = ""

@profil_router.get("/")
async def profil_getir(isletme_id: int = Depends(aktif_isletme)):
    # Hassas alanlar (sifre_hash) hariç profil bilgilerini döner.
    db = await get_db()
    cursor = await db.execute(
        "SELECT id, isletme_adi, email, telefon, sehir, sektor, website, instagram, satis_linki, diger_iletisim, kayit_tarihi FROM isletmeler WHERE id=?",
        (isletme_id,)
    )
    row = await cursor.fetchone()
    await db.close()
    return dict(row)

@profil_router.put("/")
async def profil_guncelle(form: ProfilForm, isletme_id: int = Depends(aktif_isletme)):
    # İletişim ve sosyal medya bilgilerini günceller; email/şifre bu rotadan değişmez.
    db = await get_db()
    await db.execute("""
        UPDATE isletmeler SET isletme_adi=?, telefon=?, sehir=?, sektor=?,
        website=?, instagram=?, satis_linki=?, diger_iletisim=? WHERE id=?
    """, (form.isletme_adi, form.telefon, form.sehir, form.sektor,
          form.website, form.instagram, form.satis_linki, form.diger_iletisim, isletme_id))
    await db.commit()
    await db.close()
    return {"mesaj": "Profil güncellendi"}
