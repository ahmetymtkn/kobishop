# KOBİ AI Asistan

> YZTA 5. Dönem AI Hackathon — Yapay Zeka Kategorisi  
> **Tema:** KOBİ'lerin Operasyonel Süreçlerinin Yapay Zeka ile Otomasyonu

---

## Problem Tanımı

Küçük ve orta ölçekli işletmeler (KOBİ'ler) günlük operasyonlarını büyük ölçüde manuel olarak yürütmektedir:

- "Siparişim nerede?" soruları işletme sahibinin günde 2-3 saatini alıyor
- Stok tükenmesi fark edildiğinde müşteri çoktan kaybedilmiş oluyor
- Kargo gecikmeleri müşteriye ulaşmadan işletmeye ulaşmıyor
- E-postalar okunmayı, sınıflandırılmayı bekliyor

**KOBİ AI Asistan**, tüm bu süreçleri tek bir yapay zeka destekli platform altında toplayarak işletme sahiplerinin operasyonel yükümlülüklerini minimuma indiriyor.

---

## Özellikler

| Alan | Özellik |
|------|---------|
| 🤖 **AI Asistan** | Gemini Function Calling ile canlı veritabanından sipariş, stok ve gelir analizi |
| 📱 **Telegram Bot** | Müşterilerin sipariş sorgulama, ürün bilgisi ve fiyat öğrenmesini otomatikleştirir |
| 📦 **Sipariş Yönetimi** | Sipariş oluşturma, durum güncelleme, kargo takip kodu atama |
| 📊 **Stok Takibi** | Kritik stok eşiği uyarıları, anlık envanter görünümü |
| 📧 **E-Posta Okuma** | IMAP üzerinden 5 dakikada bir otomatik kontrol + Gemini AI özetleme |
| 🔔 **Bildirim Sistemi** | Sipariş, stok ve e-posta olayları için gerçek zamanlı bildirimler |
| 📈 **Analitik** | Telegram üzerinden en çok sorulan ürünler, sipariş trendleri |

---

## Mimari

```
┌─────────────────────────────────────────────────┐
│              Kullanıcı Katmanı                   │
│  React (Vite + TypeScript + Tailwind CSS)        │
│  Dashboard · Ürünler · Siparişler · Bildirimler  │
└────────────────────┬────────────────────────────┘
                     │ REST API (JWT)
┌────────────────────▼────────────────────────────┐
│              FastAPI Backend                     │
│                                                  │
│  ┌──────────────┐  ┌──────────────────────────┐ │
│  │  AI Agent    │  │    Telegram Bot          │ │
│  │  (Dashboard) │  │    (Müşteri Tarafı)      │ │
│  │              │  │                          │ │
│  │  Function    │  │  Function Calling        │ │
│  │  Calling     │  │  per-user oturum         │ │
│  └──────┬───────┘  └──────────┬───────────────┘ │
│         │                     │                  │
│  ┌──────▼─────────────────────▼───────────────┐ │
│  │           Gemini 2.5 Flash                  │ │
│  └─────────────────────────────────────────────┘ │
│                                                  │
│  ┌─────────────────────────────────────────────┐ │
│  │    E-Posta Servisi (Arka Plan Döngüsü)      │ │
│  │    IMAP → AI Analiz → Bildirim (5 dk'da bir)│ │
│  └─────────────────────────────────────────────┘ │
│                                                  │
│  ┌─────────────────────────────────────────────┐ │
│  │            SQLite Veritabanı                │ │
│  │  İşletmeler · Ürünler · Siparişler          │ │
│  │  Bildirimler · E-Postalar · Telegram        │ │
│  └─────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

---

## Yapay Zeka Yaklaşımı

### 1. Dashboard AI Asistanı — Function Calling Agent

İşletme sahibi doğal dilde soru sorar; Gemini otomatik olarak ilgili veritabanı fonksiyonunu çağırır ve canlı verilerle yanıt üretir.

```
"Bugün kaç siparişim var?"
        ↓
Gemini → siparis_ozeti_getir() fonksiyonunu çağırır
        ↓
SQLite'dan canlı veri çekilir
        ↓
"Bugün 8 siparişiniz var: 3 beklemede, 2 kargoda, 3 teslim edildi.
 Toplam geliriniz ₺1.240. Kritik stok uyarısı: Biber (8 adet kaldı)."
```

**Araçlar (Function Calling):**
- `siparis_ozeti_getir` — toplam sipariş ve gelir
- `son_siparisler_getir` — detaylı sipariş listesi
- `stok_durumu_getir` — kritik stok uyarıları
- `gelir_analizi_getir` — ürün bazlı satış analizi
- `bekleyen_siparisler_getir` — onay bekleyen siparişler
- `kargoda_olan_siparisler_getir` — aktif kargo takibi
- `telegram_analizi_getir` — müşteri davranış içgörüleri

### 2. Telegram Müşteri Botu — Agent per User

Müşteriler Telegram üzerinden sipariş sorgulayabilir, ürün fiyatı öğrenebilir, stok durumu kontrol edebilir. Her kullanıcıya ayrı AI oturumu açılır; konuşmalar birbirine karışmaz.

```
Müşteri: "SP-001234 numaralı siparişim ne oldu?"
        ↓
Bot → siparişi DB'den sorgular
        ↓
"Siparişiniz kargoda! Yurtiçi Kargo, Takip No: TK123456789"
```

### 3. E-Posta AI Analizi — Otomatik Sınıflandırma

Her 5 dakikada bir IMAP ile yeni e-postalar çekilir, Gemini ile analiz edilir:
- **Kategori**: sipariş sorgusu / şikayet / iade / bilgi
- **Öncelik**: yüksek / orta / düşük
- **Aksiyon önerisi**: işletme sahibine yapılacaklar listesi
- **Sipariş eşleşmesi**: e-postadaki sipariş numarası otomatik tespit edilir

---

## Teknoloji Yığını

### Backend
| Teknoloji | Kullanım |
|-----------|---------|
| **FastAPI** + Python | REST API, JWT kimlik doğrulama |
| **Gemini 2.5 Flash** | Function Calling agent, e-posta özetleme |
| **python-telegram-bot** | Telegram bot entegrasyonu |
| **aiosqlite** | Asenkron SQLite veritabanı |
| **IMAP** | E-posta okuma (Gmail, Outlook, Yahoo) |
| **PassLib + Jose** | Şifre hashing (bcrypt) ve JWT |

### Frontend
| Teknoloji | Kullanım |
|-----------|---------|
| **React 18** + TypeScript | Kullanıcı arayüzü |
| **Vite** | Geliştirme ve build aracı |
| **Tailwind CSS** | Stillendirme |
| **TanStack Query** | Sunucu durumu yönetimi |
| **React Router v6** | Sayfa yönlendirme |

---

## Kurulum

### Gereksinimler
- Python 3.11+
- Node.js 18+
- Gemini API Anahtarı ([Google AI Studio](https://aistudio.google.com))
- Telegram Bot Token ([BotFather](https://t.me/botfather))

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

`.env` dosyasını düzenle:
```env
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
SECRET_KEY=your_random_secret_key
```

```bash
uvicorn main:app --reload
```

Uygulama başlangıcında veritabanı otomatik oluşturulur ve demo verisi yüklenir.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Tarayıcı: `http://localhost:5173`

---

## Demo Girişi

```
E-posta: demo@kobi.com
Şifre:   demo1234
```

Demo hesabı: **Demo Tarım Kooperatifi** — 10 ürün, 10 sipariş, Telegram bot entegrasyonu

---

## API Endpoints

| Method | Endpoint | Açıklama |
|--------|----------|---------|
| POST | `/auth/kayit` | Yeni işletme kaydı |
| POST | `/auth/giris` | Giriş → JWT token |
| GET | `/urunler/` | Ürün listesi |
| GET | `/urunler/kritik-stok` | Kritik stok uyarıları |
| POST | `/siparisler/` | Sipariş oluştur |
| PATCH | `/siparisler/{id}/durum` | Sipariş durumu güncelle |
| PATCH | `/siparisler/{id}/kargo-bilgi` | Kargo bilgisi ekle |
| GET | `/analitik/ozet` | Dashboard özet istatistikleri |
| POST | `/ai/chat` | AI asistana soru sor |
| POST | `/eposta/baglan` | IMAP bağlantısı kur |
| GET | `/bildirimler/` | Bildirim listesi |
| GET | `/profil/` | İşletme profili |

---

## Proje Yapısı

```
kobi-ai/
├── backend/
│   ├── main.py                  # FastAPI uygulama girişi, lifespan yönetimi
│   ├── database/
│   │   ├── db.py                # Veritabanı bağlantısı ve şema
│   │   └── seed.py              # Demo veri yükleme
│   ├── services/
│   │   ├── ai_agent.py          # Gemini Function Calling agent
│   │   ├── chatbot_agent.py     # Telegram müşteri botu AI
│   │   ├── telegram_service.py  # Telegram bot handler'ları
│   │   ├── eposta_service.py    # Arka plan e-posta döngüsü
│   │   ├── imap_service.py      # IMAP e-posta çekme
│   │   └── auth.py              # JWT kimlik doğrulama
│   └── routers/
│       ├── auth.py              # Kayıt ve giriş
│       ├── urunler.py           # Ürün CRUD
│       ├── siparisler.py        # Sipariş yönetimi
│       ├── bildirimler.py       # Bildirim sistemi
│       ├── analitik.py          # Dashboard istatistikleri
│       ├── ai_router.py         # AI chat endpoint
│       ├── eposta_router.py     # E-posta bağlantı endpoint
│       └── profil.py            # İşletme profili
└── frontend/
    └── src/
        ├── App.tsx              # Route yapısı ve koruma
        ├── components/
        │   └── Layout.tsx       # Sidebar navigasyon
        ├── pages/
        │   ├── Dashboard.tsx    # Ana panel ve AI chat
        │   ├── Urunler.tsx      # Ürün yönetimi
        │   ├── Sayfalar.tsx     # Siparişler, Bildirimler, Geçmiş
        │   ├── DigerSayfalar.tsx# Profil
        │   └── GirisKayit.tsx   # Auth sayfaları
        └── services/
            └── api.ts           # API istemci katmanı
```

---

## Hackathon Kapsam Uyumu

| Hackathon Alanı | Projede Karşılığı |
|-----------------|-------------------|
| ✅ Müşteri İletişimi Otomasyonu | Telegram botu — sipariş sorgulama, ürün bilgisi |
| ✅ Ürün ve Sipariş Takibi | Dashboard + AI agent canlı veri |
| ✅ Kargo Süreçleri | Kargo firması ve takip kodu yönetimi |
| ✅ Stok ve Envanter Yönetimi | Kritik stok uyarıları, eşik değer sistemi |
| ✅ İş Akışı Otomasyonu | E-posta döngüsü, otomatik bildirimler |
| ✅ Analitik ve İçgörü | Telegram analizi, sipariş trendleri |

---

## Geliştirici

**Ahmet Yılmaz**  
YZTA 5. Dönem — Yapay Zeka Bölümü
