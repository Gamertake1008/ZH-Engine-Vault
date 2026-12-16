# Etappe 3b — Sichtbare Grafik-Verbesserungen

Teil von [[Plan/Roadmap]] (Etappe 3b). Nutzer 2026-12-15: „Grundlage, dann Glühen“, Schwerpunkt „geile Effekte“.
Zweig `kollege/grafik-3b` (von `dx11` `9768fd094`, `dx11` `8e1b2eb823` eingemischt), Worktree beim Kollegen `D:\ZH-Messung\wt-3b`, Bau `werkzeuge\build-3b-x64.cmd` (x64, Preset `win64`). Geprüft wird mit den Spieldaten des Judgement-Launchers (`-setCwd C:\Users\leonh\Desktop\game`, englisch, ohne Contra) gegen eine reine `dx11`-x64-exe.

## Regeln für jeden Schritt
- **Nur Darstellung.** Die Spiellogik wird nicht berührt; Prüf-Replays laufen ohne Mismatch ([[CLAUDE]]: Determinismus ist heilig).
- **Jeder Effekt einzeln abschaltbar** (`Options.ini` und Kommandozeile). **Alles aus = Bild des DX11-Stands, pixelgleich** (`imagediff --tolerance 0 --max-bad-percent 0` gegen die Basis-exe des Zweigs).
- **Messen:** Bildzeit vorher/nachher mit demselben Replay und denselben Bildern; Vorher-/Nachher-Bilder je Schritt.
- Selbst gebaut, von Contra nur inspiriert, nichts übernommen ([[Entscheidungen]]).

## Schritte
| # | Schritt | Stand |
|---|---|---|
| 1 | **Grundlage:** Nachbearbeitung des Weltbilds im DX11-Backend (nach der 3D-Welt, vor Oberfläche und Maus), Schalter, Prüfung „alles aus = heutiges Bild“ | fertig (`c5f20a8a8a`) |
| 2 | **Glühen (Bloom):** Explosionen, Mündungsfeuer, Laser, Partikelkanone strahlen | erste Fassung (`5e73b39f8a`), Feinschliff offen |
| 3 | Weiche Partikel (kein harter Schnitt in Boden/Gebäude), Hitzeflimmern, Druckwellen | weiche Partikel fertig (`a5ada09d5f`), Druckwellen fertig (`8a7fc858bd`), Hitzeflimmern fertig (Schritt 7) |
| 4 | Dynamisches Licht pro Pixel (Explosionen und Feuer beleuchten Boden und Einheiten) | geplant |
| 5 | Schattenkarten (weiche Schatten für Einheiten, Gebäude, Bäume) | geplant |
| 6 | Umgebungsverdeckung (SSAO), Farbgebung, Schärfe | geplant |
| 7 | Wasser: Spiegelung, Brechung, Schaum | geplant |
| 8 | Grafikmenü wie in AAA-Spielen (alle Schalter dieser Etappe, Glättung, Aniso, VSync, Bildrate) | geplant |

Weitere Wünsche aus der Roadmap: Kantenglättung und anisotrope Filterung als Standard, **Schuss-Rauch** (Nutzer 2026-12-15).

## Schritt 1 — Grundlage
- Ort im Bild: `W3DDisplay::draw` nach `drawViews()` (die 3D-Welt mit Bildschirmfiltern ist fertig), vor `TheInGameUI`, Maus, Videos, Letterbox. Damit trifft die Nachbearbeitung nie die Oberfläche.
- Das Backend setzt bei jedem Zeichenaufruf Pipeline, Texturen, Sampler, Konstanten und Viewport neu (`D3D11Backend.cpp`, `Set_Stage_Texture`, `Set_Draw_Viewport`); ein eigener Durchgang mitten im Bild muss danach nur die Render-Ziele wieder binden (so auch `Copy_Back_Buffer_Scaled`).

## Schritt 2 — Glühen (Stand 2026-12-16, Kollege)
**Ablauf:** Während die Welt gezeichnet wird, schreiben die Material-Zeichenaufrufe zusätzlich in ein zweites Ziel `GlowSource` (RGBA16F, `setRenderTargets2`). Danach: Vorfilter (13 Abgriffe, Karis), bis 7 halbe Stufen, Zelt-Hochrechnen, Zusammensetzen im linearen Licht. Nur Darstellung, die Logik sieht nichts davon.

**Was glüht (Regel im Backend, `Glow_Pixel_Shader`):**
| Zeichenaufruf | Glühen |
|---|---|
| additiv, unbeleuchtet (Partikel, Laser, Streifen) | ganz |
| Atlas-Partikel ONE / INV_SRC_ALPHA (Feuer, Mündungsfeuer, Explosionen) | nur wo Alpha 0 ist (die additiven); Rauch deckt nur ab |
| additiv, beleuchtet (Nachtdurchgänge der Gebäude: `ntwalls*.tga`, `ntpwrplantslab.tga`, Lampen `pmredlight.tga`, `coplight4.tga` …) | nur helle Stellen (Lampen), nicht die Wände |
| additiv ohne Textur (Blitz über den Bildschirm, Wärmesicht) | nicht |
| Alpha-gemischt | deckt Glühen dahinter ab |

**Schalter:** `Options.ini` `Bloom` (yes/no), `BloomStrength` (0–300 %). Kommandozeile `-bloom`, `-noBloom`, `-bloomStrength <pct>`, `-bloomThreshold <pct>` (Standard 5), `-bloomDebug` (zeigt nur, was glüht).

**Befunde auf dem Weg:**
- Schwelle auf das ganze Bild (erste Fassung): Schnee und weiße Wände wurden milchig (lights-out 73 % der Pixel anders) → verworfen, jetzt nur was das Spiel als Licht zeichnet.
- Explosionen glühten erst nicht: der Partikel-Atlas zeichnet vormultipliziert (ONE / INV_SRC_ALPHA).
- Gebäude wurden ganz zum Leuchtkörper: der Nachtdurchgang (`meshmdlio.cpp` „emissive map effect“) liegt additiv über dem ganzen Modell. Ein Protokoll der glühenden Zeichenaufrufe (nur lokal) zeigte die Texturen. Farbigkeit als Maß taugt nicht (Nachtlicht färbt die Wände blau), Helligkeit ab 0,5 schon.
- Blitz in blitze.rep 583: ein untexturierter additiver Durchgang über den ganzen Bildschirm machte das Bild weiß → glüht nicht mehr.

**Prüfungen (x64, Launcher-Daten):**
- `-noBloom` gegen reines `dx11` `8e1b2eb823`: 19 Bilder aus 6 Prüf-Replays pixelgleich. lights-out 2400 flackert auch `dx11` gegen sich selbst (1 Pixel), bei Wiederholung gleich.
- Bildrate 1280×720, RTX 3060, je 2 Läufe an/aus: tournament-city ≈ 310 fps, emp-patriot ≈ 450 fps, Unterschied im Rauschen der Läufe.

**Offen:** Standardstärke und Schwelle festlegen, Nutzer-Urteil im Spiel; Modelle ändern ist erlaubt (Nutzer 2026-12-16), bisher war keines nötig.

**Veröffentlichung (2026-12-16):** Nutzer: „im Launcher als Update hinterlegen“. Paket `D:\ZH-Messung\3b\release-0.1.3` (exe mit Launcher-Sperre aus `5e73b39f8`, gebaut mit `werkzeuge\build-3b-release.cmd` in `build\win64-release`; DLLs aus Version 6, weil sie vom Haupt-PC sind und alle Tests mit ihnen liefen). Probelauf ok (wären Build 8 stable, Build 9 test). **Hochladen scheiterte:** Das Cloudflare-Token darf lesen, aber nicht schreiben (`assets-upload-session`: „No access“). Es fehlt das Recht Workers Scripts: Edit. Der Server ist unverändert (stable 6, test 7). Nutzer: „laden wir später hoch“. **Hochgeladen 2026-12-16 vom Haupt-PC (danach Schritte 3–6 als Build 10/11, `0.1.4-8a7fc858b`, noch ohne `TerrainHDZH.big`):** `5e73b39f8` dort nachgebaut (mit Sperre, DLLs wie Version 6), stable Build 8 / test Build 9, Version `0.1.3-5e73b39f8`.

## Schritt 3 — Weiche Partikel (Stand 2026-12-16, Kollege)
**Ablauf:** Billboard-Partikel (`PointGroupClass`, nicht die bodenparallelen) setzen `Renderer::Set_Soft_Particles`. Das Kennzeichen steht im `RenderStateStruct`, so behalten es auch die sortierten Partikel. Vor dem ersten solchen Zeichenaufruf im Bild kopiert das Backend den Tiefenpuffer (D24S8 typlos, auch mit MSAA). Der Shader (`applySoft` am Ende von `shade`, b3/t4/t5) blendet vor dem Hintergrund aus, über eine Strecke je nach Partikelgröße (siehe „Ausblend-Strecke“). Je nach Mischung: additiv → weniger Farbe, Alpha → weniger Deckung, vormultipliziert (Atlas) → beides.

**Schalter:** `Options.ini` `SoftParticles` (yes/no), `-softParticles`, `-noSoftParticles`, `-softParticleDistance <Einheiten>` (Höchstwert, Standard 8; 20 ist zu blass).

**Ausblend-Strecke je Partikelgröße (Haupt-PC, `dx11` `f6bd15e6f`):** Nutzer 2026-12-16: „die raketen haben keine explosion aufn boden oder am gebäude“. Ursache: eine Strecke von 8 für alle. Ein kleiner Einschlag an Wand oder Boden ist kaum breiter und lag ganz in der Ausblendzone. Jetzt gilt: ein Viertel der mittleren Partikelbreite der Gruppe (`PointGroupClass::Render`), gerundet auf 0,5 / 1 / 2 / 4 / 8, höchstens `-softParticleDistance`. Im `RenderStateStruct` steht die fertige Strecke (`float`, 0 = nicht weich), damit der Sortierer sie unverändert zurücksetzt und gleiche Strecken eine Zeichnung bleiben. Große Explosionen behalten 8.
- Gemessen mit `-captureFastForward`: aus (`-noSoftParticles`) alt = neu pixelgleich (emp-patriot 6700/6740/6780, lights-out 1200/2400, tournament-city 3000/6000); an: nur die Einschläge heller (emp-patriot 9–11 % der Pixel, höchstens 87 Stufen), Nacht unverändert. Replays 10/10. Nutzer im Spiel: „explosionen sehen gut aus auch die raketen treffe“.
- Falle beim Bauen: Wer den Wert über `Set_Soft_Particles` zurückgibt, darf ihn dort nicht noch einmal umrechnen (erste Fassung viertelte doppelt). Deshalb rechnet `Renderer::Soft_Particle_Distance` und `Set_Soft_Particles` nimmt nur die fertige Strecke.

**Ergebnis:** Das Leuchten einer Explosion endete vorher mit einer harten Kante im Boden (emp-patriot 6750), jetzt läuft es weich aus. Die Explosion bleibt hell.

**Prüfungen (x64, Launcher-Daten):**
- `-noBloom -noSoftParticles` gegen reines `dx11`: 19/19 Bilder pixelgleich.
- Mit 4× MSAA (Options.ini `AntiAliasing = 4`, danach zurück) wirkt es genauso.
- Bildrate je 2 Läufe an/aus (tournament-city ≈ 306–311, emp-patriot ≈ 444–454): im Rauschen.

## Schritt 4 — Bodentexturen, Weg 1 (Stand 2026-12-16, Kollege, `e535469101`)
**Nutzer:** „Texturen anpassen, damit Gras etc. ordentlicher aussieht“, Weg 1 (Code) zuerst, dann Weg 2 (Texturen hochskalieren). Danach: „lass die Texturveränderungen konstant an“. Beides ist also Standard, die Schalter sind nur für Prüfungen.

**Was es tut:**
- Der Texturfilter ist jetzt standardmäßig anisotrop 16×. Der alte Options.ini-Standard (Bilinear, 2×) zählt als „nicht gewählt“, außer `TextureFilterChosen = yes`. Der Boden (`Begin_Terrain`) folgt jetzt dem Filter.
- Bodenabwandlung (`Terrain.hlsl`): Die Helligkeit schwankt um bis zu 8 % über etwa 80 Welt-Einheiten (Rauschen in Weltkoordinaten). Das bricht die sich wiederholenden Kacheln auf.

**Schalter:** `-textureFilter <None|Point|Bilinear|Trilinear|Anisotropic>`, `-anisotropy <2..16>`, `Options.ini` `GroundDetail`, `-groundDetail`, `-noGroundDetail`.

**Befunde:**
- Anisotrop sieht man bei der steilen RTS-Kamera kaum (wenige Pixel mit Δ1).
- Feinkörnung unter einem Texel: Getestet mit Stärke 10 % und 16 %, nicht sichtbar, verworfen. Die Kacheln haben genug eigene Feinstruktur.
- Falle: `-textureFilter` in GlobalData wirkte nicht, weil `W3DDisplay` die Options.ini danach liest. Der Vorrang steht jetzt dort.

**Prüfung:** alles aus (`-noBloom -noSoftParticles -noGroundDetail -textureFilter Bilinear -anisotropy 2`) gegen reines `dx11`: 19/19 Bilder pixelgleich.

**Als Nächstes:** Weg 2, Texturen hochskalieren. Jeder Download braucht das OK des Nutzers.

## Schritt 5 — Bodentexturen, Weg 2: HD-Boden (Stand 2026-12-16, Kollege, `05544e3486`)
**Nutzer:** Real-ESRGAN laden (OK im Chat): `realesrgan-ncnn-vulkan-20220424-windows.zip`, Release v0.2.5.0, 45.474.481 Bytes, SHA256 `abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d`. Liegt in `D:\ZH-Messung\download\`. Danach: „Umbau angehen“.

**Warum ein Umbau:** Die Engine rechnet die Kachelgröße aus den Pixeln (`imageWidth/64`). Größere Texturen allein machen den Boden größer statt schärfer und bringen die Kachelnummern der Karten durcheinander.

**Was es tut:** Mit `HdTerrain` (Standard an; `-hdTerrain`, `-noHdTerrain`) bekommt jede Kachel eine Kopie mit 128 Texeln pro Feld:
- aus `Art/TerrainHD/<Textur>`, wenn es die Datei in doppelter Größe gibt;
- sonst wird das Original mit verdoppelten Pixeln übernommen.

Der Atlas ist doppelt so groß und 32 Bit statt 16 Bit (A1R5G5B5), mit einer Mip-Stufe mehr. Positionen und UVs bleiben die des normalen Atlas. Die HD-Kopien werden nach dem Atlasbau freigegeben.

**Texturen:** `scripts/renderer/terrainhd` baut 382 Dateien (215 MB) aus `Terrain.big` des Grundspiels (233 Texturen) und `TerrainZH.big` (149). Terrain.ini nennt 291 Texturen, der Großteil kommt aus dem Grundspiel.

**Befunde:**
- Real-ESRGAN allein entrauscht Sand und Erde: Die Körnung geht verloren, der Boden wird flau. Gras wird dagegen schöner.
- Jetzige Fassung: das Original mit Catmull-Rom vergrößert, plus nur die Details von Real-ESRGAN oberhalb der Originalauflösung. Damit ist sie nie flauer als das Original.
- Bei der Standardkamera in 1080p hat ein Feld weniger Bildpixel als die 64 Texel des Originals. Deshalb ist in 1080p kaum etwas zu sehen. In 4K oder nah gezoomt sind Steinkanten und Spuren schärfer.

**Prüfungen:**
- Alles aus (plus `-noHdTerrain`) gegen `dx11`: 19/19 gleich. textur-schatten 7100 zeigte einmal 6 Pixel Δ1, bei 5 Wiederholungen gleich.
- Replay-Zeit unverändert (46 s).
- Speicher-Spitze etwa +210 MB.

**Offen:**
- Die HD-Texturen (215 MB) sind noch nicht im Launcher-Paket. Zum Testen liegen sie in `Desktop\game\Art\TerrainHD`, einem neuen Ordner (nur dort, nichts überschrieben). Möglich wäre eine eigene .big.
- Nutzer-Urteil in 4K steht noch aus.

**HD-Texturen als .big (2026-12-16):** Der Nutzer wollte eine eigene .big. Die Datei heißt `TerrainHDZH.big`, enthält 382 Dateien unter `Art\TerrainHD\` und ist 223.416.612 Bytes groß.
- SHA256 `5c635a244769ac29728b117a0f01f832a890f3ce3dd69c9b642aa051434d4f6e`.
- Gebaut mit `scripts/renderer/terrainhd/bigpack.py`. Das Original liegt in `D:\ZH-Messung\3b\TerrainHDZH.big`.
- Zum Testen liegt sie in `Desktop\game`. Den losen Ordner `Art\TerrainHD` habe ich wieder entfernt.
- Das Bild in 4K ist pixelgleich mit dem aus den losen Dateien.
- **Fürs Launcher-Paket:** `TerrainHDZH.big` neben die exe ins Spielverzeichnis legen. Fehlt sie, nimmt das Spiel automatisch die Originale.

## Schritt 6 — Druckwellen (Stand 2026-12-16, Kollege)
**Nutzer:** „Weiter an der Grafik“. Das ist der offene Punkt aus Schritt 3.

**Was es tut:**
- **Auslöser:** Explosionen, die die Kamera wackeln lassen (`ViewShakeFXNugget`), starten an ihrer Stelle eine Druckwelle (`View::addShockwave`; `W3DView` hält die letzten 16).
- **Größe und Stärke:** nach Wackelstärke, 30 bis 260 Welt-Einheiten und 7 bis 34 Pixel bei 1080 Zeilen.
- **Ablauf:** Die Welle wächst und verblasst über 20 Logik-Frames. Sie liest nur den Logik-Frame und ändert nichts an der Logik.
- **Zeichnen:** Im Glow-Composite wird das Bild durch jeden Ring (höchstens 8) entlang des Radius verschoben, wie eine Linse. Ohne Welle liest der Composite das Bild wie bisher. Die Welle wirkt nur bei eingeschaltetem Bloom.

**Schalter:** `Options.ini` `Shockwaves`, `-shockwaves`, `-noShockwaves` (Standard an).

**Befunde:**
- Die erste Stärke (3 bis 16 px) war kaum zu sehen und ist jetzt etwa 2,5-mal so stark.
- Unten verdeckt die Steuerleiste den Ring, weil die Oberfläche nach den Effekten gezeichnet wird.
- Zu sehen in emp-patriot 6740–6752.

**Prüfungen:**
- Alles aus (plus `-noShockwaves`) gegen `dx11`: 19/19 gleich.
- Replay-Zeit unverändert (emp-patriot 21,5 s).

**Offen:** Das Urteil des Nutzers im Spiel steht noch aus.

## Schritt 7 — Hitzeflimmern (Stand 2026-12-16, Haupt-PC, `dx11` `c24ecd5db`)
**Nutzer:** „weiter mit grafik“ (automatisch weiter, war weg).

**Was es tut:**
- **Wo:** über allem, was glüht (Feuer, Explosionen, Abgasflammen, Laser). Die Maske ist das Glühen selbst (halbe Größe, nach dem Hochrechnen), etwas **unterhalb** des Pixels abgegriffen (1,0 % und 2,8 % der Bildhöhe), weil heiße Luft steigt. Keine Auslöser-Liste, die Logik sieht nichts davon.
- **Schwelle:** `smoothstep(0.03, 0.2, Glühen)`. Ohne Schwelle (erste Fassung, Verstärkung ×6) bewegte der weite Lichthof 16–32 % des Bildes um 1–3 Stufen; mit Schwelle 2–9 % im vollen Gefecht, 0 % bei Nacht mit Lampen (lights-out) und in ruhigen Szenen.
- **Wie:** zwei Lagen Wert-Rauschen (11 und 5 Pixel bei 1080 Zeilen), steigen mit der Zeit nach oben; Stärke 2,5 Pixel bei 1080 Zeilen. Zeit = aufsummierte Bildzeit des Taktgebers (`TheFramePacer->getUpdateTime()`, alle 10 min umgebrochen), nie der Logik-Frame. **Nicht die Wanduhr:** mit `timeGetTime` (erste Fassung bis `c24ecd5db`) waren zwei Aufnahmen derselben exe dort ungleich, wo etwas glüht (emp-patriot 6700: 6 %), behoben in `6619a1c35`; danach 28/28 Bilder zweier Läufe gleich. Im Composite zusammen mit den Druckwellen-Verschiebungen.
- Nur bei eingeschaltetem Glühen.

**Schalter:** `Options.ini` `HeatShimmer` (yes/no), `-heatShimmer`, `-noHeatShimmer` (Standard an).

**Prüfungen (Haupt-PC, AMD, 1280×720, ohne `-mod`):**
- `-noHeatShimmer` gegen `0b49159b7`: 7/7 Bilder pixelgleich (emp-patriot 6740/6750/6760, lights-out 1200/2400, tournament-city 3000/6000).
- Mit Flimmern: emp-patriot 6750 Feuerbälle mit welligem Rand, Soldat daneben verzerrt, Rauchfahnen gekräuselt.
- Prüf-Replays 10/10.
- Bildrate (AMD RX 9060 XT, 1280×720, `-fps 999`, emp-patriot, gleiche Szene): aus 930–947, an 954 — im Rauschen. Die Wandzeit einer Aufnahme taugt nicht als Maß (läuft in Spielgeschwindigkeit, beide 227,9 s).
- Hilfsmittel ohne Pillow/numpy: `Werkzeuge/bmpvergleich.py`, `Werkzeuge/bmp-staerke.py` (Anteil je Abweichungsstufe).

## Aufgabe 44 — HD-Effekttexturen (Stand 2026-12-16, Kollege, Zweig `kollege/effekte-hd` `cba4c922ce`, WIP)
**Weg:** `Art/EffectsHD/<name>.dds` ersetzt die Partikeltextur gleichen Namens (`W3DFileSystem::Set_Name`, Schalter `HdEffects`, `-hdEffects`, `-noHdEffects`, Standard an). Die Datei enthält oben **eine neue Stufe in doppelter Auflösung** und darunter **alle Stufen des Originals Byte für Byte**, im Format des Originals (DXT bleibt DXT). Werkzeuge `scripts/renderer/effecthd`: `effecthd.py` (DXT lesen, Detailübertragung wie beim Boden, Alpha getrennt, Schwarz bleibt schwarz) und `bcenc.py` (eigener kleiner BC1/BC3-Kodierer nur für die oberste Stufe; Originale neu kodiert 49–62 dB, kein Download nötig).
**Befunde:**
- Zuerst als 32-Bit-TGA versucht: Schon das *unveränderte* Original als TGA machte den Hof additiver Blitze (`EXLnzFlar2/3`, `EXexplo03`) dunkler, das Glühen kleiner (emp-patriot 6746: 17 % der Pixel anders). Ursache: Bei TGA rechnet die Engine die kleineren Mip-Stufen selbst, die DDS bringt eigene mit (und der DDS-Lader verwirft die zwei kleinsten). Deshalb DDS mit den Original-Stufen.
- Partikel-Atlas (`textureatlas.cpp`, 4 Seiten 2048², 5 Mip-Stufen, A8R8G8B8) nimmt 512er an; die kleinste Atlas-Stufe ist dann 32 statt 16 px (nicht angefasst, Partikel-Zeichnen gehört dem Haupt-PC).
- **Sichtbarer Gewinn klein:** emp-patriot mit den 12 häufigsten Texturen: 1080p höchstens 9 Helligkeitsstufen anders, 4K höchstens 17; Ausschnitte praktisch gleich. Effekte sind auf dem Bildschirm meist kleiner als die Original-Textur (256 px). Texturvergleich: kleine, scharfe Texturen gewinnen (Erdbrocken 64 px, Linsenstrahlen), weiche Explosionen und Rauch kaum.
- `-noHdEffects` = pixelgleich mit „ohne Archiv“. 12 Texturen = 1,4 MB.
**Offen:** restliche 69 Texturen, Prüfungen (alles aus gegen `dx11`, Replays 10/10, Bildrate), Entscheidung des Nutzers, ob es sich lohnt.
