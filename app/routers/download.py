import os
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse

from app.schemas.media import ParseRequest, ParseResponse, DownloadRequest
from app.services.downloader import DownloaderService
from app.security import verify_api_key

router = APIRouter(prefix="/api", dependencies=[Depends(verify_api_key)])

@router.post("/parse", response_model=ParseResponse)
async def parse_url(payload: ParseRequest):
    if not payload.url or not payload.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Geçerli bir URL giriniz.")
    try:
        data = await DownloaderService.extract_info(payload.url)
        return data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

def cleanup_temp_file(file_path: str):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass

@router.post("/download")
async def download_media(payload: DownloadRequest, background_tasks: BackgroundTasks):
    if not payload.url or not payload.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Geçerli bir URL giriniz.")
    try:
        file_path = await DownloaderService.download_media(
            url=payload.url,
            format_id=payload.format_id,
            is_audio_only=payload.is_audio_only
        )
        
        filename = os.path.basename(file_path)
        # Add background task to delete file after sending to client
        background_tasks.add_task(cleanup_temp_file, file_path)

        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
