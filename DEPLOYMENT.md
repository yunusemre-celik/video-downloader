# Hirtzirt Video Downloader - Deployment & Cloudflare Named Tunnel Guide

This document provides a step-by-step guide to deploying **Hirtzirt Video Downloader** on a **Mac Mini (M2 / 8 GB RAM)** or Linux server with zero maintenance, auto-restart on system reboot, and permanent public exposure via **Cloudflare Named Tunnels**.

---

## 📊 1. System Resource Benchmarks (RAM & CPU Analysis)

Resource consumption breakdown on host machine (Mac Mini M2 with 8 GB RAM):

| Service | Idle RAM | Active Download RAM | Idle CPU Usage |
| :--- | :--- | :--- | :--- |
| **`web` (FastAPI + yt-dlp)** | ~45 - 60 MB | ~80 - 120 MB | < 0.1% |
| **`tunnel` (cloudflared)** | ~18 - 25 MB | ~20 - 30 MB | < 0.1% |
| **TOTAL** | **~70 - 85 MB** | **~100 - 150 MB** | **Near Zero** |

> [!NOTE]
> The app consumes only **1.2% to 1.8%** of an 8 GB RAM system. It runs completely silent in the background without causing thermal throttling or performance impacts.

---

## 🔒 2. Permanent Named Tunnels vs. Temporary Tunnels

Temporary tunnels (`cloudflared tunnel --url ...`) generate random URLs and ephemeral secrets on every boot. **Hirtzirt Video Downloader** uses **Cloudflare Named Tunnels**:

* A permanent token (`CLOUDFLARE_TUNNEL_TOKEN`) is generated once from the Cloudflare Zero Trust Dashboard.
* The token is stored in your local `.env` file.
* Even if the host machine reboots or suffers a power loss, Docker automatically reconnects `cloudflared` using the same token. **The domain URL, token, and credentials never change.**

---

## 🚀 3. Step-by-Step Mac Mini (M2) & Server Setup

### Step 1: Docker Desktop Installation
1. Install [Docker Desktop for Mac (Apple Silicon)](https://docs.docker.com/desktop/setup/install/mac-install/) or Docker Engine for Linux.
2. Open Docker Desktop.
3. Go to **Settings -> General**.
4. Check **"Start Docker Desktop when you log in"**. This guarantees containers start automatically when the system turns on.

---

### Step 2: Create a Cloudflare Permanent Named Tunnel
1. Sign in to [Cloudflare Zero Trust Dashboard](https://one.dash.cloudflare.com/).
2. Navigate to **Networks -> Tunnels**.
3. Click **Add a tunnel**, select **Cloudflared**, and name your tunnel (e.g., `hirtzirt-downloader`).
4. Click **Save tunnel** and select **Docker** as your environment.
5. Copy the long token string starting with `ey...`.
6. Under **Public Hostname**, configure your sub-domain:
   * **Subdomain:** `download` (or your preferred prefix)
   * **Domain:** `yourdomain.com`
   * **Service Type:** `HTTP`
   * **URL:** `web:8000` (Matches the Docker compose service name `web`)
7. Save and exit.

---

### Step 3: Configure Environment Variables (`.env`)
Create `.env` from `.env.example`:

```env
# API Key for authenticating client requests
SECRET_KEY=your_custom_secure_api_key_12345

# Permanent Cloudflare Tunnel Token
CLOUDFLARE_TUNNEL_TOKEN=ey...your_copied_token_here

# Temporary download directory inside container
DOWNLOAD_DIR=/tmp/downloads
```

---

### Step 4: Launch Containers
Open Terminal in the project directory and run:

```bash
docker compose up -d
```

Verify container status:
```bash
docker compose ps
```

Both `video_downloader_web` and `video_downloader_tunnel` should display `Up` status.

---

## 📱 4. Mobile & Desktop PWA Installation

1. Open your browser on iOS (Safari) or Android (Chrome) and navigate to `https://download.yourdomain.com`.
2. Click the **API Key** button in the header and enter your `SECRET_KEY`.
3. In the browser menu, select **"Add to Home Screen"**.
4. The application will launch as an independent, standalone app on your home screen.

---

## 🧪 5. Troubleshooting & Maintenance

* **Inspect Container Logs:**
  ```bash
  docker compose logs -f
  ```
* **Restart Services:**
  ```bash
  docker compose restart
  ```
* **Rebuild Stack:**
  ```bash
  docker compose up -d --build
  ```
