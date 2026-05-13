# Telegram Chatbot Asistanı — müşteri tarafı.
# Gemini Function Calling ile veritabanından gerçek zamanlı veri çekerek yanıt üretir.
# Her Telegram kullanıcısına ayrı chat oturumu açılır; konuşmalar birbirine karışmaz.

import os
import json
import sqlite3
import google.generativeai as genai
from database.db import DB_PATH

# ── Araçlar (Functions) ──────────────────────────────────────────────────────
# Gemini'nin çağırabileceği fonksiyonlar; senkron sqlite3 kullanılır
# çünkü Gemini'nin Function Calling altyapısı sync callback bekler.

def sirketleri_listele() -> str:
    """Sistemdeki kayıtlı tüm şirketlerin listesini, sektörlerini ve şehirlerini döndürür."""
    try:
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            cursor = db.execute("SELECT isletme_adi, sektor, sehir FROM isletmeler WHERE aktif=1")
            veriler = cursor.fetchall()
            return json.dumps([dict(v) for v in veriler], ensure_ascii=False) if veriler else "Kayıtlı şirket bulunamadı."
    except Exception as e:
        return f"Hata oluştu: {str(e)}"

def sirket_detay_getir(sirket_adi: str) -> str:
    """Kullanıcı belirli bir şirket hakkında detaylı bilgi (iletişim, website, lokasyon) sorduğunda kullanılır."""
    try:
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            cursor = db.execute("SELECT * FROM isletmeler WHERE isletme_adi LIKE ? AND aktif=1", (f"%{sirket_adi}%",))
            veri = cursor.fetchone()
            return json.dumps(dict(veri) if veri else {"hata": f"'{sirket_adi}' isminde şirket bulunamadı."}, ensure_ascii=False)
    except Exception as e:
        return f"Hata oluştu: {str(e)}"

def urunleri_listele(sirket_adi: str) -> str:
    """Belirli bir şirkete ait tüm ürünlerin listesini (stok ve fiyatlarıyla birlikte) döndürür."""
    try:
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            cursor = db.execute("""
                SELECT u.urun_adi, u.fiyat, u.stok
                FROM urunler u
                JOIN isletmeler i ON u.isletme_id = i.id
                WHERE i.isletme_adi LIKE ? AND u.aktif=1
            """, (f"%{sirket_adi}%",))
            veriler = cursor.fetchall()
            return json.dumps([dict(v) for v in veriler], ensure_ascii=False) if veriler else f"'{sirket_adi}' için ürün bulunamadı."
    except Exception as e:
        return f"Hata oluştu: {str(e)}"

def urun_detay_getir(sirket_adi: str, urun_adi: str) -> str:
    """Kullanıcı belirli bir ürünün açıklamasını veya detaylı bilgisini sorduğunda kullanılır."""
    try:
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            cursor = db.execute("""
                SELECT u.*
                FROM urunler u
                JOIN isletmeler i ON u.isletme_id = i.id
                WHERE i.isletme_adi LIKE ? AND u.urun_adi LIKE ? AND u.aktif=1
            """, (f"%{sirket_adi}%", f"%{urun_adi}%"))
            veri = cursor.fetchone()
            return json.dumps(dict(veri) if veri else {"hata": f"'{sirket_adi}' şirketinde '{urun_adi}' bulunamadı."}, ensure_ascii=False)
    except Exception as e:
        return f"Hata oluştu: {str(e)}"

def urun_arama(sirket_adi: str, arama_terimi: str) -> str:
    """Şirket içindeki ürünlerde kategori veya isim bazlı arama yapar."""
    try:
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            cursor = db.execute("""
                SELECT u.urun_adi, u.kategori, u.fiyat, u.stok
                FROM urunler u
                JOIN isletmeler i ON u.isletme_id = i.id
                WHERE i.isletme_adi LIKE ? AND (u.urun_adi LIKE ? OR u.kategori LIKE ?) AND u.aktif=1
            """, (f"%{sirket_adi}%", f"%{arama_terimi}%", f"%{arama_terimi}%"))
            veriler = cursor.fetchall()
            return json.dumps([dict(v) for v in veriler], ensure_ascii=False) if veriler else "Eşleşen ürün bulunamadı."
    except Exception as e:
        return f"Hata oluştu: {str(e)}"


# ── Gemini Model Kurulumu ────────────────────────────────────────────────────

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

araclar_listesi = [
    sirketleri_listele,
    sirket_detay_getir,
    urunleri_listele,
    urun_detay_getir,
    urun_arama,
]

sistem_talimati = (
    "Sen KOBİ'ler ve ürünleri hakkında bilgi veren yardımcı bir asistansın. "
    "Müşteri bir şey sorduğunda doğrudan ilgili fonksiyonu (tool) kullanarak veritabanından bilgi al. "
    "Eğer kullanıcı normal sohbet ederse (merhaba, nasılsın vb.) fonksiyon kullanmadan samimi cevap ver. "
    "Müşteriye teknik detayları JSON olarak değil, her zaman okunaklı ve profesyonel bir Türkçe ile sun. "
    "Cevapların KISA ve ÖZ olmalıdır. Telegram mesaj sınırını aşmamak için gereksiz uzatmalardan kaçın."
)

_model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    tools=araclar_listesi,
    system_instruction=sistem_talimati,
)

# ── Oturum Yönetimi ──────────────────────────────────────────────────────────
# Her Telegram chat_id'si için ayrı oturum tutulur.
# Böylece farklı müşterilerin konuşma geçmişi birbirine karışmaz.
_oturumlar: dict[str, any] = {}

def _get_oturum(chat_id: str):
    if chat_id not in _oturumlar:
        _oturumlar[chat_id] = _model.start_chat(enable_automatic_function_calling=True)
    return _oturumlar[chat_id]


async def gelismis_telegram_yanit(mesaj: str, chat_id: str = "default") -> str:
    # Mesajı kullanıcıya özel oturuma iletir ve yanıtı döner.
    try:
        oturum = _get_oturum(chat_id)
        response = await oturum.send_message_async(mesaj)
        yanit_metni = response.text

        # Telegram tek mesajda 4096 karakterden fazlasını kabul etmez.
        if len(yanit_metni) > 4000:
            return yanit_metni[:4000] + "...\n[Mesaj çok uzun olduğu için kesildi.]"

        return yanit_metni
    except Exception as e:
        hata_mesaji = str(e)
        if len(hata_mesaji) > 500:
            hata_mesaji = hata_mesaji[:500] + "..."
        return f"Üzgünüm, sistemde bir hata oluştu: {hata_mesaji}"
