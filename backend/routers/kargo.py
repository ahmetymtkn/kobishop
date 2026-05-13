from fastapi import APIRouter, Depends
from pydantic import BaseModel
from database.db import get_db
from services.auth import aktif_isletme

kargo_router = APIRouter(prefix="/kargo", tags=["kargo"])

class KargoForm(BaseModel):
    siparis_id: int
    takip_kodu: str
    kargo_firmasi: str
    tahmini_teslim: str = ""

class KargoDurumForm(BaseModel):
    durum: str
    gercek_teslim: str = ""

@kargo_router.get("/")
async def kargo_listele(isletme_id: int = Depends(aktif_isletme)):
    db = await get_db()
    cursor = await db.execute("""
        SELECT k.*, s.siparis_no, s.musteri_adi, s.musteri_sehir
        FROM kargo k JOIN siparisler s ON k.siparis_id = s.id
        WHERE s.isletme_id=? ORDER BY k.id DESC
    """, (isletme_id,))
    rows = await cursor.fetchall()
    await db.close()
    return [dict(r) for r in rows]

@kargo_router.post("/")
async def kargo_ekle(form: KargoForm, isletme_id: int = Depends(aktif_isletme)):
    db = await get_db()
    await db.execute("""
        INSERT INTO kargo (siparis_id, takip_kodu, kargo_firmasi, tahmini_teslim)
        VALUES (?,?,?,?)
    """, (form.siparis_id, form.takip_kodu, form.kargo_firmasi, form.tahmini_teslim))
    await db.execute("UPDATE siparisler SET durum='kargoda' WHERE id=?", (form.siparis_id,))
    await db.commit()
    await db.close()
    return {"mesaj": "Kargo kaydı oluşturuldu"}

@kargo_router.patch("/{kargo_id}/durum")
async def kargo_durum(kargo_id: int, form: KargoDurumForm, isletme_id: int = Depends(aktif_isletme)):
    db = await get_db()
    await db.execute("""
        UPDATE kargo SET durum=?, gercek_teslim=?, son_guncelleme=datetime('now','localtime')
        WHERE id=?
    """, (form.durum, form.gercek_teslim or None, kargo_id))
    await db.commit()
    await db.close()
    return {"mesaj": "Kargo durumu güncellendi"}
