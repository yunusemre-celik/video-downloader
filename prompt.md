# Cross-Platform Video Downloader - Geliştirme ve Kurulum Planı (Mac Mini + Docker + Cloudflare Tunnel)

Bu belge, Gemini 3.6 (AntiGravity) yapay zeka kodlama asistanına adım adım komut vererek Mac Mini üzerinde çalışacak, Docker ile konteynerize edilmiş ve Cloudflare Kalıcı Tünel (Named Tunnel) ile dış dünyaya güvenli şekilde açılacak kişisel bir video indirme uygulaması oluşturmak amacıyla güncellenmiştir.

---

## 1. Proje Amacı ve Genel Bakış

* **Amaç:** Mac Mini üzerinde çalışan, istenildiğinde Docker sayesinde başka bir cihaza (Linux VPS, Raspberry Pi vb.) saniyeler içinde taşınabilen, PWA (Progressive Web App) destekli kişisel bir video indirme yazılımı geliştirmek.
* **Erişim Mimarisi:** Cloudflare Zero Trust (Named Tunnel) kullanılarak sabit bir alt alan adı (ör. `indir.alanadiniz.com`) üzerinden erişim sağlanacaktır. Mac Mini kapansa veya yeniden başlasa dahi tünel token'ı sabit kalacak, URL ve anahtarlar kesinlikle değişmeyecektir.
* **Desteklenen Platformlar:** YouTube, X (Twitter), Instagram, TikTok ve `yt-dlp` tarafından desteklenen tüm medya platformları.
* **Temel İşlevler:**
  * Video URL analizi ve kalite/format seçeneklerinin (1080p, 720p, MP3 ses vb.) listelenmesi.
  * Sunucu tarafında ses ve görüntünün FFmpeg ile birleştirilmesi.
  * İndirilen medyanın istemciye aktarılması ve geçici dosyaların otomatik temizlenmesi.
  * Güvenlik için sabit API Key koruması.

---

## 2. Teknoloji Yığını ve Mimari

* **Host Cihaz:** Mac Mini (macOS)
* **Konteynerizasyon:** Docker, Docker Compose
* **Dış Dünya Erişimi (Tünel):** Cloudflare Zero Trust (`cloudflared` konteyneri - Sabit Token ile)
* **Backend:** Python 3.11+, FastAPI, Uvicorn, `yt-dlp`, FFmpeg
* **Frontend:** HTML5, Tailwind CSS, Modern JavaScript (Fetch API), PWA (Service Worker, Web App Manifest)

---

## 3. Katmanlı Action Plan ve AntiGravity Geliştirme Promptları

### FAZ 1: Backend Servis Mimarisi ve yt-dlp Entegrasyonu

#### Faz 1.1: Proje Yapısı ve Bağımlılıkların Tanımlanması
* **Prompt:**
  > "FastAPI tabanlı bir video indirme uygulaması için modüler bir Python proje yapısı oluştur. `requirements.txt` dosyasını `fastapi`, `uvicorn`, `yt-dlp`, `pydantic`, `python-multipart` kütüphanelerini içerecek şekilde hazırla. Proje dizin yapısını `app/main.py`, `app/services/downloader.py`, `app/routers/download.py`, `app/schemas/media.py` ve `app/utils/cleanup.py` şeklinde kurgula."

#### Faz 1.2: Media Parsing (URL Analiz) Endpoint'i
* **Prompt:**
  > "`app/services/downloader.py` dosyası içinde `yt-dlp` kütüphanesini kullanarak verilen bir URL'nin metadata bilgilerini çıkartan bir sınıf oluştur. Video başlığı, kapak resmi (thumbnail), mevcut video çözünürlükleri (1080p, 720p, 480p) ve ses formatı (mp3) listesini dönen asenkron bir `extract_info` fonksiyonu yaz. Bu servisi `/api/parse` POST uç noktasına bağla. Gelen istek gövdesinde `url` parametresini Pydantic modeli ile doğrula."

#### Faz 1.3: Media Download ve Stream Endpoint'i
* **Prompt:**
  > "`app/services/downloader.py` içine seçilen format ve çözünürlükte medyayı indiren fonksiyonu ekle. Yüksek kalitede video ve ses ayrı akışlar halinde geliyorsa FFmpeg kullanarak bunları arka planda birleştir. İndirme tamamlandıktan sonra dosyayı `FileResponse` ile istemciye sunan ve indirme bittikten sonra geçici dosyayı sunucudan silen `/api/download` uç noktasını oluştur."

#### Faz 1.4: Otomatik Geçici Dosya Temizliği
* **Prompt:**
  > "Sunucu diskinde biriken tamamlanmamış veya indirilip teslim edilmiş geçici dosyaları belirli aralıklarla temizleyen bir arka plan görevi (Background Task) yaz. `app/utils/cleanup.py` içerisinde 1 saatten eski dosyaları tespit edip silen mantığı kurgula ve FastAPI başlangıç olayına (startup event) bağla."

---

### FAZ 2: Frontend ve PWA Arayüz Geliştirme

#### Faz 2.1: Duyarlı (Responsive) Kullanıcı Arayüzü
* **Prompt:**
  > "Mobil ve masaüstü uyumlu tek sayfalık bir web arayüzü (`index.html`) oluştur. Tailwind CSS kullan. Arayüzde bir URL girdi alanı, 'İncele' butonu, video kapağını ve başlığını gösteren bir önizleme kartı, çözünürlük/format seçebilmek için açılır menü ve 'İndir' butonu bulunsun. İndirme esnasında yükleme durumu göstergesi (spinner / progress bar) ekle."

#### Faz 2.2: Frontend JavaScript ve API Entegrasyonu
* **Prompt:**
  > "Arayüz için `app.js` dosyasını yaz. Kullanıcı URL yapıştırıp 'İncele' butonuna bastığında `/api/parse` uç noktasına istek atsın. Gelen JSON yanıtına göre format seçeneklerini ekrana doldursun. Kullanıcı format seçip 'İndir' butonuna bastığında `/api/download` uç noktasına istek atarak dosyanın tarayıcı üzerinden doğrudan indirilmesini sağlasın."

#### Faz 2.3: PWA Yapılandırması (Mobil & Masaüstü Yüklenebilirlik)
* **Prompt:**
  > "Bu web uygulamasının mobil cihazlarda ve masaüstünde bir native uygulama gibi yüklenebilmesi için `manifest.json` ve `sw.js` (Service Worker) dosyalarını oluştur. `manifest.json` dosyasında uygulama adı, ikonlar, `start_url`, `display: standalone` ve tema renklerini tanımla. `index.html` içinde Service Worker kaydını gerçekleştir."

---

### FAZ 3: Güvenlik ve Yetkilendirme

#### Faz 3.1: API Key Koruması
* **Prompt:**
  > "Uygulamanın sadece yetkili kullanıcılar tarafından kullanılabilmesi için basit bir API Key mekanizması ekle. `.env` dosyasından okunacak `SECRET_KEY` değerini kontrol eden bir FastAPI Dependency yaz. Frontend üzerinde kullanıcıdan tek seferlik bu anahtarı girmesini iste ve LocalStorage üzerinde saklayarak tüm API isteklerinin header kısmında (`X-API-KEY`) sunucuya iletilmesini sağla."

---

### FAZ 4: Dockerize Etme ve Kalıcı Cloudflare Tüneli Kurulumu

#### Faz 4.1: Dockerfile Hazırlığı
* **Prompt:**
  > "FastAPI uygulaması için bir `Dockerfile` yaz. Python 3.11-slim imajı kullan. Paket yöneticisi ile `ffmpeg` kurulumunu yap. Uygulama dosyalarını kopyala, bağımlılıkları yükle ve Uvicorn sunucusunu 8000 portunda çalıştır."

#### Faz 4.2: Docker Compose ve Cloudflare Named Tunnel Entegrasyonu
* **Prompt:**
  > "İki servisten oluşan bir `docker-compose.yml` dosyası oluştur:
  > 1. `web` servisi: Dockerfile'dan derlenen FastAPI uygulaması (`restart: unless-stopped` politikası ile).
  > 2. `tunnel` servisi: `cloudflare/cloudflared:latest` imajını kullanan tünel servisi. Tünel servisi komut olarak `tunnel --no-autoupdate run --token ${CLOUDFLARE_TUNNEL_TOKEN}` çalıştırsın ve `.env` dosyasındaki sabit `CLOUDFLARE_TUNNEL_TOKEN` değişkenini okusun.
  > İki servis aynı Docker ağında (`network`) bulunsun ve tünel `http://web:8000` adresini hedeflesin."

#### Faz 4.3: Mac Mini Otomatik Başlatma ve Deployment Yönergesi
* **Prompt:**
  > "Mac Mini yeniden başladığında Docker konteynerlerinin otomatik devreye girmesi için takip edilmesi gereken adımları ve Cloudflare Dashboard üzerinden bir defaya mahsus kalıcı tünel (Named Tunnel) ve token oluşturma adımlarını açıklayan bir `DEPLOYMENT.md` dokümanı hazırla."

---

## 4. Test ve Doğrulama Adımları

* **Yerel Konteyner Testi:** Mac Mini üzerinde `docker compose up -d` komutu ile konteynerlerin ayağa kalktığını ve `localhost:8000` adresinden uygulamanın çalıştığını doğrulayın.
* **Kalıcı Tünel Testi:** Mac Mini'yi yeniden başlatın (reboot). Cihaz açıldığında hiçbir komut çalıştırmadan veya token girmeden belirlediğiniz alan adı (`indir.alanadiniz.com`) üzerinden uygulamaya erişilebildiğini kontrol edin.
* **Mobil PWA Testi:** Telefon tarayıcısından tünel adresine girerek "Ana Ekrana Ekle" butonunun aktifleştiğini ve uygulamanın tek tıkla açıldığını doğrulayın.