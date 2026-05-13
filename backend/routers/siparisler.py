# Sipariş yönetimi rotaları: listeleme, oluşturma, durum ve kargo güncelleme.
# Sipariş oluşturulduğunda ürün stoğu otomatik düşürülür ve bildirim oluşturulur.

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from database.db import get_db
from services.auth import aktif_isletme
import random, string

router = APIRouter(prefix="/siparisler", tags=["siparisler"])

def siparis_no_olustur():
    # SP-XXXXXX formatında rastgele benzersiz sipariş numarası üretir.
    return "SP-" + "".join(random.choices(string.digits, k=6))

class SiparisForm(BaseModel):
    musteri_adi: str
    musteri_telefon: Optional[str] = ""
    musteri_sehir: Optional[str] = ""
    urun_id: int
    miktar: int = 1
    notlar: Optional[str] = ""

class DurumForm(BaseModel):
    durum: str  # beklemede | hazırlanıyor | kargoda | teslim edildi

class KargoBilgiForm(BaseModel):
    kargo_firmasi: Optional[str] = ""
    takip_kodu: Optional[str] = ""

@router.get("/")
async def listele(isletme_id: int = Depends(aktif_isletme)):
    # Siparişleri ürün adı ve birim fiyatıyla birlikte en yeniden eski'ye sıralar.
    db = await get_db()
    cursor = await db.execute("""
        SELECT s.*, u.urun_adi, u.fiyat as birim_fiyat
        FROM siparisler s
        JOIN urunler u ON s.urun_id = u.id
        WHERE s.isletme_id=?
        ORDER BY s.id DESC
    """, (isletme_id,))
    rows = await cursor.fetchall()
    await db.close()
    return [dict(r) for r in rows]

@router.post("/")
async def ekle(form: SiparisForm, isletme_id: int = Depends(aktif_isletme)):
    # Siparişi kaydeder, ürün stokunu düşürür ve bildirim oluşturur.
    db = await get_db()
    cursor = await db.execute("SELECT fiyat, stok FROM urunler WHERE id=?", (form.urun_id,))
    urun = await cursor.fetchone()
    toplam = urun["fiyat"] * form.miktar if urun else 0
    siparis_no = siparis_no_olustur()

    cursor = await db.execute("""
        INSERT INTO siparisler (isletme_id, siparis_no, musteri_adi, musteri_telefon,
        musteri_sehir, urun_id, miktar, toplam_tutar, notlar)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (isletme_id, siparis_no, form.musteri_adi, form.musteri_telefon,
          form.musteri_sehir, form.urun_id, form.miktar, toplam, form.notlar))

    await db.execute(
        "UPDATE urunler SET stok = stok - ? WHERE id=?",
        (form.miktar, form.urun_id)
    )

    await db.execute("""
        INSERT INTO bildirimler (isletme_id, kaynak, baslik, aciklama)
        VALUES (?, 'siparis', ?, ?)
    """, (isletme_id, f"Yeni sipariş: {siparis_no}", f"{form.musteri_adi} - {form.miktar} adet"))

    await db.commit()
    await db.close()
    return {"siparis_no": siparis_no, "mesaj": "Sipariş oluşturuldu"}

@router.patch("/{siparis_id}/durum")
async def durum_guncelle(siparis_id: int, form: DurumForm, isletme_id: int = Depends(aktif_isletme)):
    # Durum "teslim edildi" olduğunda teslim_tarihi otomatik atanır, diğerlerinde NULL yapılır.
    db = await get_db()
    teslim = "datetime('now','localtime')" if form.durum == "teslim edildi" else "NULL"
    await db.execute(
        f"UPDATE siparisler SET durum=?, teslim_tarihi={teslim} WHERE id=? AND isletme_id=?",
        (form.durum, siparis_id, isletme_id)
    )
    await db.commit()
    await db.close()
    return {"mesaj": "Durum güncellendi"}

@router.patch("/{siparis_id}/kargo-bilgi")
async def kargo_bilgi_guncelle(siparis_id: int, form: KargoBilgiForm, isletme_id: int = Depends(aktif_isletme)):
    # Kargo firması ve takip kodunu günceller (siparişler tablosunda tutulur).
    db = await get_db()
    await db.execute(
        "UPDATE siparisler SET kargo_firmasi=?, takip_kodu=? WHERE id=? AND isletme_id=?",
        (form.kargo_firmasi or "", form.takip_kodu or "", siparis_id, isletme_id)
    )
    await db.commit()
    await db.close()
    return {"mesaj": "Kargo bilgisi güncellendi"}
