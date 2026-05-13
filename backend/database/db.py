# Veritabanı bağlantısı ve tablo şemaları.
# aiosqlite kullanılır — tüm işlemler async'tir.

import aiosqlite

DB_PATH = "kobi.db"

async def get_db():
    # Her çağrıda yeni bağlantı açar; caller db.close() çağırmakla sorumludur.
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row  # Satırları dict gibi erişilebilir yapar
    return db

async def init_db():
    # Uygulama başlangıcında bir kez çalışır; tablolar yoksa oluşturur.
    db = await get_db()
    await db.executescript("""
        CREATE TABLE IF NOT EXISTS isletmeler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_adi TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            sifre_hash TEXT NOT NULL,  -- bcrypt hash
            telefon TEXT,
            sehir TEXT,
            sektor TEXT,
            website TEXT,
            instagram TEXT,
            satis_linki TEXT,
            diger_iletisim TEXT,
            kayit_tarihi TEXT DEFAULT (datetime('now','localtime')),
            aktif INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS urunler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            urun_adi TEXT NOT NULL,
            kategori TEXT,
            aciklama TEXT,
            fiyat REAL NOT NULL DEFAULT 0,
            stok INTEGER NOT NULL DEFAULT 0,
            esik_deger INTEGER NOT NULL DEFAULT 10,  -- Kritik stok uyarı eşiği
            satis_linki TEXT,
            aktif INTEGER DEFAULT 1,  -- 0 = silinmiş (soft delete)
            olusturma_tarihi TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );

        CREATE TABLE IF NOT EXISTS siparisler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            siparis_no TEXT NOT NULL UNIQUE,  -- SP-XXXXXX formatı
            musteri_adi TEXT NOT NULL,
            musteri_telefon TEXT,
            musteri_sehir TEXT,
            urun_id INTEGER NOT NULL,
            miktar INTEGER NOT NULL DEFAULT 1,
            toplam_tutar REAL,
            durum TEXT NOT NULL DEFAULT 'beklemede',  -- beklemede | hazırlanıyor | kargoda | teslim edildi
            notlar TEXT,
            kargo_firmasi TEXT DEFAULT '',
            takip_kodu TEXT DEFAULT '',
            olusturma_tarihi TEXT DEFAULT (datetime('now','localtime')),
            teslim_tarihi TEXT,
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id),
            FOREIGN KEY (urun_id) REFERENCES urunler(id)
        );

        -- Kargo tablosu kaldırıldı; kargo bilgileri siparisler'e taşındı.

        CREATE TABLE IF NOT EXISTS ulasim_gecmisi (
            -- Kargo firma performans analizi için geçmiş veriler
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            kargo_firmasi TEXT,
            cikis_sehri TEXT,
            varis_sehri TEXT,
            gercek_sure_gun INTEGER,
            kayit_tarihi TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );

        CREATE TABLE IF NOT EXISTS bildirimler (
            -- Stok, sipariş ve e-posta olayları için bildirim kuyruğu
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            kaynak TEXT NOT NULL DEFAULT 'sistem',  -- sistem | siparis | stok | eposta
            baslik TEXT NOT NULL,
            aciklama TEXT,
            okundu INTEGER DEFAULT 0,
            olusturma_tarihi TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );

        CREATE TABLE IF NOT EXISTS telegram_oturumlari (
            -- Telegram botuna bağlı chat_id → işletme eşleşmesi
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            chat_id TEXT NOT NULL UNIQUE,
            aktif INTEGER DEFAULT 1,
            baslangic_tarihi TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );

        CREATE TABLE IF NOT EXISTS telegram_mesajlari (
            -- Gelen Telegram mesajları ve AI yanıtları (analitik için saklanır)
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER,
            chat_id TEXT NOT NULL,
            mesaj TEXT NOT NULL,
            ai_yaniti TEXT,
            konu TEXT,       -- stok_sorgusu | siparis_takibi | genel_soru vb.
            urun_id INTEGER, -- Sorguyla ilişkili ürün (varsa)
            tarih TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id),
            FOREIGN KEY (urun_id) REFERENCES urunler(id)
        );

        CREATE TABLE IF NOT EXISTS epostalar (
            -- IMAP'tan çekilen ve AI tarafından kategorize edilen e-postalar
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL,
            gonderen TEXT,
            konu TEXT,
            icerik TEXT,
            tarih TEXT DEFAULT (datetime('now','localtime')),
            okundu INTEGER DEFAULT 0,
            ai_kategori TEXT,   -- siparis_sorgusu | sikayet | iade | bilgi | diger
            siparis_id INTEGER, -- E-postadaki sipariş numarasıyla eşleşen sipariş
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );

        CREATE TABLE IF NOT EXISTS eposta_oturumlari (
            -- IMAP bağlantı bilgileri; arka plan döngüsü bu tablodan beslenur
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isletme_id INTEGER NOT NULL UNIQUE,
            email TEXT NOT NULL,
            sifre TEXT NOT NULL,  -- IMAP uygulama şifresi (plain text — iyileştirme gerekli)
            imap_sunucu TEXT NOT NULL DEFAULT 'imap.gmail.com',
            son_kontrol TEXT,
            FOREIGN KEY (isletme_id) REFERENCES isletmeler(id)
        );
    """)
    await db.commit()
    await db.close()
