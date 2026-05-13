# Dashboard özet istatistikleri rotası.
# Sipariş sayıları, kritik stok, okunmamış bildirim ve Telegram analizi tek endpoint'te döner.

from fastapi import APIRouter, Depends
from database.db import get_db
from services.auth import aktif_isletme

analitik_router = APIRouter(prefix="/analitik", tags=["analitik"])

@analitik_router.get("/ozet")
async def ozet(isletme_id: int = Depends(aktif_isletme)):
    db = await get_db()

    # Tek satır helper: COUNT sorgularını tekrar yazmamak için
    async def say(sql, *args):
        c = await db.execute(sql, args)
        return (await c.fetchone())[0]

    toplam_siparis = await say("SELECT COUNT(*) FROM siparisler WHERE isletme_id=?", isletme_id)
    kargoda       = await say("SELECT COUNT(*) FROM siparisler WHERE isletme_id=? AND durum='kargoda'", isletme_id)
    beklemede     = await say("SELECT COUNT(*) FROM siparisler WHERE isletme_id=? AND durum='beklemede'", isletme_id)
    kritik_stok   = await say("SELECT COUNT(*) FROM urunler WHERE isletme_id=? AND stok<=esik_deger AND aktif=1", isletme_id)
    okunmamis     = await say("SELECT COUNT(*) FROM bildirimler WHERE isletme_id=? AND okundu=0", isletme_id)

    # Telegram mesajlarını konuya göre gruplar (müşteri davranış analizi)
    cursor = await db.execute("""
        SELECT konu, COUNT(*) as sayi FROM telegram_mesajlari
        WHERE isletme_id=? GROUP BY konu ORDER BY sayi DESC
    """, (isletme_id,))
    telegram_analiz = [dict(r) for r in await cursor.fetchall()]

    # En çok Telegram'dan sorulan 5 ürünü döner
    cursor = await db.execute("""
        SELECT u.urun_adi, COUNT(*) as sorgu_sayisi
        FROM telegram_mesajlari tm JOIN urunler u ON tm.urun_id = u.id
        WHERE tm.isletme_id=? GROUP BY tm.urun_id ORDER BY sorgu_sayisi DESC LIMIT 5
    """, (isletme_id,))
    cok_sorulan = [dict(r) for r in await cursor.fetchall()]

    await db.close()
    return {
        "toplam_siparis": toplam_siparis,
        "kargoda": kargoda,
        "beklemede": beklemede,
        "kritik_stok": kritik_stok,
        "okunmamis_bildirim": okunmamis,
        "telegram_analiz": telegram_analiz,
        "cok_sorulan_urunler": cok_sorulan,
    }
