from pathlib import Path
import os, hashlib, subprocess, tempfile, zipfile

dist = Path("dist").resolve()
exe = dist/"ReelDrop.exe"
compiler = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
with tempfile.TemporaryDirectory() as tmp:
    payload = Path(tmp)/"app.zip"
    with zipfile.ZipFile(dist/"Reels-Windows-x64.zip") as src, zipfile.ZipFile(payload,"w",zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            if name in ("Reels/Descargar Reels.exe","Reels/LEEME.txt"):
                continue
            if name in ("Reels/interfaz.py","Reels/respaldo.py"):
                dst.write(Path(name).name,name)
            else:
                dst.writestr(name,src.read(name))
    build_id = hashlib.sha256(payload.read_bytes()).hexdigest()[:16]
    launcher = Path(tmp)/"ReelDrop.cs"
    launcher.write_text(Path("ReelDrop.cs").read_text().replace("BUILD_ID",build_id))
    subprocess.run([compiler,"/nologo","/target:winexe","/platform:x64","/out:"+str(exe),
        "/r:System.IO.Compression.dll","/r:System.IO.Compression.FileSystem.dll",
        "/resource:"+str(payload)+",payload",launcher],check=True)
    subprocess.run([exe,"--self-test"],env=dict(os.environ,LOCALAPPDATA=tmp),check=True,timeout=120)
exe.with_suffix(".sha256").write_text(hashlib.sha256(exe.read_bytes()).hexdigest()+"  ReelDrop.exe\n")
