# ⚡ Hirtzirt Video Downloader

A lightweight, high-performance, self-hosted **Cross-Platform Video & Audio Downloader** with a modern **Progressive Web App (PWA)** frontend. Built with **FastAPI**, **yt-dlp**, **FFmpeg**, and **Docker**, it is engineered to run seamlessly on home servers (e.g., Mac Mini M2, Linux VPS, Raspberry Pi) and exposes secure external access via **Cloudflare Named Tunnels**.

---

## ✨ Features

- 🌐 **Multi-Platform Support:** Download high-quality videos and MP3 audio from **YouTube**, **X (Twitter)**, **Instagram**, **TikTok**, and over **1000+** sites supported by `yt-dlp`.
- 🎛️ **Resolution & Format Selection:** Choose between standard resolutions (1080p, 720p, 480p, etc.) or extract high-quality 192kbps MP3 audio directly.
- 📱 **Progressive Web App (PWA):** Installable on iOS (Safari), Android (Chrome), and Desktop as a standalone native-like app with service worker offline caching.
- 🔒 **API Key Authentication:** Protect your server from unauthorized use with Header-based (`X-API-KEY`) authentication and client-side `localStorage` caching.
- 🧹 **Automatic Disk Cleanup:** Integrated FastAPI background worker cleans up processed media files instantly post-download and runs a periodic purge for orphaned files older than 1 hour.
- 🐳 **Zero-Maintenance Docker Stack:** Single `docker-compose` setup bundling the FastAPI backend and Cloudflare Zero Trust tunnel runner with auto-restart policies.
- ⚡ **Minimal Resource Footprint:** Idle RAM usage **~70–85 MB**, CPU load **<0.1%** — runs unnoticed in the background.

---

## 🏗️ Architecture

```
[ Client Devices (iOS / Android PWA / Desktop) ]
                      │
            (HTTPS + X-API-KEY)
                      ▼
        [ Cloudflare Named Tunnel ]
                      │
            (Docker Bridge Network)
                      ▼
     ┌───────────────────────────────────┐
     │ FastAPI Backend & PWA Server      │
     │  ├── Router: POST /api/parse      │
     │  ├── Router: POST /api/download   │
     │  ├── Engine: yt-dlp + FFmpeg      │
     │  └── Worker: Async Disk Cleanup   │
     └───────────────────────────────────┘
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2
- **Core Engine:** `yt-dlp`, `FFmpeg` (audio extraction & stream merging)
- **Frontend:** HTML5, Tailwind CSS, Modern JavaScript (Fetch API), Service Workers, Web Manifest
- **Deployment:** Docker, Docker Compose, Cloudflare Zero Trust (`cloudflared`)

---

## 🚀 Quick Start (Docker Deployment)

### 1. Prerequisites
- [Docker Desktop](https://www.docker.com/) installed on your host machine (Mac Mini, Linux server, etc.).
- A domain managed on [Cloudflare Zero Trust](https://one.dash.cloudflare.com/) (Optional, for secure public access).

### 2. Clone Repository & Environment Setup
```bash
git clone https://github.com/yunusemrecelik/video-downloader.git
cd video-downloader
```

Create your `.env` file from `.env.example`:
```bash
cp .env.example .env
```

Edit `.env` and set your desired `SECRET_KEY` and `CLOUDFLARE_TUNNEL_TOKEN`:
```env
# Custom secret key to protect your endpoints
SECRET_KEY=your_custom_secure_api_key_here

# Permanent Cloudflare Tunnel Token (from Zero Trust Dashboard)
CLOUDFLARE_TUNNEL_TOKEN=ey...your_permanent_token

# Temporary Download Directory
DOWNLOAD_DIR=/tmp/downloads
```

### 3. Run Containers
Launch the stack using Docker Compose:
```bash
docker compose up -d
```

Verify that both `video_downloader_web` and `video_downloader_tunnel` are running:
```bash
docker compose ps
```

---

## 🔑 Security & Configuration

1. **API Key Setup in UI:**
   - Open your app in the browser (e.g., `https://indir.yourdomain.com`).
   - Click the **API Key** button in the header.
   - Enter the `SECRET_KEY` value set in your `.env` file.
   - The key is securely saved in your browser's `localStorage` and sent with every request via `X-API-KEY` header.

2. **Cloudflare Permanent Named Tunnel:**
   - Go to Cloudflare Zero Trust Dashboard -> **Networks -> Tunnels**.
   - Create a Named Tunnel (Docker connector) and copy the tunnel token.
   - Configure Public Hostname to route HTTP traffic to `web:8000`.
   - The token is permanent, ensuring your domain remains connected even after system reboots.

---

## 📊 Resource Footprint (Mac Mini M2 benchmark)

| Service | Idle RAM | Active Download RAM | Idle CPU |
| :--- | :--- | :--- | :--- |
| **`web` (FastAPI + yt-dlp)** | ~45–60 MB | ~80–120 MB | < 0.1% |
| **`tunnel` (cloudflared)** | ~18–25 MB | ~20–30 MB | < 0.1% |
| **TOTAL** | **~70–85 MB** | **~100–150 MB** | **Near Zero** |

---

## 🧪 Local Testing & Development

Install dependencies locally:
```bash
pip install -r requirements.txt
```

Run dev server:
```bash
uvicorn app.main:app --reload --port 8000
```

Run test suite:
```bash
pytest
```

---

## 📄 License

This project is open-source under the [MIT License](LICENSE).
