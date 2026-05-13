# KobiShop AI İşletme Asistanı Servisi
# Dashboard üzerindeki yapay zeka araçlarını ve e-posta özetleme mantığını yönetir.
# Gemini Pro modelini ve veritabanı sorgu araçlarını (Function Calling) kullanır.

import os
import json
import sqlite3
import google.generativeai as genai
from database.db import DB_PATH, get_db

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# ═══════════════════════════════════════════════════════════════════
# BÖLÜM 1: Dashboard İşletme Asistanı (Function Calling + Kendi verileri)
# ═══════════════════════════════════════════════════════════════════

def _build_tools(isletme_id: int):
    """İşletmeye özel Function Calling araçlarını oluşturur."""

    def siparis_ozeti_getir() -> str:
        """İşletmenin güncel sipariş özetini döndürür: toplam sayı, durum dağılımı, bekleyen siparişler."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                "SELECT durum, COUNT(*) as sayi FROM siparisler WHERE isletme_id=? GROUP BY durum",
                (isletme_id,)
            ).fetchall()
            toplam = db.execute("SELECT COUNT(*), SUM(toplam_tutar) FROM siparisler WHERE isletme_id=?", (isletme_id,)).fetchone()
        return json.dumps({
            "toplam_siparis": toplam[0],
            "toplam_gelir": round(toplam[1] or 0, 2),
            "durum_dagilimi": [dict(r) for r in rows]
        }, ensure_ascii=False)

    def son_siparisler_getir(limit: int = 10) -> str:
        """Son siparişleri detaylı listeler: müşteri, ürün, tutar, durum, kargo bilgisi."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("""
                SELECT s.siparis_no, s.musteri_adi, s.musteri_sehir, u.urun_adi,
                       s.miktar, s.toplam_tutar, s.durum, s.kargo_firmasi, s.takip_kodu,
                       s.olusturma_tarihi, s.teslim_tarihi
                FROM siparisler s
                JOIN urunler u ON s.urun_id = u.id
                WHERE s.isletme_id = ?
                ORDER BY s.id DESC LIMIT ?
            """, (isletme_id, limit)).fetchall()
        return json.dumps([dict(r) for r in rows], ensure_ascii=False)

    def stok_durumu_getir() -> str:
        """Tüm ürünlerin stok durumunu döndürür. Kritik stok uyarılarını vurgular."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                "SELECT urun_adi, kategori, stok, esik_deger, fiyat FROM urunler WHERE isletme_id=? AND aktif=1 ORDER BY stok ASC",
                (isletme_id,)
            ).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["kritik_mi"] = d["stok"] <= d["esik_deger"]
            result.append(d)
        return json.dumps(result, ensure_ascii=False)

    def gelir_analizi_getir() -> str:
        """Ürün bazlı satış ve gelir analizini döndürür: en çok satan ürünler, toplam gelir."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("""
                SELECT u.urun_adi, u.kategori,
                       COUNT(s.id) as siparis_sayisi,
                       SUM(s.miktar) as toplam_adet,
                       SUM(s.toplam_tutar) as toplam_gelir
                FROM siparisler s
                JOIN urunler u ON s.urun_id = u.id
                WHERE s.isletme_id = ?
                GROUP BY u.id ORDER BY toplam_gelir DESC
            """, (isletme_id,)).fetchall()
        return json.dumps([dict(r) for r in rows], ensure_ascii=False)

    def bekleyen_siparisler_getir() -> str:
        """'beklemede' veya 'hazırlanıyor' durumundaki onay bekleyen siparişleri listeler."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("""
                SELECT s.siparis_no, s.musteri_adi, s.musteri_telefon, s.musteri_sehir,
                       u.urun_adi, s.miktar, s.toplam_tutar, s.durum, s.olusturma_tarihi
                FROM siparisler s
                JOIN urunler u ON s.urun_id = u.id
                WHERE s.isletme_id = ? AND s.durum IN ('beklemede', 'hazırlanıyor')
                ORDER BY s.id ASC
            """, (isletme_id,)).fetchall()
        return json.dumps([dict(r) for r in rows], ensure_ascii=False)

    def kargoda_olan_siparisler_getir() -> str:
        """Kargoya verilmiş siparişleri ve takip kodlarını listeler."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("""
                SELECT siparis_no, musteri_adi, musteri_sehir,
                       kargo_firmasi, takip_kodu, olusturma_tarihi
                FROM siparisler
                WHERE isletme_id = ? AND durum = 'kargoda'
                ORDER BY id DESC
            """, (isletme_id,)).fetchall()
        return json.dumps([dict(r) for r in rows], ensure_ascii=False)

    def telegram_analizi_getir() -> str:
        """Telegram üzerinden en çok sorulan ürünleri ve mesaj kategorilerini döndürür."""
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            urunler = db.execute("""
                SELECT u.urun_adi, COUNT(tm.id) as sorgu_sayisi
                FROM telegram_mesajlari tm
                JOIN urunler u ON tm.urun_id = u.id
                WHERE tm.isletme_id = ?
                GROUP BY u.id ORDER BY sorgu_sayisi DESC LIMIT 5
            """, (isletme_id,)).fetchall()
            konular = db.execute("""
                SELECT konu, COUNT(*) as sayi FROM telegram_mesajlari
                WHERE isletme_id = ? GROUP BY konu ORDER BY sayi DESC
            """, (isletme_id,)).fetchall()
        return json.dumps({
            "populer_urunler": [dict(r) for r in urunler],
            "konu_dagilimi": [dict(r) for r in konular]
        }, ensure_ascii=False)

    return [
        siparis_ozeti_getir,
        son_siparisler_getir,
        stok_durumu_getir,
        gelir_analizi_getir,
        bekleyen_siparisler_getir,
        kargoda_olan_siparisler_getir,
        telegram_analizi_getir,
    ]


# İşletme başına chat session cache'i
_chat_sessions: dict[int, any] = {}

def _get_chat_session(isletme_id: int):
    """İşletmeye özel (ya da ortak) chat session döndürür."""
    if isletme_id not in _chat_sessions:
        tools = _build_tools(isletme_id)
        sistem_talimati = (
            "Sen son derece zeki ve proaktif bir 'KOBİ Yapay Zeka Operasyon Asistanı'sın. "
            "Bu işletmenin sahibiyle konuşuyorsun — müşteri değil, işletme sahibi. "
            "Sahip sana sipariş, stok, gelir veya kargo gibi sorular sorduğunda, ilgili aracı (tool/function) kullanarak "
            "veritabanından CANLI veri çek ve yanıtla. "
            "Sadece sayıları okuma — trendleri yorumla, aksiyon öner, uyarı ver. "
            "Yanıtlarını profesyonel, net ve okunaklı Türkçe ile ver. "
            "Madde işaretleri ve başlıklar kullan. Gereksiz uzun paragraflardan kaçın. "
            "Eğer kullanıcı genel sohbet ediyorsa (merhaba, nasılsın vb.) araç kullanmadan samimi cevap ver."
        )
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=tools,
            system_instruction=sistem_talimati
        )
        _chat_sessions[isletme_id] = model.start_chat(enable_automatic_function_calling=True)
    return _chat_sessions[isletme_id]


async def ai_sor(mesaj: str, isletme_id: int) -> str:
    """Dashboard AI asistanına soru sor — Function Calling destekli, işletmeye özel."""
    try:
        session = _get_chat_session(isletme_id)
        response = await session.send_message_async(mesaj)
        return response.text
    except Exception as e:
        return f"Üzgünüm, bir hata oluştu: {str(e)[:300]}"


# ═══════════════════════════════════════════════════════════════════
# BÖLÜM 2: E-Posta Özetleme
# ═══════════════════════════════════════════════════════════════════

_simple_model = genai.GenerativeModel("gemini-2.5-flash")

async def eposta_ozetle(emailler: list[dict]) -> str:
    if not emailler:
        return "Okunmamış e-posta bulunamadı."
    
    email_text = "\n---\n".join([
        f"GÖNDEREN: {e['from']}\nKONU: {e['subject']}\nİÇERİK: {e['body'][:500]}"
        for e in emailler[:15]
    ])

    prompt = f"""Sen bir 'KOBİ Operasyon ve Müşteri İlişkileri Uzmanı'sın. Aşağıdaki gelen e-postaları derinlemesine analiz et.

### 📧 GELEN E-POSTALAR:
{email_text}

### 🎯 ANALİZ FORMATI:
Her bir e-posta için aşağıdaki yapıda, profesyonel ve aksiyon odaklı bir rapor sun:

**[KRİTİKLİK]:** (🔴 YÜKSEK, 🟡 ORTA, ⚪ DÜŞÜK) - *Nedenini kısa açıkla.*
**[KATEGORİ]:** (Sipariş Sorgusu, Müşteri Şikayeti, İade Talebi, Ödeme, İş Birliği, Genel Bilgi)
**[ÖZET]:** Mailin özünü 1-2 cümlede anlat.
**[💡 AKSİYON ÖNERİSİ]:** Bu maile nasıl bir cevap verilmeli veya hangi operasyonel adım atılmalı? (Örn: "Müşteriye stokların 2 gün içinde yenileneceği bilgisini içeren nazik bir mail atılmalı.")

---
### 📊 GENEL DURUM DEĞERLENDİRMESİ:
Tüm mailleri taradıktan sonra en sonda işletme sahibine yönelik "Bugünün Öncelikli İş Listesi" başlığı altında 3 maddelik bir özet çıkar.

Markdown kullanarak, başlıkları kalınlaştırarak ve emojilerle zenginleştirerek çok profesyonel bir çıktı ver.
"""
    response = await _simple_model.generate_content_async(prompt)
    return response.text


# ═══════════════════════════════════════════════════════════════════
# BÖLÜM 3: Telegram Yanıtlama (Müşteri tarafı)
# ═══════════════════════════════════════════════════════════════════

async def get_context(isletme_id: int) -> str:
    """Telegram için işletme context metni oluşturur."""
    db = await get_db()

    cursor = await db.execute("""
        SELECT s.siparis_no, s.musteri_adi, s.musteri_sehir, u.urun_adi,
               s.miktar, s.toplam_tutar, s.durum, s.kargo_firmasi, s.takip_kodu, s.olusturma_tarihi
        FROM siparisler s
        JOIN urunler u ON s.urun_id = u.id
        WHERE s.isletme_id = ?
        ORDER BY s.id DESC LIMIT 20
    """, (isletme_id,))
    siparisler = await cursor.fetchall()

    cursor = await db.execute(
        "SELECT urun_adi, stok, esik_deger FROM urunler WHERE isletme_id=? AND stok <= esik_deger AND aktif=1",
        (isletme_id,)
    )
    kritik_stok = await cursor.fetchall()

    cursor = await db.execute(
        "SELECT urun_adi, stok, fiyat, aciklama FROM urunler WHERE isletme_id=? AND aktif=1",
        (isletme_id,)
    )
    urunler = await cursor.fetchall()

    cursor = await db.execute(
        "SELECT website, instagram, satis_linki, diger_iletisim FROM isletmeler WHERE id=?",
        (isletme_id,)
    )
    isletme = await cursor.fetchone()

    cursor = await db.execute("SELECT COUNT(*) FROM siparisler WHERE isletme_id=?", (isletme_id,))
    toplam_siparis = (await cursor.fetchone())[0]

    cursor = await db.execute("SELECT SUM(toplam_tutar) FROM siparisler WHERE isletme_id=?", (isletme_id,))
    toplam_gelir = (await cursor.fetchone())[0] or 0

    cursor = await db.execute("SELECT durum, COUNT(*) as sayi FROM siparisler WHERE isletme_id=? GROUP BY durum", (isletme_id,))
    siparis_durumlari = await cursor.fetchall()
    durum_ozet = ", ".join([f"{r['durum']}: {r['sayi']}" for r in siparis_durumlari])

    await db.close()

    siparis_text = "\n".join([
        f"  {r['siparis_no']}: {r['musteri_adi']} ({r['musteri_sehir']}) - {r['urun_adi']} x{r['miktar']} - {r['durum']}"
        + (f" - Kargo: {r['kargo_firmasi']} {r['takip_kodu']}" if r['kargo_firmasi'] else "")
        for r in siparisler
    ]) or "Sipariş yok."

    stok_text = "\n".join([
        f"  ⚠️ {r['urun_adi']}: {r['stok']} adet (eşik: {r['esik_deger']})"
        for r in kritik_stok
    ]) or "  Tüm stoklar normal."

    urun_text = "\n".join([
        f"  {r['urun_adi']}: {r['stok']} adet, ₺{r['fiyat']}"
        for r in urunler[:50]
    ])

    iletisim = ""
    if isletme:
        iletisim = f"Website: {isletme['website']}, Instagram: {isletme['instagram']}, Satış: {isletme['satis_linki']}"

    return f"""### 📊 İŞLETME GENEL PERFORMANS VERİLERİ
* **Toplam Sipariş:** {toplam_siparis}
* **Toplam Gelir:** ₺{toplam_gelir}
* **Sipariş Durumları:** {durum_ozet}

### ⚠️ KRİTİK UYARILAR
{stok_text}

### 📦 SON 20 SİPARİŞ
{siparis_text}

### 🛍️ MEVCUT ÜRÜN ENVANTERİ
{urun_text}

### 📞 İŞLETME İLETİŞİM KANALLARI
{iletisim}
"""


async def telegram_yanit(mesaj: str, isletme_id: int) -> tuple[str, str, int | None]:
    """Telegram mesajını yanıtlar ve konuyu + ilgili ürün ID'sini döner."""
    db = await get_db()
    cursor = await db.execute(
        "SELECT id, urun_adi, stok, fiyat, aciklama, satis_linki FROM urunler WHERE isletme_id=? AND aktif=1",
        (isletme_id,)
    )
    urunler = await cursor.fetchall()
    await db.close()

    urun_listesi = "\n".join([
        f"ID:{r['id']} {r['urun_adi']} - Stok:{r['stok']} - ₺{r['fiyat']} - {r['aciklama'] or ''}"
        for r in urunler
    ])

    context = await get_context(isletme_id)
    prompt = f"""{context}

ÜRÜN LİSTESİ (Sistemde Tanımlı Ürünler ve ID'leri):
{urun_listesi}

Müşteri Mesajı: "{mesaj}"

Sen işletmenin vitrinindeki müşteri temsilcisisin.
### 🎯 Kurallar:
1. Müşteriye son derece nazik, yardımsever ve kurumsal ancak samimi bir Türkçe ile doğrudan cevap yaz.
2. Müşteri sipariş no verdiyse, "SON 20 SİPARİŞ" listesinden durumunu bul ve net bir şekilde aktar.
3. Müşteri ürün soruyorsa, "ÜRÜN LİSTESİ"nden bul, fiyat ve stok bilgisini ver.
4. Metnin EN SONUNA analitik JSON ekle: {{"konu": "stok_sorgusu", "urun_id": 5}}
Konu seçenekleri: "stok_sorgusu", "urun_bilgisi", "siparis_takibi", "genel_soru", "iletisim", "sikayet"
"""

    response = await _simple_model.generate_content_async(prompt)
    text = response.text

    import re
    konu = "genel_soru"
    urun_id = None
    try:
        json_match = re.search(r'\{[^}]+\}', text[::-1])
        if json_match:
            json_str = json_match.group()[::-1]
            data = json.loads(json_str)
            konu = data.get("konu", "genel_soru")
            urun_id = data.get("urun_id")
            text = text[:text.rfind(json_match.group()[::-1])].strip()
    except:
        pass

    return text, konu, urun_id


async def isletme_tespit_et(mesaj: str, isletmeler: list) -> int | None:
    if not isletmeler:
        return None

    isletme_listesi_str = "\n".join([f"ID: {i['id']} - İsim: {i['isletme_adi']}" for i in isletmeler])

    prompt = f"""Kullanıcı bir Telegram botuna mesaj gönderdi. Sistemimizde birden fazla işletme var.
Kullanıcının mesajından hangi işletmeye ulaşmak istediğini tespit etmelisin.

Mevcut İşletmeler:
{isletme_listesi_str}

Kullanıcı Mesajı: {mesaj}

Eğer mesajda bir işletme adı geçiyorsa, onun ID'sini JSON olarak dön: {{"isletme_id": 1}}
Eğer hiçbir işletmeyle eşleşmiyorsa {{"isletme_id": null}} dön.
Sadece JSON dön."""

    response = await _simple_model.generate_content_async(prompt)
    text = response.text

    import re
    try:
        json_match = re.search(r'\{[^}]+\}', text)
        if json_match:
            data = json.loads(json_match.group())
            return data.get("isletme_id")
    except:
        pass
    return None
