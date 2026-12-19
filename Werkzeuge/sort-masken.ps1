# TEST: welche Teil-Verteilung im Sortier-Pool aendert das Bild? Maske 1 Tiefen, 2 Sortieren, 4 Kopieren.
foreach ($m in 7,3) {
  $env:ZH_SORTMASK = "$m"
  & 'D:\ZH-Messung\werkzeuge\gpu-bildpaar.ps1' -Alt generalszh-staub1.exe -Neu generalszh-sort-maske.exe -OutDir "D:\ZH-Messung\sort-maske-$m" -Mod D:\ZH-Messung\release-ae9416446 -Runs 'grafik-test-claudi=25200'
}
Remove-Item Env:ZH_SORTMASK
