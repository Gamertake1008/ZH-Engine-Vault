# Startet eine Spiel-exe im Fenster bis ins Menue, stellt die Maus in eine leere Ecke des
# Fensters und speichert den Mauszeiger, den Windows dort zeigt (GetCursorInfo + DrawIconEx,
# auf Schwarz und auf Weiss, 64x64). Aufruf: & cursor-foto.ps1 <exe> <bild-ohne-endung> [<protokoll>] [<sekunden>]
param([string]$Exe, [string]$Bild, [string]$Protokoll = '', [int]$Sekunden = 40)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Zeiger {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
    [StructLayout(LayoutKind.Sequential)] public struct CURSORINFO { public int cbSize; public int flags; public IntPtr hCursor; public POINT pt; }
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll")] public static extern bool GetCursorInfo(ref CURSORINFO ci);
    [DllImport("user32.dll")] public static extern bool DrawIconEx(IntPtr dc, int x, int y, IntPtr icon, int cx, int cy, int step, IntPtr brush, int flags);
}
'@
$ordner = Split-Path $Exe
if ($Protokoll) { Remove-Item $Protokoll -ErrorAction SilentlyContinue; $env:ZH_D3D11_LOG = $Protokoll }
$p = Start-Process $Exe -ArgumentList "-win -xres 1280 -yres 720 -nologo -noShellMap" -WorkingDirectory $ordner -PassThru
Start-Sleep $Sekunden
$p.Refresh()
if ($p.HasExited) { "beendet vorzeitig, Exit $($p.ExitCode)"; exit 1 }
$h = $p.MainWindowHandle
[Zeiger]::SetWindowPos($h, [IntPtr]::Zero, 40, 40, 0, 0, 0x0001 -bor 0x0004) | Out-Null
[Zeiger]::SetForegroundWindow($h) | Out-Null
Start-Sleep 2
$o = New-Object Zeiger+POINT; [Zeiger]::ClientToScreen($h, [ref]$o) | Out-Null
[Zeiger]::SetCursorPos($o.X + 100, $o.Y + 600) | Out-Null
Start-Sleep 1
[Zeiger]::SetCursorPos($o.X + 101, $o.Y + 601) | Out-Null
Start-Sleep 2
$ci = New-Object Zeiger+CURSORINFO; $ci.cbSize = [Runtime.InteropServices.Marshal]::SizeOf($ci)
[Zeiger]::GetCursorInfo([ref]$ci) | Out-Null
"Zeiger: flags=$($ci.flags) handle=$($ci.hCursor)"
foreach ($grund in @('schwarz', 'weiss')) {
    $bmp = New-Object System.Drawing.Bitmap 64, 64
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear($(if ($grund -eq 'schwarz') { [System.Drawing.Color]::Black } else { [System.Drawing.Color]::White }))
    $dc = $g.GetHdc()
    if ($ci.hCursor -ne [IntPtr]::Zero) { [Zeiger]::DrawIconEx($dc, 0, 0, $ci.hCursor, 0, 0, 0, [IntPtr]::Zero, 3) | Out-Null }
    $g.ReleaseHdc($dc)
    $bmp.Save("$Bild-$grund.png", [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}
$null = $p.CloseMainWindow()
if (-not $p.WaitForExit(15000)) { Stop-Process -Id $p.Id -Force }
