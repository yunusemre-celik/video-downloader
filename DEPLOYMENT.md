# Mac Mini M2 & Cloudflare Permanent Named Tunnel Kurulum ve Dağıtım Kılavuzu

Bu doküman, video indirme uygulamasının **Mac Mini (M2 / 8 GB RAM)** cihazında sıfır bakım ile çalışması, sistem açılışında otomatik devreye girmesi ve Cloudflare Kalıcı Tüneli (Named Tunnel) ile sabit URL/token üzerinden dış dünyaya açılması için hazırlanmıştır.

---

## 📊 1. Cihaz Kaynak Kullanımı (RAM & CPU Analizi)

Mac Mini 8 GB RAM kapasiteniz için bu uygulamanın kaynak tüketim değerleri aşağıdaki şekildedir:

| Servis | Boşta RAM (Idle) | Aktif İndirme RAM | CPU Tüketimi (Boşta) |
| :--- | :--- | :--- | :--- |
| **`web` (FastAPI + yt-dlp)** | ~45 - 60 MB | ~80 - 120 MB | <%0.1 |
| **`tunnel` (cloudflared)** | ~18 - 25 MB | ~20 - 30 MB | <%0.1 |
| **TOPLAM** | **~70 - 85 MB** | **~100 - 150 MB** | **Sıfıra Yakın** |

> [!NOTE]
> 8 GB (8192 MB) RAM'inizin sadece **%1.2 ile %1.8'i** kullanılacaktır. Cihazınızda hiçbir yavaşlama veya ısınma oluşturmaz; arka planda tamamen hissettirmeden çalışır.

---

## 🔒 2. Sabit Tünel (Token Neden Hiç Değişmez?)

Geçici tünel komutları (`cloudflared tunnel --url ...`) her çalıştığında rastgele URL ve geçici secret üretir. Ancak bu projede **Cloudflare Named Tunnel** mimarisi kullanılmıştır:

* Cloudflare Zero Trust panelinden tünel oluşturduğunuzda size **tek bir kalıcı token** (`CLOUDFLARE_TUNNEL_TOKEN`) verilir.
* Bu token `.env` dosyanıza kaydedilir.
* Mac Mini kapansa, yeniden başlasa veya elektrik gitse dahi Docker açıldığında `cloudflared` bu sabit token ile otomatik bağlanır. **URL, token veya secret kesinlikle değişmez.**

---

## 🚀 3. Mac Mini (M2) Adım Adım Kurulum Rehberi

### Adım 1: Docker Desktop Kurulumu (Apple Silicon)
1. Mac Mini üzerinde [Docker Desktop for Mac (Apple Silicon)](https://docs.docker.com/desktop/setup/install/mac-install/) indirip kurun.
2. Docker Desktop uygulamasını açın.
3. **Docker Settings (Çark ikonu) -> General** sekmesine gidin.
4. **"Start Docker Desktop when you log in"** (Oturum açıldığında Docker'ı başlat) seçeneğini işaretleyin. Bu sayede Mac Mini yeniden başladığında Docker otomatik açılacaktır.

---

### Adım 2: Cloudflare Permanent Named Tunnel Oluşturma
1. [Cloudflare Zero Trust Dashboard](https://one.dash.cloudflare.com/)'a giriş yapın.
2. Sol menüden **Networks -> Tunnels** sekmesine tıklayın.
3. **Add a tunnel** butonuna basın ve tünel tipi olarak **Cloudflared** seçip tünelinize bir isim verin (ör. `macmini-downloader`).
4. **Save tunnel** dedikten sonra açılan sayfada **Choose environment** kısmından **Docker** seçeneğini tıklayın.
5. Ekrana gelen komutun içerisindeki `ey...` ile başlayan **uzun token değerini** kopyalayın.
6. **Public Hostname** sekmesinde alan adınızı ve alt alan adınızı ekleyin:
   * **Subdomain:** `indir` (veya istediğiniz önek)
   * **Domain:** `alanadiniz.com`
   * **Service Type:** `HTTP`
   * **URL:** `web:8000` (Docker servis adı `web` olduğu için bu şekilde girilmelidir)
7. Kaydedip çıkın.

---

### Adım 3: Proje Ortam Değişkenlerini (`.env`) Tanımlama
Proje dizinindeki `.env` dosyasını açın (veya `.env.example` dosyasından türetin):

```env
# İstemciden istenen API anahtarınız
SECRET_KEY=sabit_guvenli_anahtariniz_12345

# Cloudflare Dashboard'dan aldığınız sabit token
CLOUDFLARE_TUNNEL_TOKEN=ey...kopyaladiginiz_sabit_token_degeri

# Geçici indirme dizini
DOWNLOAD_DIR=/tmp/downloads
```

---

### Adım 4: Konteynerleri Başlatma
Mac Mini Terminal uygulamasını açın ve proje klasöründe şu komutu çalıştırın:

```bash
docker compose up -d
```

Konteynerlerin durumunu kontrol etmek için:
```bash
docker compose ps
```

`video_downloader_web` ve `video_downloader_tunnel` servislerinin `Up` durumunda olduğunu göreceksiniz.

---

## 📱 4. Mobil ve Masaüstü PWA İndirme ve Kullanım

1. Telefonunuzun tarayıcısından (Safari veya Chrome) `https://indir.alanadiniz.com` adresine gidin.
2. **API Key** butonuna tıklayarak `.env` dosyasında belirlediğiniz `SECRET_KEY` değerini girin.
3. Tarayıcı menüsünden **"Ana Ekrana Ekle" (Add to Home Screen)** seçeneğini belirleyin.
4. Uygulama artık telefonunuzda bağımsız bir mobil uygulama gibi simge şeklinde yer alacaktır.

---

## 🧪 5. Sorun Giderme (Troubleshooting)

* **Konteyner Loglarını İzleme:**
  ```bash
  docker compose logs -f
  ```
* **Konteynerleri Yeniden Başlatma:**
  ```bash
  docker compose restart
  ```
