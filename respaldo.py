import os
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(os.getenv("REELDROP_DATA", Path(__file__).resolve().parent))


def download(url):
    return subprocess.call([
        sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist",
        "--no-overwrites", "-f", "best[ext=mp4]/best", "-P", str(BASE / "Reels"),
        "-o", "%(id)s.%(ext)s", "--", url
    ])


def process(source):
    source = source.lstrip("\ufeff").strip().strip('"')
    if source.startswith("https://"):
        links = [source]
    else:
        path = Path(source) if source else BASE / "lista.txt"
        links = re.findall(r"\[([^\[\]]*)\]", path.read_text(encoding="utf-8-sig"))
    if not links:
        sys.exit("No hay enlaces entre corchetes en la lista.")
    posts = BASE / "posts.txt"
    saved = set(posts.read_text(encoding="utf-8-sig").splitlines()) if posts.exists() else set()
    failed = 0
    for index, link in enumerate(links, 1):
        link = link.strip()
        print(f"[{index}/{len(links)}] {link}", flush=True)
        match = re.fullmatch(r"https://(?:(?:www|m)\.)?instagram\.com/(reels?|p)/([A-Za-z0-9_-]+)/?(?:[?#].*)?", link)
        if not match:
            print("Enlace no valido, omitido.")
            failed += 1
        elif match[1] == "p":
            if link not in saved:
                with posts.open("a", encoding="utf-8") as out:
                    out.write(link + "\n")
                saved.add(link)
            print("Post registrado en posts.txt")
        elif download(f"https://www.instagram.com/reel/{match[2]}/"):
            print("Fallo la descarga.")
            failed += 1
    print(f"Procesados: {len(links)}. Errores: {failed}.")
    return int(bool(failed))


if __name__ == "__main__":
    try:
        sys.exit(process(sys.argv[1] if len(sys.argv) > 1 else input(
            "Enter para usar lista.txt, o pega un enlace o la ruta de otro TXT: ")))
    except (OSError, UnicodeError) as error:
        sys.exit(str(error))
