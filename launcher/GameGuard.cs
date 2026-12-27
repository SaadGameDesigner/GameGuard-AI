// This small Windows launcher runs the same startup file as a double-click.
using System;
using System.Diagnostics;
using System.IO;

class GameGuard
{
    static int Main()
    {
        string folder = AppDomain.CurrentDomain.BaseDirectory;
        string script = "Start GameGuard AI.bat";
        if (!File.Exists(Path.Combine(folder, script)))
        {
            Console.WriteLine("Keep GameGuard.exe inside the extracted project folder.");
            Console.ReadLine();
            return 1;
        }

        // Use the project as the working directory even when opened via a shortcut.
        var command = new ProcessStartInfo(
            Path.Combine(Environment.SystemDirectory, "cmd.exe"),
            "/d /c call \"" + script + "\"");
        command.WorkingDirectory = folder;
        command.UseShellExecute = false;
        using (var app = Process.Start(command))
        {
            app.WaitForExit();
            return app.ExitCode;
        }
    }
}
