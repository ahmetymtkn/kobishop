# Bildirim rotaları: listeleme ve okundu/okunmadı durumu değiştirme.
# Bildirimler; sipariş, stok ve e-posta olaylarında otomatik oluşturulur.

from fastapi import APIRouter, Depends
from database.db import get_db
from services.auth import aktif_isletme

bildirim_router = APIRouter(prefix="/bildirimler", tags=["bildirimler"])

@bildirim_router.get("/")
async def bildirim_listele(isletme_id: int = Depends(aktif_isletme)):
    # Son 50 bildirimi en yeniden eski sıraya göre döner.
    db = await get_db()
    cursor = await db.execute(
        "SELECT * FROM bildirimler WHERE isletme_id=? ORDER BY id DESC LIMIT 50",
        (isletme_id,)
    )
    rows = await cursor.fetchall()
    await db.close()
    return [dict(r) for r in rows]

@bildirim_router.patch("/{bildirim_id}/okundu")
async def okundu_isle(bildirim_id: int, isletme_id: int = Depends(aktif_isletme)):
    # Toggle: okunmuşsa okunmadı, okunmadıysa okundu yapar.
    db = await get_db()
    cursor = await db.execute(
        "SELECT okundu FROM bildirimler WHERE id=? AND isletme_id=?",
        (bildirim_id, isletme_id)
    )
    row = await cursor.fetchone()
    yeni = 0 if row and row["okundu"] else 1
    await db.execute("UPDATE bildirimler SET okundu=? WHERE id=?", (yeni, bildirim_id))
    await db.commit()
    await db.close()
    return {"okundu": yeni}
