# GameMath: alle Funktionen x86 (setFPMode) und x64, je Lauf beide gleichzeitig; danach Vergleich.
cd D:\ZH-Messung\werkzeuge\krt-studie
New-Item -ItemType Directory -Force gm | Out-Null
$f = 'sinf','cosf','tanf','asinf','acosf','atanf','expf','logf','log10f','sqrtf','sinhf','coshf','tanhf','ceilf','floorf','fabsf','lrintf'
$d = 'sin','cos','tan','asin','acos','atan','exp','log','log10','sqrt','sinh','cosh','tanh','ceil','floor','fabs','lrint'
$specs = @($f | ForEach-Object { "f1:$_" }) + @($d | ForEach-Object { "d1:$_" }) + @($d | ForEach-Object { "d1r:$_" }) + 'f2:atan2f','f2:powf','d2:atan2','d2:pow'
foreach ($s in $specs) {
  $n = $s -replace ':','-'
  if ((Test-Path "gm\$n-x86.bin") -and (Test-Path "gm\$n-x64.bin")) { continue }
  $a = Start-Process .\gm-x86.exe -ArgumentList "gm\$n-x86.bin",$s,'spiel' -PassThru -NoNewWindow
  $b = Start-Process .\gm-x64.exe -ArgumentList "gm\$n-x64.bin",$s,'-' -PassThru -NoNewWindow
  $a,$b | Wait-Process
  $r = python alle-vergleich.py "gm\$n-x86.bin" "gm\$n-x64.bin" 2
  "$s : $r"
}
