import os
from fastapi import Header, HTTPException, status
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "").strip()

async def verify_api_key(x_api_key: str = Header(None, alias="X-API-KEY")):
    # If SECRET_KEY is set in environment, check X-API-KEY header
    if SECRET_KEY:
        if not x_api_key or x_api_key != SECRET_KEY:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Geçersiz veya eksik API Anahtarı (X-API-KEY header)."
            )
    return x_api_key
