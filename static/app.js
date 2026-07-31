// Register Service Worker
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js')
      .then((reg) => console.log('Service Worker Registered:', reg.scope))
      .catch((err) => console.warn('Service Worker Failed:', err));
  });
}

// State management
let currentParsedData = null;

// DOM Elements
const parseForm = document.getElementById('parse-form');
const urlInput = document.getElementById('url-input');
const btnPaste = document.getElementById('btn-paste');
const btnParse = document.getElementById('btn-parse');
const btnParseText = document.getElementById('btn-parse-text');
const spinnerParse = document.getElementById('spinner-parse');

const resultCard = document.getElementById('result-card');
const mediaThumb = document.getElementById('media-thumb');
const mediaDuration = document.getElementById('media-duration');
const mediaUploader = document.getElementById('media-uploader');
const mediaTitle = document.getElementById('media-title');
const formatSelect = document.getElementById('format-select');

const btnDownload = document.getElementById('btn-download');
const btnDownloadText = document.getElementById('btn-download-text');
const spinnerDownload = document.getElementById('spinner-download');
const iconDownload = document.getElementById('icon-download');
const downloadNote = document.getElementById('download-note');

const btnApiKey = document.getElementById('btn-api-key');
const apiModal = document.getElementById('api-modal');
const btnCloseModal = document.getElementById('btn-close-modal');
const apiKeyInput = document.getElementById('api-key-input');
const btnSaveApiKey = document.getElementById('btn-save-api-key');

const toast = document.getElementById('toast');
const toastMessage = document.getElementById('toast-message');

// API Key Storage Helper
function getApiKey() {
  return localStorage.getItem('MEDIA_DOWNLOADER_API_KEY') || '';
}

function setApiKey(key) {
  localStorage.setItem('MEDIA_DOWNLOADER_API_KEY', key);
}

// Toast Notification Helper
function showToast(message, isError = false) {
  toastMessage.textContent = message;
  if (isError) {
    toast.className = "fixed bottom-5 right-5 z-50 transform opacity-100 translate-y-0 transition-all duration-300 max-w-sm px-4 py-3 rounded-xl shadow-xl text-xs font-semibold flex items-center space-x-2 bg-rose-900/90 text-rose-100 border border-rose-700";
  } else {
    toast.className = "fixed bottom-5 right-5 z-50 transform opacity-100 translate-y-0 transition-all duration-300 max-w-sm px-4 py-3 rounded-xl shadow-xl text-xs font-semibold flex items-center space-x-2 bg-emerald-900/90 text-emerald-100 border border-emerald-700";
  }

  setTimeout(() => {
    toast.className = "fixed bottom-5 right-5 z-50 transform opacity-0 translate-y-20 transition-all duration-300 max-w-sm px-4 py-3 rounded-xl shadow-xl text-xs font-semibold flex items-center space-x-2 bg-slate-900 text-slate-200 border border-slate-700";
  }, 4000);
}

// Format Duration Helper
function formatDuration(seconds) {
  if (!seconds) return 'N/A';
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

// Paste Button
btnPaste.addEventListener('click', async () => {
  try {
    const text = await navigator.clipboard.readText();
    if (text) {
      urlInput.value = text;
      showToast("URL panodan yapıştırıldı.");
    }
  } catch (err) {
    showToast("Panodan okuma izni verilmeli veya URL elle yapıştırılmalı.", true);
  }
});

// API Key Modal Event Handlers
btnApiKey.addEventListener('click', () => {
  apiKeyInput.value = getApiKey();
  apiModal.classList.remove('hidden');
});

btnCloseModal.addEventListener('click', () => {
  apiModal.classList.add('hidden');
});

btnSaveApiKey.addEventListener('click', () => {
  setApiKey(apiKeyInput.value.trim());
  apiModal.classList.add('hidden');
  showToast("API Key kaydedildi.");
});

// URL Parse Form Submit
parseForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const url = urlInput.value.trim();
  if (!url) return;

  // UI Loading State
  btnParse.disabled = true;
  spinnerParse.classList.remove('hidden');
  btnParseText.textContent = "İnceleniyor...";
  resultCard.classList.add('hidden');

  try {
    const headers = { 'Content-Type': 'application/json' };
    const apiKey = getApiKey();
    if (apiKey) {
      headers['X-API-KEY'] = apiKey;
    }

    const response = await fetch('/api/parse', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify({ url: url })
    });

    if (!response.ok) {
      const errData = await response.json();
      throw new Error(errData.detail || 'URL analiz edilemedi.');
    }

    const data = await response.json();
    currentParsedData = data;

    // Populate UI
    mediaTitle.textContent = data.title;
    mediaUploader.textContent = data.uploader || 'Bilinmeyen Yükleyici';
    mediaThumb.src = data.thumbnail || '/icons/icon.svg';
    mediaDuration.textContent = formatDuration(data.duration);

    // Populate Format Select Dropdown
    formatSelect.innerHTML = '';
    data.formats.forEach((fmt, index) => {
      const opt = document.createElement('option');
      opt.value = index; // Store index for reference
      const sizeInfo = fmt.filesize_mb ? ` (~${fmt.filesize_mb} MB)` : '';
      opt.textContent = `${fmt.resolution} [.${fmt.ext}]${sizeInfo} - ${fmt.note || ''}`;
      formatSelect.appendChild(opt);
    });

    resultCard.classList.remove('hidden');
    resultCard.scrollIntoView({ behavior: 'smooth' });
    showToast("Video seçenekleri başarıyla yüklendi.");

  } catch (err) {
    showToast(err.message, true);
  } finally {
    btnParse.disabled = false;
    spinnerParse.classList.add('hidden');
    btnParseText.textContent = "Videoyu İncele";
  }
});

// Media Download Button Click
btnDownload.addEventListener('click', async () => {
  if (!currentParsedData) return;

  const selectedIndex = formatSelect.value;
  const selectedFormat = currentParsedData.formats[selectedIndex];

  if (!selectedFormat) return;

  // UI Loading State
  btnDownload.disabled = true;
  spinnerDownload.classList.remove('hidden');
  iconDownload.classList.add('hidden');
  btnDownloadText.textContent = "İndirme ve Dönüştürme Hazırlanıyor...";
  downloadNote.classList.remove('hidden');

  try {
    const headers = { 'Content-Type': 'application/json' };
    const apiKey = getApiKey();
    if (apiKey) {
      headers['X-API-KEY'] = apiKey;
    }

    const response = await fetch('/api/download', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify({
        url: currentParsedData.url,
        format_id: selectedFormat.format_id,
        is_audio_only: selectedFormat.is_audio_only
      })
    });

    if (!response.ok) {
      const errData = await response.json();
      throw new Error(errData.detail || 'İndirme başarısız oldu.');
    }

    // Extract filename from Header or fallback to title
    const contentDisposition = response.headers.get('content-disposition');
    let filename = `${currentParsedData.title}.${selectedFormat.ext}`;
    if (contentDisposition && contentDisposition.includes('filename=')) {
      const match = contentDisposition.match(/filename="?([^"]+)"?/);
      if (match && match[1]) {
        filename = decodeURIComponent(match[1]);
      }
    }

    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(downloadUrl);

    showToast("İndirme tamamlandı!");

  } catch (err) {
    showToast(err.message, true);
  } finally {
    btnDownload.disabled = false;
    spinnerDownload.classList.add('hidden');
    iconDownload.classList.remove('hidden');
    btnDownloadText.textContent = "İndirmeyi Başlat";
    downloadNote.classList.add('hidden');
  }
});
