#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Video Toplu MP4 İndirici
================================
links.txt dosyasındaki YouTube linklerini toplu olarak
MP4 formatında indirir.

Kullanım:
    python download.py
"""

import os
import sys
import time
import shutil
from datetime import datetime

# Windows terminal encoding düzeltmesi (cp1254 -> utf-8)
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

try:
    import yt_dlp
except ImportError:
    print("=" * 60)
    print("  HATA: yt-dlp kütüphanesi yüklü değil!")
    print("  Yüklemek için şu komutu çalıştırın:")
    print("    pip install yt-dlp")
    print("=" * 60)
    sys.exit(1)


# ─── Ayarlar ────────────────────────────────────────────────
LINKS_FILE = "links.txt"
DOWNLOAD_DIR = "downloads"
FAILED_FILE = "failed.txt"
# ────────────────────────────────────────────────────────────


def check_ffmpeg():
    """ffmpeg yüklü mü kontrol eder."""
    if shutil.which("ffmpeg") is None:
        print("=" * 60)
        print("  ⚠️  UYARI: ffmpeg bulunamadı!")
        print("  Video ve ses ayrı stream'lerde olan videolarda")
        print("  en iyi kalite elde edilemeyebilir.")
        print("")
        print("  ffmpeg yüklemek için:")
        print("    https://ffmpeg.org/download.html")
        print("  veya: winget install ffmpeg")
        print("=" * 60)
        print()
        return False
    return True


def read_links(filepath):
    """links.txt dosyasından YouTube linklerini okur."""
    if not os.path.exists(filepath):
        print(f"HATA: '{filepath}' dosyası bulunamadı!")
        print(f"Lütfen '{filepath}' dosyası oluşturun ve her satıra bir YouTube linki yazın.")
        sys.exit(1)

    links = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            # Boş satırları ve yorumları atla
            if not line or line.startswith("#"):
                continue
            # Basit URL kontrolü
            if "youtube.com" in line or "youtu.be" in line:
                links.append(line)
            else:
                print(f"  ⚠️  Satır {line_num}: Geçersiz YouTube linki atlandı: {line}")

    return links


def get_downloaded_videos(download_dir):
    """Daha önce indirilmiş videoların başlıklarını döndürür."""
    if not os.path.exists(download_dir):
        return set()
    return set(
        os.path.splitext(f)[0]
        for f in os.listdir(download_dir)
        if f.endswith(".mp4")
    )


def create_progress_hook(video_num, total_videos):
    """İndirme ilerleme göstergesi oluşturur."""
    def progress_hook(d):
        if d["status"] == "downloading":
            percent = d.get("_percent_str", "???%").strip()
            speed = d.get("_speed_str", "???").strip()
            eta = d.get("_eta_str", "???").strip()
            print(
                f"\r  📥 İndiriliyor: {percent} | Hız: {speed} | Kalan: {eta}   ",
                end="",
                flush=True,
            )
        elif d["status"] == "finished":
            print(f"\r  ✅ İndirildi! Birleştiriliyor...                          ", flush=True)
    return progress_hook


def download_video(url, download_dir, video_num, total_videos, has_ffmpeg):
    """Tek bir videoyu MP4 olarak indirir."""
    
    outtmpl_str = os.path.join(download_dir, "%(title)s.%(ext)s")

    ydl_opts = {
        # En iyi video+ses, MP4 tercih et
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best" if has_ffmpeg else "best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": outtmpl_str,
        "progress_hooks": [create_progress_hook(video_num, total_videos)],
        # Dosya adından sorunlu karakterleri temizle
        "restrictfilenames": False,
        "windowsfilenames": True,
        # Zaten varsa atla
        "nooverwrites": True,
        # Sessiz mod (sadece bizim mesajlarımız görünsün)
        "quiet": True,
        "no_warnings": True,
        # Hata durumunda devam et
        "ignoreerrors": False,
        # Node.js'i JavaScript runtime olarak kullan (YouTube için gerekli)
        "js_runtimes": {"node": {}},
        # Postprocessor - ffmpeg varsa kullan
        "postprocessors": [
            {
                "key": "FFmpegVideoConvertor",
                "preferedformat": "mp4",
            }
        ] if has_ffmpeg else [],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Önce video bilgisini al
            info = ydl.extract_info(url, download=False)
            title = info.get("title", "Bilinmeyen Video")
            duration = info.get("duration", 0)
            duration_str = time.strftime("%M:%S", time.gmtime(duration)) if duration else "??:??"
            
            print(f"\n[{video_num}/{total_videos}] 🎬 {title} ({duration_str})")
            
            # Dosya zaten var mı kontrol et
            expected_file = ydl.prepare_filename(info)
            # .mp4 uzantısıyla kontrol et
            mp4_file = os.path.splitext(expected_file)[0] + ".mp4"
            if os.path.exists(mp4_file):
                print(f"  ⏭️  Zaten indirilmiş, atlanıyor...")
                return True, title

            # İndir
            ydl.download([url])
            return True, title
            
    except Exception as e:
        error_msg = str(e)
        print(f"\n  ❌ HATA: {error_msg[:100]}")
        return False, error_msg


def main():
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║         🎬 YouTube Toplu MP4 İndirici 🎬               ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()

    # ffmpeg kontrolü
    has_ffmpeg = check_ffmpeg()

    # Linkleri oku
    links = read_links(LINKS_FILE)
    
    if not links:
        print("HATA: links.txt dosyasında geçerli YouTube linki bulunamadı!")
        print("Her satıra bir YouTube linki yazın.")
        sys.exit(1)

    print(f"📋 Toplam {len(links)} video bulundu.")
    print(f"📂 İndirme klasörü: {os.path.abspath(DOWNLOAD_DIR)}")
    print()

    # İndirme klasörünü oluştur
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    # İstatistikler
    successful = 0
    failed = 0
    skipped = 0
    failed_list = []
    start_time = time.time()

    # Her videoyu indir
    for i, url in enumerate(links, 1):
        success, info = download_video(url, DOWNLOAD_DIR, i, len(links), has_ffmpeg)
        
        if success:
            successful += 1
        else:
            failed += 1
            failed_list.append((url, info))

    # Geçen süre
    elapsed = time.time() - start_time
    elapsed_str = time.strftime("%H:%M:%S", time.gmtime(elapsed))

    # Başarısız olanları dosyaya yaz
    if failed_list:
        with open(FAILED_FILE, "w", encoding="utf-8") as f:
            f.write(f"# Başarısız İndirmeler - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Toplam: {len(failed_list)} başarısız\n\n")
            for url, error in failed_list:
                f.write(f"{url}\n  Hata: {error}\n\n")

    # Sonuç raporu
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                    📊 SONUÇ RAPORU                      ║")
    print("╠══════════════════════════════════════════════════════════╣")
    print(f"║  ✅ Başarılı  : {successful:>4} video                          ║")
    print(f"║  ❌ Başarısız : {failed:>4} video                          ║")
    print(f"║  📁 Toplam    : {len(links):>4} video                          ║")
    print(f"║  ⏱️  Süre      : {elapsed_str:>8}                              ║")
    print("╠══════════════════════════════════════════════════════════╣")
    print(f"║  📂 Klasör: {os.path.abspath(DOWNLOAD_DIR):<44} ║")
    if failed_list:
        print(f"║  📝 Başarısız liste: {FAILED_FILE:<36} ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()


if __name__ == "__main__":
    main()
