from database.db import get_db
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed():
    db = await get_db()
    cursor = await db.execute("SELECT COUNT(*) FROM isletmeler")
    count = (await cursor.fetchone())[0]
    if count > 0:
        await db.close()
        return

    sifre = pwd_context.hash("demo1234")
    await db.execute("""
        INSERT INTO isletmeler (isletme_adi, email, sifre_hash, telefon, sehir, sektor, website, instagram, satis_linki)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, ("Demo Tarım Kooperatifi", "demo@kobi.com", sifre,
          "5321234567", "İstanbul", "Tarım & Gıda",
          "https://demo.com", "https://instagram.com/demo",
          "https://trendyol.com/demo"))

    isletme_id = 1

    urunler = [
        (isletme_id, "Domates (kg)", "Sebze", "Taze, organik domates. Çiftlikten direkt.", 25.0, 120, 30, "https://trendyol.com/domates"),
        (isletme_id, "Salatalık (kg)", "Sebze", "Sera salatalığı, günlük hasat.", 18.0, 45, 20, "https://trendyol.com/salatalik"),
        (isletme_id, "Biber (kg)", "Sebze", "Sivri biber, organik yetiştirilmiş.", 32.0, 8, 15, None),
        (isletme_id, "Zeytin Yağı (lt)", "Yağ", "Soğuk sıkım, naturel sızma zeytinyağı.", 180.0, 60, 10, "https://trendyol.com/zeytinyagi"),
        (isletme_id, "Peynir (kg)", "Süt Ürünleri", "Ezine köy peyniri, tam yağlı.", 250.0, 35, 10, None),
        (isletme_id, "Yumurta (adet)", "Süt Ürünleri", "Köy yumurtası, serbest gezen tavuk.", 4.5, 500, 100, "https://trendyol.com/yumurta"),
        (isletme_id, "Bal (kg)", "Doğal Ürünler", "Ham doğal bal, Karadeniz ürünü.", 320.0, 12, 5, None),
        (isletme_id, "Çay (kg)", "İçecek", "Karadeniz çayı, organik.", 95.0, 80, 20, "https://trendyol.com/cay"),
        (isletme_id, "Reçel (kavanoz)", "Doğal Ürünler", "El yapımı karışık meyve reçeli.", 85.0, 6, 10, None),
        (isletme_id, "Patlıcan (kg)", "Sebze", "Taze patlıcan, günlük hasat.", 22.0, 200, 25, None),
    ]
    await db.executemany("""
        INSERT INTO urunler (isletme_id, urun_adi, kategori, aciklama, fiyat, stok, esik_deger, satis_linki)
        VALUES (?,?,?,?,?,?,?,?)
    """, urunler)

    siparisler = [
        (isletme_id, "SP-001", "Ahmet Yılmaz", "5321111111", "İstanbul", 1, 5, 125.0, "teslim edildi", "",           ""),
        (isletme_id, "SP-002", "Fatma Kaya",   "5332222222", "Ankara",   2, 3, 54.0,  "kargoda",       "Yurtiçi Kargo", "TK123456789"),
        (isletme_id, "SP-003", "Mehmet Demir", "5343333333", "İzmir",    3, 2, 64.0,  "hazırlanıyor",  "Aras Kargo",    "AR987654321"),
        (isletme_id, "SP-004", "Ayşe Çelik",   "5354444444", "Bursa",    4, 1, 180.0, "beklemede",     "",           ""),
        (isletme_id, "SP-005", "Ali Arslan",    "5365555555", "İstanbul", 6, 20, 90.0, "kargoda",       "MNG Kargo",     "MG456789123"),
        (isletme_id, "SP-006", "Zeynep Aktaş", "5376666666", "Antalya",  1, 10, 250.0,"teslim edildi", "",           ""),
        (isletme_id, "SP-007", "Hasan Koç",    "5387777777", "İstanbul", 5, 2, 500.0, "hazırlanıyor",  "",           ""),
        (isletme_id, "SP-008", "Merve Şahin",  "5398888888", "Konya",    8, 3, 285.0, "beklemede",     "",           ""),
        (isletme_id, "SP-009", "Emre Yıldız",  "5309999999", "İstanbul", 4, 2, 360.0, "kargoda",       "Yurtiçi Kargo", "TK789123456"),
        (isletme_id, "SP-010", "Selin Öztürk", "5310000000", "Ankara",   7, 1, 320.0, "beklemede",     "",           ""),
    ]
    await db.executemany("""
        INSERT INTO siparisler (isletme_id, siparis_no, musteri_adi, musteri_telefon, musteri_sehir, urun_id, miktar, toplam_tutar, durum, kargo_firmasi, takip_kodu)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, siparisler)

    await db.commit()
    await db.close()
    print("✅ Demo verisi yüklendi. Giriş: demo@kobi.com / demo1234")
