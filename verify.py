from pathlib import Path
import hashlib, subprocess, tempfile, zipfile

archive = Path("dist/Reels-Windows-x64.zip")
assert hashlib.sha256(archive.read_bytes()).hexdigest() == archive.with_suffix(".sha256").read_text().split()[0]
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(archive) as z:
        assert "Reels/posts.txt" not in z.namelist()
        assert not z.read("Reels/lista.txt")
        z.extractall(tmp)
    folder = Path(tmp)/"Reels"
    assert (folder/"Descargar Reels.exe").is_file()
    if Path("target/release/reels-rust.exe").exists():
        assert (folder/"DescargarReel.exe").is_file()
    py = folder/"runtime/python.exe"
    subprocess.run([py,"-m","yt_dlp","--version"],cwd=folder,check=True)
    subprocess.run([py,"-c", """
import interfaz as i, time
i.root.deiconify()
i.replace('[https://instagram.com/p/TEST/][error], [https://instagram.com/p/TEST/]')
i.main.invoke()
until=time.time()+30
while i.busy and time.time()<until:
    i.root.update()
    time.sleep(.02)
assert not i.busy and i.failures==['error']
assert (i.base/'posts.txt').read_text().splitlines()==['https://instagram.com/p/TEST/']
i.root.destroy()
"""],cwd=folder,check=True,timeout=45)
print("OK")
