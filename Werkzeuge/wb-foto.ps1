# Aufgabe 42 (Kollege): WorldBuilder mit Karte starten, nach -Sekunden das ganze Hauptfenster per PrintWindow
# (PW_RENDERFULLCONTENT) als 24-Bit-BMP speichern, danach den Prozess (nur diesen, per PID) beenden.
#   wb-foto.ps1 -Exe WorldBuilderZH-k-dx11.exe -Karte D:\ZH-Messung\a42\karte.map -Bild D:\x.bmp [-Sekunden 40] [-Offen]
param([string]$Exe, [string]$Karte, [string]$Bild, [int]$Sekunden = 40, [switch]$Offen, [switch]$Bildschirm, [int]$Befehl = 0, [int]$Befehl2 = 0, [int]$Danach = 0)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class ZhWb {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
}
'@
$p = Start-Process -FilePath (Join-Path 'D:\ZH-Engine-Test' $Exe) -ArgumentList ('"' + $Karte + '"') -WorkingDirectory 'D:\ZH-Engine-Test' -PassThru
Start-Sleep -Seconds $Sekunden
$p.Refresh()
if ($p.HasExited) { "beendet, Exit $($p.ExitCode)"; exit 1 }
$h = $p.MainWindowHandle
# -Befehl <id>: WM_COMMAND an das Hauptfenster (z. B. 32918 = ID_PLACE_OBJECT_TOOL), danach 10 s warten
if ($Befehl -ne 0) { [ZhWb]::PostMessage($h, 0x111, [IntPtr]$Befehl, [IntPtr]::Zero) | Out-Null; Start-Sleep -Seconds 10 }
# -Befehl2 <id>: zweiter Befehl 10 s spaeter; -Danach <s>: dann noch so lange warten (Bild per ZH_TEST_WBSHOT)
if ($Befehl2 -ne 0) { [ZhWb]::PostMessage($h, 0x111, [IntPtr]$Befehl2, [IntPtr]::Zero) | Out-Null; Start-Sleep -Seconds 10 }
if ($Danach -gt 0) { Start-Sleep -Seconds $Danach }
$r = New-Object ZhWb+RECT; [ZhWb]::GetWindowRect($h, [ref]$r) | Out-Null
$bmp = New-Object Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T), ([Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [Drawing.Graphics]::FromImage($bmp)
if ($Bildschirm) {
  # -Bildschirm: Fenster ganz nach oben (TOPMOST), dann vom Bildschirm kopieren (PrintWindow sieht D3D8 auf NVIDIA nicht)
  [ZhWb]::SetWindowPos($h, [IntPtr](-1), 0, 0, 0, 0, 3) | Out-Null; [ZhWb]::SetForegroundWindow($h) | Out-Null
  Start-Sleep -Milliseconds 1500
  [ZhWb]::GetWindowRect($h, [ref]$r) | Out-Null
  $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
  [ZhWb]::SetWindowPos($h, [IntPtr](-2), 0, 0, 0, 0, 3) | Out-Null
} else { $dc = $g.GetHdc(); [ZhWb]::PrintWindow($h, $dc, 2) | Out-Null; $g.ReleaseHdc($dc) }
$g.Dispose()
$bmp.Save($Bild, [Drawing.Imaging.ImageFormat]::Bmp); $bmp.Dispose()
"PID $($p.Id) Fenster $($r.R - $r.L)x$($r.B - $r.T) Titel '$($p.MainWindowTitle)'"
if (-not $Offen) { Stop-Process -Id $p.Id -Force }
