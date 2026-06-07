# Farzetki Downloader

Modern, güçlü ve kullanıcı dostu bir masaüstü video indirme uygulaması.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![PySide6](https://img.shields.io/badge/PySide6-6.7+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Özellikler

- **🎬 Çoklu Platform Desteği** — YouTube, Instagram ve TikTok'tan video indirme
- **⬇️ Tekli İndirme** — URL yapıştır, bilgileri gör, indir
- **📋 Toplu İndirme** — Birden fazla URL'yi aynı anda indirin
- **🎵 Playlist İndirme** — YouTube oynatma listelerini komple veya seçerek indirin
- **🔄 Format Dönüştürücü** — MKV→MP4, WEBM→MP4, MP4→MP3, MP4→WAV
- **📜 İndirme Geçmişi** — Aranabilir ve filtrelenebilir geçmiş kaydı
- **⚙️ Ayarlar** — Dil, indirme klasörü, eşzamanlı indirme limiti, FFmpeg yolu
- **🌐 Çoklu Dil** — Türkçe ve İngilizce arayüz desteği
- **🎨 Modern Tema** — Koyu mavi premium tasarım

## 📋 Gereksinimler

- Python 3.11+
- FFmpeg (isteğe bağlı, kaliteli indirme ve dönüştürme için gerekli)

## 🚀 Kurulum

### 1. Depoyu klonlayın

```bash
git clone https://github.com/FarzetkiTR38/FarzetkiDownloader.git
cd FarzetkiDownloader
```

### 2. Sanal ortam oluşturun

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Bağımlılıkları yükleyin

```bash
pip install -r requirements.txt
```

### 4. Uygulamayı başlatın

```bash
python main.py
```

## 📁 Proje Yapısı

```
FarzetkiDownloader/
├── main.py                 # Uygulama giriş noktası
├── app/                    # Uygulama başlatma ve sabitler
├── core/                   # İş mantığı katmanı
│   ├── downloader/         # yt-dlp wrapper, modeller, sağlayıcılar
│   ├── converter/          # FFmpeg dönüştürücü
│   ├── queue/              # İndirme kuyruğu yöneticisi
│   ├── validators/         # URL ve dosya yolu doğrulama
│   ├── metadata/           # Video meta verisi çıkarma
│   ├── playlist/           # Playlist işleyici
│   └── localization/       # Çoklu dil desteği (TR, EN)
├── ui/                     # Kullanıcı arayüzü
│   ├── windows/            # Ana pencere
│   ├── pages/              # 7 sayfa (Dashboard, İndirici, Toplu, vb.)
│   ├── widgets/            # Yeniden kullanılabilir bileşenler
│   ├── themes/             # Koyu mavi tema
│   └── dialogs/            # Hakkında dialog
├── viewmodels/             # MVVM ViewModel katmanı
├── workers/                # Arka plan iş parçacıkları (QThread)
├── database/               # SQLite veritabanı katmanı
│   └── repositories/       # CRUD işlemleri
├── config/                 # Yapılandırma yöneticisi
└── tests/                  # Birim testleri
```

## 🏗️ Mimari

Uygulama **MVVM (Model-View-ViewModel)** mimarisi kullanmaktadır:

- **View** — PySide6 widget'ları (sayfalar, bileşenler)
- **ViewModel** — İş mantığı ve durum yönetimi
- **Model** — Veri modelleri ve core katmanı

İndirmeler ayrı **QThread** iş parçacıklarında çalışır, böylece arayüz her zaman akıcı kalır.

## 🧪 Testler

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

## 📦 Paketleme (EXE)

Uygulamayı bağımsız bir Windows çalıştırılabilir dosyası olarak derlemek için:

```bash
pip install nuitka
python build.py
```

Tek dosya için:

```bash
python build.py --onefile
```

## ⚙️ Yapılandırma

Varsayılan ayarlar `config/default_config.json` dosyasında bulunur. Kullanıcı ayarları `%LOCALAPPDATA%\FarzetkiDownloader\config.json` dosyasına kaydedilir.

## 🛠️ Teknolojiler

| Teknoloji | Kullanım |
|-----------|----------|
| [Python 3.11+](https://python.org) | Ana dil |
| [PySide6](https://doc.qt.io/qtforpython-6/) | GUI framework |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Video indirme motoru |
| [FFmpeg](https://ffmpeg.org/) | Medya dönüştürme |
| [SQLite](https://sqlite.org/) | Veritabanı |
| [Nuitka](https://nuitka.net/) | EXE paketleme |

## 📝 Lisans

Bu proje MIT lisansı altında yayınlanmıştır.

## 👨‍💻 Geliştirici

**Farzetki** — [GitHub](https://github.com/FarzetkiTR38)