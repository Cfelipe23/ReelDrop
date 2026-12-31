using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
class Inicio {
    [STAThread]
    static void Main() {
        string dir = AppDomain.CurrentDomain.BaseDirectory;
        try {
            var start = new ProcessStartInfo(Path.Combine(dir, @"runtime\pythonw.exe"), "-B interfaz.py");
            start.WorkingDirectory = dir;
            start.UseShellExecute = false;
            using (var app = Process.Start(start)) {
                app.WaitForExit();
                if (app.ExitCode == 0) return;
            }
        } catch (Exception e) {
            MessageBox.Show(e.Message);
        }
        MessageBox.Show("Extrae todo el ZIP en una carpeta con permisos de escritura.", "Descargar Reels");
    }
}
