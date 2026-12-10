# Alle Funktionen x86 (Spielmodus) und x64 nacheinander, je Funktion beide gleichzeitig.
cd D:\ZH-Messung\werkzeuge\krt-studie
New-Item -ItemType Directory -Force alle | Out-Null
foreach ($f in 'sin','cos','tan','acos','asin','atan','exp','log','atan2','pow') {
  $t = Get-Date
  $a = Start-Process .\alle-x86.exe -ArgumentList "alle\$f-x86.bin",$f,'spiel' -PassThru -NoNewWindow
  $b = Start-Process .\alle-x64.exe -ArgumentList "alle\$f-x64.bin",$f -PassThru -NoNewWindow
  $a,$b | Wait-Process
  "$f fertig in $([int]((Get-Date)-$t).TotalSeconds) s"
}
