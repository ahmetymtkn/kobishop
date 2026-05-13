# KobiShop Backend Ana Giriş Noktası
# FastAPI uygulamasını, rotaları ve arka plan servislerini (bot, e-posta) başlatır.

import asyncio
import threading
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.db import init_db
from database.seed import seed
from routers.auth import router as auth_router
from routers.urunler import router as urun_router
from routers.siparisler import router as siparis_router
from routers.bildirimler import bildirim_router
from routers.analitik import analitik_router
from routers.ai_router import ai_router
from routers.eposta_router import eposta_router
from routers.profil import profil_router
from services.telegram_service import create_bot
from services.eposta_service import eposta_kontrol_dongusu

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed()

    bot_app = create_bot()
    await bot_app.initialize()
    await bot_app.start()
    
    # Reload çakışmasını engellemek için eski bağlantının kapanmasını bekle
    await asyncio.sleep(1.5)
    
    try:
        await bot_app.updater.start_polling(drop_pending_updates=True)
        print("✅ Telegram botu başlatıldı")
    except Exception as e:
        print(f"⚠️ Telegram botu polling hatası (Önemli değil): {e}")

    # E-posta döngüsü
    eposta_task = asyncio.create_task(eposta_kontrol_dongusu())
    print("✅ E-posta kontrol döngüsü başlatıldı")

    yield

    # Kapanışta botu durdur
    try:
        if bot_app.updater and bot_app.updater.running:
            await bot_app.updater.stop()
        await bot_app.stop()
        await bot_app.shutdown()
    except Exception:
        pass
        
    eposta_task.cancel()

app = FastAPI(title="KOBİ AI Asistan API", version="2.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in [auth_router, urun_router, siparis_router,
               bildirim_router, analitik_router, ai_router, eposta_router, profil_router]:
    app.include_router(router)

@app.get("/health")
async def health():
    return {"status": "ok", "versiyon": "2.0.0"}
