import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers import download
from app.utils.cleanup import start_periodic_cleanup

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start periodic cleanup task
    cleanup_task = asyncio.create_task(start_periodic_cleanup(interval_seconds=600))
    yield
    # Shutdown: Cancel cleanup task
    cleanup_task.cancel()

app = FastAPI(
    title="Hirtzirt Video Downloader",
    description="Self-hosted Mac Mini + Docker + Cloudflare Named Tunnel Video Downloader Service",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers
app.include_router(download.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "video-downloader"}

# Mount Static UI Files (PWA Frontend)
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

