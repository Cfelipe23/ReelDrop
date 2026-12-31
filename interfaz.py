import os
import re
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

app = Path(__file__).resolve().parent
base = Path(os.getenv("REELDROP_DATA", app))
root = tk.Tk()
root.withdraw()
root.title("ReelDrop")
root.configure(bg="white", padx=26, pady=20)
root.minsize(650, 550)
ink, muted, blue = "#162338", "#465972", "#244AC3"
root.option_add("*Font", "{Segoe UI} 11")
root.option_add("*Background", "white")
root.option_add("*Foreground", ink)
busy = stopping = False


def button(parent, title, action, primary=False):
    b = tk.Button(parent, text=title, command=action, relief="flat", bd=0,
                  padx=15, pady=9, cursor="hand2", font=("Segoe UI", 11, "bold"),
                  bg=blue if primary else "#EDF2FA", fg="white" if primary else blue,
                  activebackground="#DDE6FF", activeforeground=ink)
    b.pack(side="right" if primary else "left", padx=(0, 6))
    return b


def replace(text):
    box.delete("1.0", "end")
    box.insert("1.0", text)
    box.focus_set()
    status.config(text="Lista preparada. Pulsa Iniciar para continuar.")
    progress["value"] = 0
    report.set("")


def load(path=None):
    path = path or filedialog.askopenfilename(initialdir=base, filetypes=[("Texto", "*.txt")])
    if path:
        try:
            replace(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError) as error:
            messagebox.showerror("No se pudo leer el TXT", str(error))


def open_result(name):
    path = base / name
    try:
        if name == "Reels":
            path.mkdir(exist_ok=True)
        if path.exists():
            os.startfile(path)
        else:
            messagebox.showinfo("Publicaciones", "Todavía no hay posts registrados.")
    except OSError as error:
        messagebox.showerror("No se pudo abrir", str(error))


def extract(text):
    if "[" in text or "]" in text:
        return [s.strip() for s in re.findall(r"\[([^\[\]]+)\]", text) if s.strip()]
    return text.split()


def run_link(link):
    exe = app / "DescargarReel.exe"
    cmd = [str(exe)] if exe.exists() else [str(Path(sys.executable).with_name("python.exe")), str(app / "respaldo.py")]
    return subprocess.Popen(cmd + [link], cwd=base, creationflags=subprocess.CREATE_NO_WINDOW,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def start():
    global links, busy, stopping, index, child, failures
    links = extract(box.get("1.0", "end"))
    if not links:
        status.config(text="Pega un enlace o abre una lista con enlaces entre corchetes.")
        box.focus_set()
        return
    busy, stopping, index, child, failures = True, False, 0, None, []
    for item in controls:
        item.config(state="disabled")
    main.config(text="Detener", command=stop)
    progress.config(maximum=len(links), value=0)
    report.set("")
    tick()


def stop():
    global stopping
    stopping = True
    main.config(state="disabled")
    status.config(text="Se detendrá al terminar el enlace actual.")


def tick():
    global busy, child, index
    if child is not None:
        if child.poll() is None:
            root.after(150, tick)
            return
        if child.returncode:
            failures.append(links[index])
        child = None
        index += 1
        progress["value"] = index
    if stopping or index == len(links):
        busy = False
        for item in controls:
            item.config(state="normal")
        main.config(text="Iniciar", command=start, state="normal")
        title = "Detenido" if index < len(links) else "Finalizado"
        status.config(text=f"{title}   ·   {index} de {len(links)} procesados   ·   Errores: {len(failures)}")
        if failures:
            report.set("Revisa los enlaces fallidos en Ver errores.")
            errors.pack(side="left")
        return
    link = links[index]
    status.config(text=f"Procesando {index+1} de {len(links)}   ·   Errores: {len(failures)}")
    if link.startswith("https://") and len(link) < 8192:
        try:
            child = run_link(link)
        except OSError:
            child = None
    if child is None:
        failures.append(link)
        index += 1
        progress["value"] = index
    root.after(30, tick)


def show_errors():
    win = tk.Toplevel(root)
    win.title("Enlaces fallidos")
    field = tk.Text(win, width=64, height=12, wrap="word", padx=12, pady=12)
    field.pack(fill="both", expand=True)
    field.insert("1.0", "\n".join(failures))
    field.config(state="disabled")


tk.Label(root, text="Descargar Reels", font=("Segoe UI", 22, "bold")).pack(anchor="w")
tk.Label(root, text="Los videos se guardan en Reels y los enlaces de publicaciones en posts.txt.",
         fg=muted).pack(anchor="w", pady=(2, 18))
bar = tk.Frame(root)
bar.pack(fill="x")
controls = [button(bar, "Abrir TXT…", load), button(bar, "Usar lista.txt", lambda: load(base / "lista.txt")),
            button(bar, "Limpiar", lambda: replace(""))]
tk.Label(root, text="Pega un enlace o una lista como [enlace 1], [enlace 2]", fg=muted).pack(anchor="w", pady=(16,6))
area = tk.Frame(root)
area.pack(fill="both", expand=True)
scroll = ttk.Scrollbar(area)
scroll.pack(side="right", fill="y")
box = tk.Text(area, height=7, width=74, wrap="word", padx=12, pady=10, undo=True,
              highlightthickness=1, highlightbackground="#AAB9CD", highlightcolor=blue,
              relief="flat", yscrollcommand=scroll.set, insertbackground=ink)
scroll.config(command=box.yview)
box.pack(fill="both", expand=True)
controls.append(box)
status = tk.Label(root, text="Esperando enlaces", font=("Segoe UI", 11, "bold"))
status.pack(anchor="w", pady=(15, 6))
progress = ttk.Progressbar(root)
progress.pack(fill="x")
report = tk.StringVar()
tk.Label(root, textvariable=report, fg="#A02E22").pack(anchor="w", pady=5)
footer = tk.Frame(root)
footer.pack(fill="x")
button(footer, "Abrir videos", lambda: open_result("Reels"))
button(footer, "Ver posts", lambda: open_result("posts.txt"))
errors = button(footer, "Ver errores", show_errors)
errors.pack_forget()
report.trace_add("write", lambda *_: errors.pack_forget())
main = button(footer, "Iniciar", start, True)
root.protocol("WM_DELETE_WINDOW", lambda: stop() if busy else root.destroy())
if __name__ == "__main__":
    root.deiconify()
    box.focus_set()
    root.mainloop()

