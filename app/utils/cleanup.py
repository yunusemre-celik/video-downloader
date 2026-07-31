import os
import time
import asyncio
import logging

logger = logging.getLogger("cleanup")
logging.basicConfig(level=logging.INFO)

DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "/tmp/downloads")
MAX_FILE_AGE_SECONDS = 3600  # 1 hour

def remove_old_files():
    if not os.path.exists(DOWNLOAD_DIR):
        return

    now = time.time()
    for filename in os.listdir(DOWNLOAD_DIR):
        file_path = os.path.join(DOWNLOAD_DIR, filename)
        if os.path.isfile(file_path):
            file_age = now - os.path.getmtime(file_path)
            if file_age > MAX_FILE_AGE_SECONDS:
                try:
                    os.remove(file_path)
                    logger.info(f"Temizlendi: {file_path} (Yaş: {int(file_age)} sn)")
                except Exception as e:
                    logger.error(f"Dosya silinemedi {file_path}: {e}")

async def start_periodic_cleanup(interval_seconds: int = 600):
    """Her 10 dakikada bir 1 saatten eski geçici dosyaları temizler."""
    while True:
        try:
            remove_old_files()
        except Exception as e:
            logger.error(f"Temizlik görevi hatası: {e}")
        await asyncio.sleep(interval_seconds)
