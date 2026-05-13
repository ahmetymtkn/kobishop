# Kimlik doğrulama rotaları: kayıt ve giriş.
# Başarılı işlemlerde JWT token döner; frontend bunu localStorage'da saklar.

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.db import get_db
from services.auth import hash_sifre, sifre_dogrula, token_olustur

router = APIRouter(prefix="/auth", tags=["auth"])

class KayitForm(BaseModel):
    isletme_adi: str
    email: str
    sifre: str
    telefon: str = ""
    sehir: str = ""
    sektor: str = ""
    website: str = ""
    instagram: str = ""
    satis_linki: str = ""
    diger_iletisim: str = ""

class GirisForm(BaseModel):
    email: str
    sifre: str

@router.post("/kayit")
async def kayit(form: KayitForm):
    # E-posta tekil kontrolü yapılır; şifre hashlenerek kaydedilir.
    db = await get_db()
    cursor = await db.execute("SELECT id FROM isletmeler WHERE email=?", (form.email,))
    if await cursor.fetchone():
        await db.close()
        raise HTTPException(status_code=400, detail="Bu e-posta zaten kayıtlı")
    cursor = await db.execute("""
        INSERT INTO isletmeler (isletme_adi, email, sifre_hash, telefon, sehir, sektor, website, instagram, satis_linki, diger_iletisim)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (form.isletme_adi, form.email, hash_sifre(form.sifre),
          form.telefon, form.sehir, form.sektor,
          form.website, form.instagram, form.satis_linki, form.diger_iletisim))
    await db.commit()
    isletme_id = cursor.lastrowid
    await db.close()
    return {"token": token_olustur(isletme_id), "isletme_id": isletme_id}

@router.post("/giris")
async def giris(form: GirisForm):
    # E-posta ve şifre doğrulanır; başarılıysa token + işletme bilgisi döner.
    db = await get_db()
    cursor = await db.execute("SELECT * FROM isletmeler WHERE email=? AND aktif=1", (form.email,))
    isletme = await cursor.fetchone()
    await db.close()
    if not isletme or not sifre_dogrula(form.sifre, isletme["sifre_hash"]):
        raise HTTPException(status_code=401, detail="E-posta veya şifre hatalı")
    return {
        "token": token_olustur(isletme["id"]),
        "isletme": {
            "id": isletme["id"],
            "isletme_adi": isletme["isletme_adi"],
            "email": isletme["email"],
            "sehir": isletme["sehir"],
            "sektor": isletme["sektor"],
        }
    }
