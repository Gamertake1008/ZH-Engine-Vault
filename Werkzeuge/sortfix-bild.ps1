# Bildvergleich Sortier-Fix: normaler Weg (sortfix) gegen erzwungenen Stueckel-Weg (sortfix-zwang mit ZH_TEST_SORTPOOL=0).
$env:ZH_TEST_SORTPOOL = '0'
& D:\ZH-Messung\werkzeuge\gpu-bildpaar.ps1 -Alt generalszh-sortfix.exe -Neu generalszh-sortfix-zwang.exe -OutDir D:\ZH-Messung\sortfix-bild -Mod D:\ZH-Messung\release-81db7ee7e `
    -Runs 'messung1=300,900,1800,3600', 'emp-patriot=3600,5850,7050', 'textur-schatten=7100,8500'
