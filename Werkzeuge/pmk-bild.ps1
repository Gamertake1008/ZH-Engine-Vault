# Partikel-Mehrkern: gleiche exe mit -particleThreads 0 (alt) gegen Standard (neu), streng pixelgleich.
param([string] $Exe = 'generalszh-pmk1.exe', [string] $OutDir = 'D:\ZH-Messung\pmk-bild')
& D:\ZH-Messung\werkzeuge\gpu-bildpaar.ps1 -Alt $Exe -Neu $Exe -AltExtra '-particleThreads','0' -OutDir $OutDir -Mod D:\ZH-Messung\release-ae9416446 `
    -Runs 'grafik-test-claudi=12600,21000,24000,25200,25800,26400,27000,29000', 'messung1=900,1800,3600', 'emp-patriot=3600,5850,7050', 'tournament-city=5100,9900,12600'
