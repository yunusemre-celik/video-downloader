import os
from fastapi import Header, HTTPException, status
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "").strip()
ALLOW_UNAUTHENTICATED = os.getenv("ALLOW_UNAUTHENTICATED", "").strip().lower() == "true"


async def verify_api_key(x_api_key: str = Header(None, alias="X-API-KEY")):
    if not SECRET_KEY:
        if ALLOW_UNAUTHENTICATED:
            return None
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Sunucu SECRET_KEY yapılandırılmamış."
        )
    if not x_api_key or x_api_key != SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya eksik API Anahtarı (X-API-KEY header)."
        )
    return x_api_key
