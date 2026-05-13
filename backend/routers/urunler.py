# Ürün yönetimi rotaları: listeleme, ekleme, güncelleme, silme.
# Tüm işlemler JWT ile korunur; her işletme yalnızca kendi ürünlerine erişir.

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from database.db import get_db
from services.auth import aktif_isletme

router = APIRouter(prefix="/urunler", tags=["urunler"])

class UrunForm(BaseModel):
    urun_adi: str
    kategori: Optional[str] = ""
    aciklama: Optional[str] = ""
    fiyat: float = 0
    stok: int = 0
    esik_deger: int = 10  # Bu değer veya altına düşen stok kritik sayılır
    satis_linki: Optional[str] = ""
    aktif: int = 1

@router.get("/")
async def listele(isletme_id: int = Depends(aktif_isletme)):
    # İşletmeye ait tüm ürünleri (aktif + pasif) alfabetik sıralar.
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM urunler WHERE isletme_id=? ORDER BY urun_adi",
        (isletme_id,)
    )
    rows = await cursor.fetchall()
    await db.close()
    return [dict(r) for r in rows]

@router.get("/kritik-stok")
async def kritik_stok(isletme_id: int = Depends(aktif_isletme)):
    # Stoku eşik değerin altına düşmüş aktif ürünleri döner (dashboard uyarıları için).
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM urunler WHERE isletme_id=? AND stok <= esik_deger AND aktif=1 ORDER BY stok",
        (isletme_id,)
    )
    rows = await cursor.fetchall()
    await db.close()
    return [dict(r) for r in rows]

@router.post("/")
async def ekle(form: UrunForm, isletme_id: int = Depends(aktif_isletme)):
    # Ürünü ekler; başlangıç stoku eşik değerin altındaysa otomatik bildirim oluşturur.
    db = await get_db()
    cursor = await db.execute("""
        INSERT INTO urunler (isletme_id, urun_adi, kategori, aciklama, fiyat, stok, esik_deger, satis_linki, aktif)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (isletme_id, form.urun_adi, form.kategori, form.aciklama,
          form.fiyat, form.stok, form.esik_deger, form.satis_linki, form.aktif))
    await db.commit()
    urun_id = cursor.lastrowid

    if form.stok <= form.esik_deger:
        await db.execute("""
            INSERT INTO bildirimler (isletme_id, kaynak, baslik, aciklama)
            VALUES (?, 'stok', ?, ?)
        """, (isletme_id, f"Kritik stok: {form.urun_adi}", f"Stok: {form.stok} (eşik: {form.esik_deger})"))
        await db.commit()

    await db.close()
    return {"id": urun_id, "mesaj": "Ürün eklendi"}

@router.put("/{urun_id}")
async def guncelle(urun_id: int, form: UrunForm, isletme_id: int = Depends(aktif_isletme)):
    # Ürün bilgilerini günceller; isletme_id şartı başkasının ürününü değiştirmeyi engeller.
    db = await get_db()
    await db.execute("""
        UPDATE urunler SET urun_adi=?, kategori=?, aciklama=?, fiyat=?, stok=?,
        esik_deger=?, satis_linki=?, aktif=? WHERE id=? AND isletme_id=?
    """, (form.urun_adi, form.kategori, form.aciklama, form.fiyat,
          form.stok, form.esik_deger, form.satis_linki, form.aktif, urun_id, isletme_id))
    await db.commit()
    await db.close()
    return {"mesaj": "Ürün güncellendi"}

@router.delete("/{urun_id}")
async def sil(urun_id: int, isletme_id: int = Depends(aktif_isletme)):
    # Soft delete: ürün silinmez, aktif=0 yapılır (sipariş geçmişi bozulmaz).
    db = await get_db()
    await db.execute("UPDATE urunler SET aktif=0 WHERE id=? AND isletme_id=?", (urun_id, isletme_id))
    await db.commit()
    await db.close()
    return {"mesaj": "Ürün silindi"}
