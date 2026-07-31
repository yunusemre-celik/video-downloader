import os
import uuid
import asyncio
import logging
from typing import Dict, Any, List
import yt_dlp

from app.schemas.media import ParseResponse, FormatOption

logger = logging.getLogger("downloader")
DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "/tmp/downloads")

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

class DownloaderService:

    @staticmethod
    def _extract_info_sync(url: str) -> Dict[str, Any]:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return ydl.sanitize_info(info)

    @classmethod
    async def extract_info(cls, url: str) -> ParseResponse:
        loop = asyncio.get_event_loop()
        try:
            info = await loop.run_in_executor(None, cls._extract_info_sync, url)
        except Exception as e:
            logger.error(f"yt-dlp extract_info hatası: {e}")
            raise ValueError(f"Video bilgileri alınamadı: {str(e)}")

        title = info.get('title', 'Untitled Video')
        thumbnail = info.get('thumbnail')
        duration = info.get('duration')
        uploader = info.get('uploader')

        raw_formats = info.get('formats', [])
        format_options: List[FormatOption] = []
        seen_resolutions = set()

        # Preset resolution options filtering for clean UI selection
        standard_resolutions = ["1080p", "720p", "480p", "360p"]
        
        # Audio option first
        format_options.append(
            FormatOption(
                format_id="bestaudio/best",
                resolution="MP3 Ses (Sadece Ses)",
                ext="mp3",
                note="Yüksek Kalite Ses Akışı",
                is_audio_only=True
            )
        )

        for fmt in raw_formats:
            height = fmt.get('height')
            format_id = fmt.get('format_id')
            ext = fmt.get('ext', 'mp4')
            vcodec = fmt.get('vcodec', 'none')
            
            if height and vcodec != 'none':
                res_label = f"{height}p"
                if res_label not in seen_resolutions:
                    seen_resolutions.add(res_label)
                    filesize = fmt.get('filesize') or fmt.get('filesize_approx')
                    filesize_mb = round(filesize / (1024 * 1024), 1) if filesize else None
                    
                    # yt-dlp format selector logic for specific height
                    best_fmt_selector = f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best"
                    
                    format_options.append(
                        FormatOption(
                            format_id=best_fmt_selector,
                            resolution=f"{height}p HD" if height >= 720 else f"{height}p SD",
                            ext="mp4",
                            filesize_mb=filesize_mb,
                            note=fmt.get('format_note'),
                            is_audio_only=False
                        )
                    )

        # Fallback if no specific height formats found
        if len(format_options) == 1:
            format_options.append(
                FormatOption(
                    format_id="bestvideo+bestaudio/best",
                    resolution="En Yüksek Kalite",
                    ext="mp4",
                    note="Otomatik En İyi Kalite",
                    is_audio_only=False
                )
            )

        return ParseResponse(
            url=url,
            title=title,
            thumbnail=thumbnail,
            duration=duration,
            uploader=uploader,
            formats=format_options
        )

    @staticmethod
    def _download_sync(url: str, format_id: str, is_audio_only: bool) -> str:
        unique_id = str(uuid.uuid4())[:8]
        out_template = os.path.join(DOWNLOAD_DIR, f"%(title).50s_{unique_id}.%(ext)s")

        if is_audio_only:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': out_template,
                'quiet': True,
                'no_warnings': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }
        else:
            ydl_opts = {
                'format': format_id if format_id else 'bestvideo+bestaudio/best',
                'outtmpl': out_template,
                'merge_output_format': 'mp4',
                'quiet': True,
                'no_warnings': True,
            }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if is_audio_only:
                # Replace extension with mp3 as postprocessor converts it
                base, _ = os.path.splitext(filename)
                filename = f"{base}.mp3"
            elif not os.path.exists(filename):
                # Merged file might end with .mp4
                base, _ = os.path.splitext(filename)
                if os.path.exists(f"{base}.mp4"):
                    filename = f"{base}.mp4"
            
            return filename

    @classmethod
    async def download_media(cls, url: str, format_id: str, is_audio_only: bool) -> str:
        loop = asyncio.get_event_loop()
        try:
            file_path = await loop.run_in_executor(
                None, cls._download_sync, url, format_id, is_audio_only
            )
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"İndirilen dosya bulunamadı: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"yt-dlp indirme hatası: {e}")
            raise RuntimeError(f"İndirme başarısız oldu: {str(e)}")
