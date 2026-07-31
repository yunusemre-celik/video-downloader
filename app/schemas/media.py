from typing import List, Optional
from pydantic import BaseModel, HttpUrl

class ParseRequest(BaseModel):
    url: str

class FormatOption(BaseModel):
    format_id: str
    resolution: str
    ext: str
    filesize_mb: Optional[float] = None
    note: Optional[str] = None
    is_audio_only: bool = False

class ParseResponse(BaseModel):
    url: str
    title: str
    thumbnail: Optional[str] = None
    duration: Optional[int] = None
    uploader: Optional[str] = None
    formats: List[FormatOption]

class DownloadRequest(BaseModel):
    url: str
    format_id: str
    is_audio_only: bool = False
