# Startet eine Spiel-exe im Vollbild bis ins Menue (ohne 3D-Kulisse), fotografiert den
# Bildschirmbereich des Spiels (links oben, Breite x Hoehe) und beendet das Spiel.
# Aufruf: & vollbild-foto.ps1 <exe> <bild.png> [<protokoll>] [<sekunden>]
param([string]$Exe, [string]$Bild, [string]$Protokoll = '', [int]$Sekunden = 40, [int]$Breite = 1280, [int]$Hoehe = 720)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Voll {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}
'@
$ordner = Split-Path $Exe
if ($Protokoll) { Remove-Item $Protokoll -ErrorAction SilentlyContinue; $env:ZH_D3D11_LOG = $Protokoll }
$p = Start-Process $Exe -ArgumentList "-xres $Breite -yres $Hoehe -nologo -noShellMap" -WorkingDirectory $ordner -PassThru
Start-Sleep $Sekunden
$p.Refresh()
if ($p.HasExited) { "beendet vorzeitig, Exit $($p.ExitCode)"; exit 1 }
[Voll]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
# Maus in die leere Ecke unten links (Menue-Knoepfe leuchten unter der Maus)
[Voll]::SetCursorPos(5, $Hoehe - 5) | Out-Null
Start-Sleep 3
$bmp = New-Object System.Drawing.Bitmap $Breite, $Hoehe
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
$bmp.Save($Bild, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"Bild: $Bild"
$null = $p.CloseMainWindow()
if (-not $p.WaitForExit(15000)) { Stop-Process -Id $p.Id -Force }
