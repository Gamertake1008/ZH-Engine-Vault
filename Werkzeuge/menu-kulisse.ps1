# Like Vault Werkzeuge/menu-foto.ps1, but takes the window content with PrintWindow
# (PW_RENDERFULLCONTENT), so windows in front of the game do not end up in the picture.
# Writes a 24-bit BMP for imagediff.   menu-kulisse.ps1 -Exe <exe> -Bild <x.bmp> [-Protokoll <log>] [-Sekunden 60] [-Danach 10] [-Extra '']
# Aufgabe 21: Mit Kulisse zeigt sich das Hauptmenue erst nach einer Mausbewegung > 20 Pixel (MainMenu.cpp, MainMenuInput).
# Nach -Sekunden schickt das Skript dem Fenster zwei WM_MOUSEMOVE (100,100 und 400,400), wartet -Danach Sekunden und fotografiert.
param([string]$Exe, [string]$Bild, [string]$Protokoll = '', [int]$Sekunden = 60, [int]$Danach = 10, [string]$Extra = '')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class ZhPw {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
}
'@
$ordner = Split-Path $Exe
if ($Protokoll) { Remove-Item $Protokoll -ErrorAction SilentlyContinue; $env:ZH_D3D11_LOG = $Protokoll }
$p = Start-Process $Exe -ArgumentList "-win -xres 1280 -yres 720 -nologo -mute $Extra" -WorkingDirectory $ordner -PassThru
Remove-Item Env:\ZH_D3D11_LOG -ErrorAction SilentlyContinue
Start-Sleep $Sekunden
$p.Refresh(); if ($p.HasExited) { "beendet vorzeitig, Exit $($p.ExitCode)"; exit 1 }
$h = $p.MainWindowHandle
foreach ($xy in @(@(100,100), @(400,400), @(420,420))) { [ZhPw]::PostMessage($h, 0x0200, [IntPtr]::Zero, [IntPtr](($xy[1] -shl 16) -bor $xy[0])) | Out-Null; Start-Sleep -Milliseconds 300 }
Start-Sleep $Danach
$w = New-Object ZhPw+RECT; [ZhPw]::GetWindowRect($h, [ref]$w) | Out-Null
$c = New-Object ZhPw+RECT; [ZhPw]::GetClientRect($h, [ref]$c) | Out-Null
$o = New-Object ZhPw+POINT; [ZhPw]::ClientToScreen($h, [ref]$o) | Out-Null
$full = New-Object Drawing.Bitmap ($w.R - $w.L), ($w.B - $w.T)
$g = [Drawing.Graphics]::FromImage($full); $dc = $g.GetHdc(); [ZhPw]::PrintWindow($h, $dc, 2) | Out-Null; $g.ReleaseHdc($dc); $g.Dispose()
$rect = New-Object Drawing.Rectangle ($o.X - $w.L), ($o.Y - $w.T), ($c.R - $c.L), ($c.B - $c.T)
$cl = $full.Clone($rect, [Drawing.Imaging.PixelFormat]::Format24bppRgb)
$cl.Save($Bild, [Drawing.Imaging.ImageFormat]::Bmp); "Bild: $Bild ($($cl.Width) x $($cl.Height))"
$null = $p.CloseMainWindow(); if (-not $p.WaitForExit(15000)) { Stop-Process -Id $p.Id -Force }
