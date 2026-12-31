import os, shutil, sys, subprocess, zipfile, hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
assert sys.version_info[:2] == (3, 14) and sys.maxsize > 2**32
src = Path(sys.base_prefix)
out = Path("dist/Reels")
rt = out / "runtime"
rt.mkdir(parents=True)
for name in ["python.exe","pythonw.exe","python3.dll","python314.dll","vcruntime140.dll","vcruntime140_1.dll","LICENSE.txt"]:
    shutil.copy(src/name,rt)
ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "site-packages", "ensurepip", "idlelib", "test", "turtledemo")
for name in ["DLLs","Lib","tcl"]:
    if (src/name).exists():
        shutil.copytree(src/name,rt/name,ignore=ignore)
import yt_dlp
site = Path(yt_dlp.__file__).parent.parent
for pkg in [site/"yt_dlp", next(site.glob("yt_dlp-*.dist-info"))]:
    shutil.copytree(pkg,rt/"Lib/site-packages"/pkg.name,ignore=ignore)
(rt/"python314._pth").write_text(".\nLib\nDLLs\nLib/site-packages\n..\n")
for name in ["interfaz.py","respaldo.py","LEEME.txt"]:
    shutil.copy(name,out)
(out/"lista.txt").touch()
rust = Path("target/release/reels-rust.exe")
if rust.exists():
    shutil.copy(rust,out/"DescargarReel.exe")
csc = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
subprocess.run([csc,"/nologo","/target:winexe","/out:"+str(out/"Descargar Reels.exe"),"Inicio.cs"],check=True)
py = (rt/"python.exe").resolve()
subprocess.run([py,"-m","yt_dlp","--version"],cwd=out,check=True)
subprocess.run([py,"-c","import interfaz as i; i.root.update(); i.root.destroy()"],cwd=out,check=True)
zip_path = Path("dist/Reels-Windows-x64.zip")
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
    for f in out.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts:
            z.write(f, f.relative_to(out.parent))
zip_path.with_suffix(".sha256").write_text(hashlib.sha256(zip_path.read_bytes()).hexdigest()+"  "+zip_path.name+"\n")
