# Telegram Bot Handler'ları.
# python-telegram-bot kütüphanesi ile /start komutu ve metin mesajlarını dinler.

import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from services.chatbot_agent import gelismis_telegram_yanit

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # /start komutuna karşılık hoş geldin mesajı gönderir.
    hosgeldin_mesaji = (
        "👋 Merhaba! KOBİ Yapay Zeka Asistanına hoş geldiniz.\n\n"
        "Ben tüm sistemdeki işletmelere ve ürünlere hakim olan genel bir asistanım. Bana şunları sorabilirsiniz:\n"
        "🔸 Sistemde hangi şirketler (KOBİ'ler) var?\n"
        "🔸 Mavi Butik'in hangi ürünleri var?\n"
        "🔸 Teknosa'nın elinde telefon var mı?\n\n"
        "Size nasıl yardımcı olabilirim?"
    )
    await update.message.reply_text(hosgeldin_mesaji)

async def mesaj_isle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Gelen her metin mesajını AI'ya iletir, yanıtla düzenler.
    # chat_id kullanılarak her kullanıcıya ayrı AI oturumu verilir.
    mesaj = update.message.text
    bilgi_mesaji = await update.message.reply_text("⏳ Sistem taranıyor, yanıtınız hazırlanıyor...")

    try:
        chat_id = str(update.effective_chat.id)
        yanit = await gelismis_telegram_yanit(mesaj, chat_id)
        await bilgi_mesaji.edit_text(yanit)
    except Exception as e:
        await bilgi_mesaji.edit_text(f"❌ Bir hata oluştu: {str(e)}")

def create_bot() -> Application:
    # main.py lifespan'ından çağrılır; bot'u yapılandırıp döner.
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mesaj_isle))
    return app
