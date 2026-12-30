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
| 5 | Schattenkarten (weiche Schatten für Einheiten, Gebäude, Bäume) | Stufe 1 fertig (`haupt/schatten`), [[Plan/Schattenkarten]] |
| 6 | Umgebungsverdeckung (SSAO), Farbgebung, Schärfe | fertig (`haupt/grafik` `b74cba2fd`), nicht verteilt |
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

**Glühgrenze (`9cdfc74faf`, Kollege 2026-12-16, Nutzer „Passt so“):** Superwaffen und große Explosionen brannten zu einer weißen Scheibe aus (Replay des Nutzers `pruefluecken\superwaffen.rep`, Karte „Sandbox lite“, 6:59; Partikelkanone 7700–7900, ICBM 8640–8800, Scud-Sturm 9660–9900). Ursache: Die Glühstufen addieren sich, eine große helle Fläche glüht mit etwa dem Siebenfachen ihrer Helligkeit. Ohne Glühen wie das Original; HD-Effekte, scharfe und weiche Partikel spielen kaum mit. Jetzt flacht das zugefügte Glühen über der halben Grenze weich zur Grenze ab (Farbton bleibt), `-bloomLimit <pct>`, Standard 100, 0 = aus (über `g_waveInfo.w`, Konstanten-Aufbau unverändert).
- Weiß im Bild (Original / ohne Grenze / Grenze 100): Partikelkanone 7800 1 / 12 / 1 %, ICBM 8700 4 / 31 / 6 %. Grenze 0 pixelgleich mit vorher. Raketen glühen weiter, Lichthof etwas kleiner; Grenze 60 war dem Nutzer nicht nötig.

**Quellgrenze (`d5612abe58`, Nutzer: Stufe 200 „sieht am besten aus“):** Mit der Glühgrenze blieb über Superwaffen ein Schleier über dem ganzen Bild: Das Glühen zählte jedes übereinanderliegende additive Teilchen einzeln (25 Feuerbälle = 25 Lampen). Jetzt zählt ein Bildpunkt höchstens `-bloomSourceLimit <pct>` (Standard 200 = zwei weiße Teilchen, Farbton bleibt; im Prefilter, `g_glowInfo.x`, Konstanten 16 Byte größer). Gezeigt 100/150/200/300 an `superwaffen.rep` 7800/8700/8800/9700; 100 war dem Nutzer zu wenig. Standard ohne Schalter pixelgleich mit Stufe 200. Raketenschweife glühen etwas schwächer als in Build 24.
- Superwaffen-Texturen: `GameData/Judgement/ParticleSystem/Superwaffen.ini` (Atompilz, Scud, Einschlag Partikelkanone → `JGSWFire`/`JGSWFireS`/`JGSWCloud`/`JGSWSmoke`), Strahl `EXNoise02` (nur Orbitallaser) direkt in `Art/EffectsHD` mit `beam()`; HD-Vorstufe von `EXNoise02` mit `effecthd.py prep/finish` (war nicht unter den 74). Wirkung allein klein, der Schleier war das Hauptproblem. Test-.big `D:\ZH-Messung\3b\fx-mod-sw`.

**Superwaffen-Gebäude (`9ff9d89bcd`, Kollege 2026-12-16, Nutzer: „ganze Stufe schärfer“, „Kräftige Fassung“):** Nutzer-Replay `pruefluecken\superwaffen-nah.rep` (nah: Scud-Sturm 840–1020/2820–2940, Atomsilo 4500–4800, Partikelkanone 5160–5400).
- Weg 1, scharfe Modelle: Texturen undurchsichtiger Modelle (`DX8MeshRendererClass::Flush`, starr + Skins, ohne Decals und verzögerte Durchgänge) mit Mip-Verschiebung wie die scharfen Partikel (`RenderState.model_mesh`, `Renderer::Set_Model_Mesh`). `-modelMipBias <hundertstel>` (Standard -100), `-sharpModels`/`-noSharpModels`, Options.ini `SharpModels`. Schärfemaß Nahbilder +5…+8 %; Flimmern bei Kamerafahrt (Feindetail-Wechsel/Feindetail) 0,692 → 0,699; Bildrate gleich (11000 Bilder 25,0/24,8 s gegen 25,1/25,5 s). 10/10 Logik-Replays gleich. `-noSharpModels` gegen `generalszh-fx.exe` (`d5612abe58`) an 15 Bildern gleich bis auf das bekannte Δ1-Kippen, das die alte exe gegen sich selbst auch zeigt.
- Weg 2, Texturen: 227 Gebäudetexturen der drei Superwaffen als HD in `EffectsHDZH.big` (`Art/EffectsHD`, Liste `scripts/renderer/effecthd/gebaeude.txt`); 52 davon, die nur die Superwaffen-Gebäude nutzen, zusätzlich `building_strong()` (Feindetail, Metall-/Betonstruktur, Warnfarben gelb/rot/Rost kräftiger, Grau bleibt grau). Geteilte Mauern/Dächer nur HD. Paket `D:\ZH-Messung\3b\fx-mod-geb3`, EffectsHDZH 312 Dateien, 29,5 MB.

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

## Aufgabe 44 — HD-Effekttexturen und scharfe Partikel (Stand 2026-12-16, Kollege; in `dx11` seit `9eeefc9e7`, Haupt-PC vorgespult)
**Nachprüfung Haupt-PC vor dem Zusammenführen (AMD, 1280×720, `-captureFastForward`, mit Hitzeflimmern, `.big` vom Server über `-mod`):** `-noHdEffects -noSharpParticles` gegen `dx11` `f6bd15e6f`: 8/8 Bilder pixelgleich (emp-patriot 6700/6740/6780, lights-out 1200/2400, tournament-city 3000/6000/9900); zwei Läufe 24/24 gleich; an gegen `dx11`: emp-patriot 14–36 % der Pixel, davon 3,6 % um 4 Stufen oder mehr, keiner um 64 (Rauchschleier um 1 Stufe, Explosionen klarer gezeichnet), Nacht gleich; Prüf-Replays mit `-Mod` 10/10.
**HD-Texturen:** `Art/EffectsHD/<name>.dds` ersetzt die Partikeltextur gleichen Namens (`W3DFileSystem::Set_Name`; Schalter `HdEffects`, `-hdEffects`, `-noHdEffects`, Standard an). Die Datei enthält oben **eine neue Stufe in doppelter Auflösung** und darunter **alle Stufen des Originals Byte für Byte**, im Format des Originals (DXT bleibt DXT). Alle 74 vorhandenen Partikeltexturen, `EffectsHDZH.big` 6,7 MB (SHA256 `072de7eb…`, vorher `15729ca5…`, auf dem Kollegen-PC `D:\ZH-Messung\3b\fx-mod`). Texturspeicher 1,6 → 6,4 MB; der Partikel-Atlas hat feste Größe. **Die .big muss in jeden Release-Ordner** (Launcher lädt sie mit `-mod`). Werkzeuge `scripts/renderer/effecthd` (`effecthd.py` mit `ZH_GENERALS_DIR`/`ZH_ZEROHOUR_DIR`, eigener Kodierer `bcenc.py`, kein Download).
**Scharfe Partikel:** Allein bringt HD bei 1080p nichts (Effekt meist 30–150 Pixel, Textur 256 → die Karte nimmt eine kleinere Mip-Stufe). Deshalb werden Billboard-Partikel mit **Mip-Bias −1** abgetastet (eine Stufe schärfer). Schalter `SharpParticles`, `-sharpParticles`, `-noSharpParticles`, zum Ausprobieren `-particleMipBias <Hundertstel>`. Nutzer wählte die ganze Stufe („Ganze Stufe (rechts)“) gegen die halbe. Umsetzung: neues Feld `particle_billboard` im Renderzustand, gesetzt in `pointgr.cpp` und `sortingrenderer.cpp` neben `Set_Soft_Particles` (**Hinweis an Haupt-PC:** zwei Zeilen im Partikel-Zeichnen, weiche Partikel unverändert), Bias im Sampler-Schlüssel (Bits 22–25).
**Befunde:**
- TGA statt DDS verworfen: schon das unveränderte Original als TGA machte den Hof additiver Blitze dunkler (Engine-Mips statt der mitgelieferten).
- Gewinn: kleine, scharfe Texturen (Erdbrocken, Linsenstrahlen, Funken) deutlich; weiche Explosionen und Rauch wenig. Mit dem Bias sichtbar bei 1080p: Rauchfahnen und Mündungsblitze klarer, die hellen Blitzflecken kleiner und knackiger.
**Prüfungen (x64, RTX 3060, Launcher-Daten, `-noHeatShimmer`):**
- Alles aus plus `-noHdEffects -noSharpParticles`, mit geladener .big, gegen reines `dx11`: 18/19 Bilder aus 6 Prüf-Replays pixelgleich; emp-patriot 5850 ist der bekannte Wackler (beide Seiten nicht wiederholbar, 1 Pixel um 1).
- Prüf-Replays 10/10 (`Werkzeuge/pruef-replays.ps1 -Mod`), Schlüssel gleich `dx11` und gleich der Referenz des Haupt-PCs.
- Bildrate 1920×1080, je 2 Läufe: emp-patriot aus 402/410, an 399/407; tournament-city aus 285/279, an 282/281 — im Rauschen.
- 1080p an gegen aus: emp-patriot 6740/6750/6760 8,0/9,9/5,5 % der Pixel, bis 83 Stufen; tournament-city 9900 1,2 % (Rauch), textur-schatten 8500 0,1 %. Eine echte Feuer-Szene liegt in keinem Prüf-Bild.
**Inhaltlich überarbeitet (`33883e4109`, Nutzer „so übernehmen“):** `EXFire01` (nur warm eingefärbt) mit mehr Flammenstruktur, gelb-weißem Kern, tiefroten Rändern; `EXexplo03` (31 von 159 Partikelsystemen färben sie blau/grün/lila) nur Struktur und hellerer Kern, Farbton bleibt. Alle Stufen neu aus der überarbeiteten obersten (`aufwerten_dds.py`). Archiv jetzt SHA256 `072de7eb…`. Im Spiel: brennendes Fahrzeug emp-patriot 8700 deutlich feuriger; große, schon überstrahlte Explosionen (8100) etwas weißer. Rauch unverändert (Probe brachte kaum etwas).
**Weitere 9 Feuertexturen (`ca5129e6c6`, Nutzer „Ja, weitere“):** volle Fassung `EXexplo01`, `EXfthrower01/02`; nur Struktur (sonst weiß ausgebrannt) `EXFireball03/04`; Struktur und Kern, Farbton bleibt `EXFireRing`, `EXFireEmbr`, `EXexplo05`, `EXfthrower06`. Dunkle Stellen bleiben unangetastet (beim Flammenwerfer wurde der fast schwarze Grund braun → additiv ein Viereck). Alles aus den unüberarbeiteten HD-Texturen geschrieben, Archiv SHA256 `9f19cbc0…`. In den Prüf-Replays kaum zu sehen (nur tournament-city 11400, ein überstrahlter Feuerball); Flammenwerfer kommen dort nicht vor.
**Flammenpanzer (`8c533d3349`, Build 24/25):** Replay des Nutzers `pruefluecken\flammenpanzer.rep` (5:32, Kamera folgt dem Dragon-Panzer; Strahl 3750/7200, lila Napalm 9450). Der Strahl besteht aus vielen additiven `EXexplo03`/`EXfthrower01`-Teilchen übereinander und brannte mit dem helleren Kern plus Glühen weiß aus. Jetzt `EXexplo03` nur Struktur, `EXfthrower01` Feuerfarben, beide auf **45 % Helligkeit** (`ZH_FIRE_DARK`, Nutzer-Wahl). Folge: auch andere Feuer und brennende Wracks (emp-patriot 8700) dunkler als im Original. Flammenkörper `EXfthrower05` (ALPHA/MULTIPLY) unverändert.
- **Für Bildprüfungen mit Effekten an immer `-noHeatShimmer`** (sonst nicht wiederholbar, vor `6619a1c35`).

## Kantenglättung als Standard (Kollege 2026-12-22, fertig geprüft, nicht verteilt)
- Zweig `kollege/kantenglaettung` `5758d0457` auf `dx11` `10d7a0972`, nur lokal beim Kollegen (nicht gepusht).
- **Was:** Ohne Wahl des Spielers gilt 4×. Das Optionsmenü schrieb bisher bei jedem „Annehmen“ `AntiAliasing = 0`; eine 0 zählt deshalb nur noch zusammen mit `AntiAliasingChosen = yes`. Bildschirmfilter (Schwarz-Weiß, Unschärfe) gehen jetzt auch mit Kantenglättung.
- **Neuer Schalter `-antiAliasing 0|2|4|8`** übergeht die Optionsdatei. **Bildvergleiche gegen alte Stände brauchen ab diesem Zweig `-antiAliasing 0`**, sonst läuft 4×.
- **Geprüft:** `-antiAliasing 0` gegen die alte exe 8/8 Bilder gleich; Filter mit 4× sichtbar; 10/10 Prüf-Replays gut.
- **Bildrate** ([[Werkzeuge/aa-bildrate.ps1]], RTX 3060 + Ryzen 7 3800X, 1920×1080, `emp-patriot` Bild 1200 bis 9000 ohne Bildlimit, je 3 Läufe im Wechsel, Streuung höchstens 2,3 %):

| Stufe | Bilder/s | ms je Bild | gegen aus | GPU-Last (Median) |
|---|---|---|---|---|
| aus | 302 | 3,31 | – | 45–48 % |
| 4× | 249 | 4,01 | +0,70 ms (−17 %) | 87–96 % |
| 8× | 163 | 6,13 | +2,82 ms (−46 %) | 97 % |

- Heißt: Ohne Glättung bremst die CPU, mit 4× und 8× die Grafikkarte. Nur eine Karte und eine Auflösung gemessen; 2560×1440 und schwächere Karten (Haupt-PC, AMD) fehlen.
- Grenze: MSAA glättet keine Alpha-Test-Kanten (Zäune, Laub).

## Umgebungsverdeckung, Schärfe, Farben (2026-12-30, Haupt-PC, Worktree `Desktop\ZH-Grafik`, Zweig `haupt/grafik` `b74cba2fd`, nicht verteilt)
- **Umgebungsverdeckung:** `Render/AmbientOcclusion`, `Shaders/AmbientOcclusion.hlsl`. Tiefe → Abstand → Horizonte in 2 oder 3 Richtungen → kantentreu geglättet → ins Bild multipliziert, mit Glättung je Abtastpunkt. Läuft nach den festen Objekten und **vor den Bäumen** (sonst werden die Blätter dunkel und fleckig), Umrisse hinter Gebäuden bleiben frei. Reichweite 16 Einheiten, Stärke 80 %.
- **Schärfe und Farben:** im letzten Durchgang von `PostEffects.hlsl`, auch ohne Glühen. Schärfe nur auf Helligkeit, an harten Kanten fast null. Farben: Mitte leicht angehoben, sanfter Kontrast, Lichter wärmer, Schatten kühler.
- **Schalter:** `Options.ini` `AmbientOcclusion` (off/low/high, Standard low), `Sharpening`, `ColorGrading` (yes/no). Befehlszeile `-ssao off|low|high`, `-noSsao`, `-ssaoRadius`, `-ssaoStrength`, `-ssaoDebug`, `-noSharpening`, `-sharpness`, `-noColorGrading`, `-gradingStrength`.
- **Geprüft:** alle drei aus = Basis `50d6dc7bf` pixelgleich (8/8, nach dem Verschieben vor die Bäume nochmals 4/4), Prüf-Replays 10/10.
- **Bildrate** (RX 9060 XT, 2560×1440, 8× Glättung, `superwaffen-nah` 900–4500, je 3 Läufe, Streuung bis etwa 30 %): aus 498/502/409, niedrig 539/393/456, hoch 324/296/378, nur Schärfe+Farben 468/536/508, hoch+Schärfe+Farben 320/360/382. Also niedrig und Schärfe/Farben im Rauschen, hoch etwa 0,9 ms je Bild. Niedrig und hoch sehen fast gleich aus.
- **Vergleichsbilder ab hier** gegen alte Stände: `-noSsao -noSharpening -noColorGrading`.
- Werkstatt (nicht in Git): `ZH-Grafik\build\werkstatt` mit `baue.ps1`, `bilder.py`, `vgl.py`, `replays.ps1`; alle warten, bis kein anderes Spiel und kein Bau läuft.

![[grafik-etappe1.jpg]]

## Relief und Glanz für Gebäude und Fahrzeuge (2026-12-30, Haupt-PC, `haupt/grafik` `3d4846088`, fertig, nicht verteilt)

Der Shader leitet Relief und Glanz aus der eigenen Farbtextur des Modells ab (Helligkeit = Höhe), keine neuen Texturdateien. `W3DMaterial.hlsl` `SURFACE_DETAIL`, Backend `Surface_Detail_Active`. Nicht für Soldaten (Skins), durchsichtige Zeichnungen, Spiegel-Texturen, selbstleuchtende Zeichnungen.

- Schalter: Options.ini `SurfaceDetail`, `-[no]surfaceDetail`; Stärke `-surfaceBump` (0.9), `-surfaceGloss` (50), `-surfaceSky` (90).
- **Falle:** Jede Helligkeitsstufe als Relief ließ Tarnfarbe wie zerknüllte Folie aussehen. Deshalb zählen nur Kanten (`surfaceStep`, 0.03 bis 0.16).
- Geprüft: alles aus = 8/8 Bilder pixelgleich mit dem Stand vor Etappe 1; Replays 10/10 (auch für AO „niedrig“); 2560×1440, 8× MSAA, je 3 Läufe: 513 → 490 Bilder/s (rund 0,1 ms). Fahrzeuggruppen aus der Nähe bei Tag und Nacht angesehen (nachgeholt in Etappe 6).
- Links vorher, rechts nachher: ![[grafik-etappe2.jpg]]

## Leuchtende Fenster bei Nacht (2026-12-30, Haupt-PC, `haupt/grafik` `ef4d0f4e0`, fertig, nicht verteilt)

Nur auf Nachtkarten. Hell gemalte Fenster (Stadt, alle Fraktionen) bekommen einen weichen Schein. Dunkle Glasscheiben werden warm beleuchtet, je nach Ort verschieden hell. `W3DMaterial.hlsl` `GLOW_WINDOWS` / `NIGHT_LAMPS` / `windowLight`, Backend `Night_Light_Of_Draw`, Zustand des Gebäudes in `W3DScene.cpp` (nicht im Bau, verkauft, ohne Strom, EMP, Ruine).

- Schalter: Options.ini `NightWindows`, `-[no]nightWindows`, Stärke `-nightWindowStrength` (100).
- **Falle:** Glas nur an der Farbe erkennen geht nicht: Tanks, blaue Dächer, Zierleisten und Wappen leuchteten mit. Dunkle Scheiben leuchten deshalb nur in Texturen mit Namen `jgx…` (Superwaffen-General, die einzigen mit echten dunklen Scheiben). Neue Gebäude mit dunklem Glas dort eintragen.
- **Falle:** Das Spiel schreibt oft Farbe ohne Alpha. Die Marke „Licht ohne Hitze“ steht im Alpha des Glüh-Ziels, ohne sie verzerrt das Hitzeflimmern die Fenster. Lösung: `BlendState::secondTargetWritesAll`.
- Geprüft: 45 Gebäude bei Nacht aus/an angesehen; alles aus = 12/12 Bilder pixelgleich; Replays 10/10; 2560×1440 nachts, je 3 Läufe: 338 → 348 Bilder/s (kein messbarer Unterschied). Nicht im Bild geprüft: Baustelle, ohne Strom, EMP.
- Links vorher, rechts nachher: ![[grafik-etappe3.jpg]]

## Wasser mit Tiefe, Spiegelung und Schaum (2026-12-30, Haupt-PC, `haupt/grafik` `bd19243ae`, fertig, nicht verteilt)

Flüsse und Wasserflächen werden nach ihrer Tiefe gezeichnet: am Ufer klar mit gebrochenem Grund, tief in der Farbe der Karte. Himmel und Ufer spiegeln sich, Schaum an Ufern und Felsen. `Water.hlsl` `WATER_SURFACE` / `psSurface`, Backend `Prepare_Water_Surface` (kopiert Bild und Tiefe einmal je Bild), `Draw_River`, `Draw_Area`.

- Schalter: Options.ini `WaterSurface`, `-[no]waterSurface`.
- Das Wassergitter (`Draw_Water_Grid`, Überflutungen) behält das alte Aussehen.
- **Falle:** Wo Fluss und Fläche sich überlappen, muss der Rand über Alpha auslaufen, sonst entsteht ein Strich.
- **Falle:** Wasser mit wenig Alpha (Strand, Oase) wird sonst milchig, deshalb `dense`.
- Geprüft: Schalter aus = 18/18 Bilder pixelgleich; Replays 10/10; 2560×1440 direkt am Wasser, je 3 Läufe: aus und an etwa 190 Bilder/s. Angesehen: Fluss, See im Schnee, Strand, Oase, Nacht. Es gibt keine Nachtkarte mit Wasser unter den Prüf-Replays, die Nacht war im Test umgeschaltet.
- Links vorher, rechts nachher: ![[grafik-etappe4.jpg]]

## Oberfläche, Wasser und Himmel scharf für 4K (2026-12-30, Haupt-PC, `haupt/grafik` `b3f3fd068`, fertig, nicht verteilt)

103 Bilddateien der Oberfläche (Menüs, Leiste, Knöpfe, Porträts; 512er vierfach, 1024er doppelt) in `Art/InterfaceHD`, dazu 17 Wasser- und Himmelsbilder vierfach in `Art/EffectsHD`. Nur Originalbilder, eigene Bilder des Mods bleiben.

- Schalter: Options.ini `HdInterface`, `-[no]hdInterface`. Wasser und Himmel hängen an `HdEffects`.
- Werkzeuge in `scripts/renderer/effecthd`: `oberflaeche.py` (prep, finish), `x4.py` (Real-ESRGAN in kleinen Gruppen mit Kontrolle), `himmelwasser.txt` für `modell4.py`.
- **Pakete:** `OberflaecheHDZH.big` und `…2` bis `…5` liegen nur lokal in `ZH-Grafik\build\werkstatt\mod` (nicht in Git, nicht löschen). Zusammen 485 MB, gepackt etwa 115 MB. Beim Verteilen müssen sie mit.
- **Falle:** Real-ESRGAN liefert in langen Läufen irgendwann nur noch Rauschen und meldet trotzdem Erfolg (2690 von 2774 Bildern). Deshalb immer `x4.py`.
- **Falle:** Knöpfe liegen in Sammelbildern dicht an dicht, jeder wird einzeln vergrößert. Ohne Zwischenstufen würden die großen Bilder in 1080p flimmern.
- Nacht- und Dämmerungshimmel weggelassen: kein sichtbarer Unterschied.
- Geprüft: aus oder ohne Dateien = 17/17 Bilder pixelgleich; Replays 10/10; 2560×1440, je 3 Läufe: aus und an etwa 513 Bilder/s. Im Spiel angesehen: Leiste aller drei Fraktionen in 4K, eine in 1080p, Hauptmenü. Ebenso Ladebildschirm (Start und Gefecht), Herausforderungs-Menü und Punktetafel (nachgeholt in Etappe 6). Nicht angesehen: Ladebildschirm der Kampagne.
- Links vorher, rechts nachher: ![[grafik-etappe5.jpg]]

## Grafikmenü (2026-12-30, Haupt-PC, `haupt/grafik` `b4282599d`, fertig, nicht verteilt)

Knopf „Grafik“ im Optionsmenü, im Hauptmenü und im Spiel: 30 Schalter, dazu „Schatten in Ecken“ (Aus, Normal, Hoch) und die Stufen Niedrig, Mittel, Hoch, Ultra. „Hoch“ ist der Standard. `JudgementGrafikMenu.cpp` (Tabelle `SWITCHES`), Seite aus `ui_menue.py`, Texte in `Texte/Grafik.txt`.

- **Neuer Effekt ins Menü:** Zeile in `SWITCHES`, Name in `GRAFIK_LINKS` oder `GRAFIK_RECHTS`, Text in `Grafik.txt`. Danach `JudgementDaten.big` neu bauen, ohne sie fehlt die Seite.
- Ohne Stern gilt sofort, mit Stern ab dem nächsten Start (wird beim Laden gebaut).
- Kantenglättung fehlt noch im Menü: der Zweig `kollege/kantenglaettung` ist nicht hochgeladen. Bis dahin gilt `AntiAliasing` in der Options.ini.
- **Falle:** Das Optionsmenü hält eine eigene Kopie der Options.ini und schrieb bei „Annehmen“ die alten Werte über die einer Unterseite. Jede Unterseite ruft deshalb nach dem Speichern `OptionsMenuRereadPreferences()`.
- **Falle:** Unsichtbar breite Textfelder schlucken Klicks auf Knöpfe darunter (die Überschrift „Optionen“ tat das).
- Geprüft: echte Klicks im Menü, Deutsch und Englisch, Speichern bleibt erhalten; Umschalten im laufenden Spiel = Start mit der Einstellung, 10/10 Bilder pixelgleich; neue Effekte aus = Stand vor Etappe 1, 12/12 bei gleichen Dateien; Replays 10/10, auch mit allen Effekten aus.
- Bildrate 2560×1440, 8× MSAA, zwei Szenen, je 2 Läufe: Niedrig 900 bis 1300, Mittel 650 bis 760, Hoch 450 bis 510, Ultra 330 bis 360.
- Links das Menü, rechts Niedrig gegen Ultra: ![[grafik-etappe6.jpg]]

## Hier geht es weiter

- **Alle sechs Etappen sind für alle verteilt** (2026-12-30, Nutzer „Ja, hochladen“): Build 102 (stable) und 103 (test) = `0.1.51-f2aeb109d`, Zweig `haupt/grafik-live` = Live-Stand Build 100 (Genesis) + Grafik + Wappen. Weiterarbeiten ab `haupt/grafik-live`, nicht ab `haupt/grafik`. Download je Spieler rund 590 MB (der Launcher packt nicht; die „115 MB“ weiter oben gelten nur gepackt).
- **Falle:** Partien aus der Werkstatt ohne Fenster (`-headless`) speichern Blickrichtung 0. Beim Abspielen ist die Sichtweite der Kamera 0, die Tiefe stimmt nicht und das Wasser fehlt. Kein Fehler des Spiels; für Bilder eine Testkamera setzen.
- Kantenglättung ins Menü, sobald `kollege/kantenglaettung` da ist.
- **Wappen repariert** (`haupt/grafik` `e9b93f499`, einzeln auf `haupt/wappen` `3b18bb9b0`, verteilt mit Build 102): kleine Münzen für den Infanterie-General im Herausforderungs-Menü (`scripts/models/infanterie_muenzen.py`), Wappen der neuen Generäle ohne schwarzen Kasten. **Falle:** `pngtga.tga` behält Durchsichtigkeit nur mit `alpha=True`.
- Werkstatt `ZH-Grafik\build\werkstatt` (nicht in Git, nicht löschen): `baue.ps1`, `bilder.py`, `vgl.py`, `replays.ps1`. Warten von selbst auf fremde Spiele und Bauten.
