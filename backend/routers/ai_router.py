# Dashboard AI Asistan rotası.
# İşletme sahibi soru sorar; Gemini Function Calling ile canlı veritabanı verisi çekilerek yanıtlanır.

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from services.auth import aktif_isletme
from services.ai_agent import ai_sor

ai_router = APIRouter(prefix="/ai", tags=["ai"])

class ChatForm(BaseModel):
    mesaj: str

@ai_router.post("/chat")
async def chat(form: ChatForm, isletme_id: int = Depends(aktif_isletme)):
    # İşletme sahibinin mesajını AI'ya iletir; yanıt her zsa Türkçe ve işletmeye özel döner.
    yanit = await ai_sor(form.mesaj, isletme_id)
    return {"yanit": yanit}
