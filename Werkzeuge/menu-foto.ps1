# Startet eine Spiel-exe im Fenster bis ins Menue (ohne 3D-Kulisse), fotografiert den
# Fensterinhalt und beendet das Spiel. Aufruf: & menu-foto.ps1 <exe> <bild.png> [<protokoll>] [<sekunden>]
param([string]$Exe, [string]$Bild, [string]$Protokoll = '', [int]$Sekunden = 40, [string]$Extra = '')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Fenster {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
}
'@
$ordner = Split-Path $Exe
if ($Protokoll) { Remove-Item $Protokoll -ErrorAction SilentlyContinue; $env:ZH_D3D11_LOG = $Protokoll }
$p = Start-Process $Exe -ArgumentList "-win -xres 1280 -yres 720 -nologo -noShellMap $Extra" -WorkingDirectory $ordner -PassThru
Start-Sleep $Sekunden
$p.Refresh()
if ($p.HasExited) { "beendet vorzeitig, Exit $($p.ExitCode)"; exit 1 }
$h = $p.MainWindowHandle
[Fenster]::SetWindowPos($h, [IntPtr]::Zero, 40, 40, 0, 0, 0x0001 -bor 0x0004) | Out-Null  # NOSIZE | NOZORDER
[Fenster]::SetForegroundWindow($h) | Out-Null
Start-Sleep 2
$r = New-Object Fenster+RECT; [Fenster]::GetClientRect($h, [ref]$r) | Out-Null
$o = New-Object Fenster+POINT; [Fenster]::ClientToScreen($h, [ref]$o) | Out-Null
# Maus weg vom Bild (Menue-Knoepfe leuchten unter der Maus)
[Fenster]::SetCursorPos($o.X + $r.R + 200, $o.Y + $r.B + 100) | Out-Null
Start-Sleep 3
$bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($o.X, $o.Y, 0, 0, $bmp.Size)
$bmp.Save($Bild, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"Bild: $Bild ($($r.R - $r.L) x $($r.B - $r.T))"
$null = $p.CloseMainWindow()
if (-not $p.WaitForExit(15000)) { Stop-Process -Id $p.Id -Force }
