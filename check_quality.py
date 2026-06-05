import yt_dlp

ydl = yt_dlp.YoutubeDL({"quiet": True, "js_runtimes": {"nodejs": {}}})
info = ydl.extract_info("https://youtu.be/3Q_PkLHtriE?si=2amMRWBNbXvkXLyk", download=False)

print("=== Progressive (video+ses birlikte) - ffmpeg GEREKTIRMEZ ===")
for f in info["formats"]:
    if f.get("ext") == "mp4" and f.get("vcodec") != "none" and f.get("acodec") != "none":
        h = f.get("height", "?")
        note = f.get("format_note", "")
        size = f.get("filesize")
        size_str = f"{size // 1024 // 1024}MB" if size else "?"
        print(f"  {h}p - {note} - {size_str}")

print()
print("=== Adaptive (sadece video) - ffmpeg ile birlestirilir ===")
for f in info["formats"]:
    if f.get("ext") == "mp4" and f.get("vcodec") != "none" and f.get("acodec") == "none":
        h = f.get("height", "?")
        note = f.get("format_note", "")
        size = f.get("filesize")
        size_str = f"{size // 1024 // 1024}MB" if size else "?"
        print(f"  {h}p - {note} - {size_str}")
