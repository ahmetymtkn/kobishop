# JWT tabanlı kimlik doğrulama servisi.
# Token oluşturma, doğrulama ve şifre hashleme işlemlerini yönetir.

import os
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# SECRET_KEY .env'den okunur; üretimde mutlaka rastgele uzun bir değer atanmalı.
SECRET_KEY = os.getenv("SECRET_KEY", "gizli_anahtar_degistir")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()  # Authorization: Bearer <token> header'ını bekler

def hash_sifre(sifre: str) -> str:
    # Şifreyi bcrypt ile hashler; veritabanına düz metin asla yazılmaz.
    return pwd_context.hash(sifre)

def sifre_dogrula(sifre: str, hash: str) -> bool:
    # Girilen şifreyi veritabanındaki hash ile karşılaştırır.
    return pwd_context.verify(sifre, hash)

def token_olustur(isletme_id: int) -> str:
    # İşletme ID'si ile 24 saatlik JWT token üretir.
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    return jwt.encode({"sub": str(isletme_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def token_coz(token: str) -> int:
    # Token'ı doğrular ve içinden işletme ID'sini çıkarır.
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload.get("sub"))
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Geçersiz token")

async def aktif_isletme(credentials: HTTPAuthorizationCredentials = Depends(security)) -> int:
    # FastAPI Depends ile route'lara enjekte edilir; geçersiz token → 401.
    return token_coz(credentials.credentials)
