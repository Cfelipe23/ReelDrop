using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Diagnostics;
using System.Windows.Forms;

class ReelDrop {
    [STAThread]
    static int Main(string[] args) {
        bool test = args.Length == 1 && args[0] == "--self-test";
        try {
            var cache = Path.Combine(Environment.GetEnvironmentVariable("LOCALAPPDATA"), "ReelDrop", "app-BUILD_ID");
            var dir = Path.Combine(cache,"Reels");
            if (!Directory.Exists(dir)) {
                string staging = cache + "-" + Guid.NewGuid().ToString("N");
                Directory.CreateDirectory(staging);
                using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload"))
                using (var zip = new ZipArchive(stream, ZipArchiveMode.Read)) {
                    zip.ExtractToDirectory(staging);
                }
                try { Directory.Move(staging,cache); }
                catch (IOException) { if (!Directory.Exists(dir)) throw; }
            }
            string data = test ? cache : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "ReelDrop");
            Directory.CreateDirectory(data);
            using (File.Open(Path.Combine(data,"lista.txt"),FileMode.OpenOrCreate, FileAccess.Read,FileShare.ReadWrite)) {}
            var start = new ProcessStartInfo(Path.Combine(dir,@"runtime\pythonw.exe"),
                test ? "-B -c \"import interfaz as i,yt_dlp; i.root.deiconify(); i.root.update(); i.root.destroy()\"" : "-B interfaz.py");
            start.WorkingDirectory = dir;
            start.UseShellExecute = false;
            start.EnvironmentVariables["REELDROP_DATA"] = data;
            using (var app = Process.Start(start)) {
                app.WaitForExit();
                if (app.ExitCode == 0) return 0;
                throw new Exception("No se pudo abrir ReelDrop.");
            }
        } catch(Exception ex) {
            if (!test) MessageBox.Show(ex.Message,"ReelDrop");
            return 1;
        }
    }
}
