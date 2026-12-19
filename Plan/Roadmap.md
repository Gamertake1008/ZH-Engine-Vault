# Roadmap (Stand 2026-12-16)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst DirectX 11, dann sichtbare Grafik-Verbesserungen (Etappe 3b, vorgezogen am 2026-12-08), dann 64 Bit, danach Pathfinding.** Tatsächlich ging es nach DirectX 11 auf Wunsch des Nutzers mit 64 Bit und Logik weiter (2026-12-14: „jetzt gehen wir die Logik an“); beides ist seit 2026-12-15 in `dx11`. Seit 2026-12-15 läuft Etappe 3b (Kollege).

## Wer arbeitet gerade woran (Stand 2026-12-16)
- **Partikelkanone (Teil E1, Nutzer 2026-12-16 „Ja, so aufteilen“):** **Kollege** macht die Texturen (Aufgabe 45 in [[Anleitung-Kollege]]), **Haupt-PC** die neuen Teile per Code (glühender Boden, Plasma-Spur, Linsenreflex, D2/D3) in `W3DLaserDraw.cpp`, `PostEffects.*` und neuen Dateien — dort nicht gleichzeitig arbeiten. **Glühender Boden, Plasma-Spur und Linsenreflex fertig, in `dx11` `34a590d2e`** (vorgespult von `haupt/bodenglut`, Nutzer „Ja, übernehmen“): Farbe folgt dem Strahl (Superwaffen-General magenta), ohne Kanone 16/16 pixelgleich, Prüf-Replays 10/10, Kanonen-Replays nach dem Effekt pixelgleich ([[Plan/Grafik-Gesamtplan]] „E1 Stand“). Offen in E1: Texturen (Kollege, Aufgabe 45), D3. **D2 Brocken und Staub fertig, in `dx11` `ad75689e2`** (aus = vorher pixelgleich, Logik gleich, 10/10). **Leuchtspuren mit Glow, rot wie Phalanx, und Partikel-Limit fest 1 Milliarde: in `dx11` `d99f75251`** (Partikel-Limit 100 aus der Options.ini des Nutzers hat Flammen und Mündungsfeuer verschluckt; [[Plan/Grafik-Gesamtplan]] „Leuchtspuren“, „Partikel-Limit“). **D3 Glut, B5 Panzerrauch, D4 Einsturz-Staub: in `dx11` `0cdc8cce4`** (geprüft 8/8, 10/10, CRC mit Grafik gleich; Nutzer „sieht gut aus übernehmen“). **Einsturz-Double für zivile Gebäude in `dx11` `fe96be034`** (Nutzer „passt einbauen“; Prüflauf nachgeholt 2026-12-17: Prüf-Replays 10/10). **MIRV mit sichtbarer Teilung + neues Atomsilo in `dx11` `1cc7255bd`** (vorgespult von `haupt/mirv`, Nutzer „passt in dx11 übernehmen“; [[Plan/Superwaffe-MIRV]], [[Plan/Atomsilo-Modell]]). Alles hier ist seit Build 32/33 verteilt (unten).
- **Licht pro Pixel (C1 Stufe 1+2) in `dx11` `c717d5cd0`** (vorgespult von `haupt/licht`, Nutzer 2026-12-17 „Ja, übernehmen“): Explosionslicht pro Pixel auf Boden, Straßen, Einheiten, Gebäuden ([[Plan/Licht-pro-Pixel]]). Mit genau dieser exe geprüft: Replays 10/10, `-noPixelLights` 8/8 und an ohne Lichter 8/8 pixelgleich mit `4a8143afe`. Verteilt als Build 34/35 (unten).
- **Weiche Schatten (C2 Stufe 1) in `dx11` `90f0b760b`** (Nutzer 2026-12-17 „c2“, dann „alles so lassen und hochladen“): Schattenkarten der Sonne statt harter Volumenschatten, Längen wie im Original ([[Plan/Schattenkarten]]). Aus 8/8 pixelgleich, Replays 10/10; **Zeitmessung offen** (PC war belegt). **HD-Bulldozer** (`ModelleHDZH.big`, [[Plan/Grafik-Gesamtplan]] „A1 Stand“), Liste in `dx11` `481ebe775`. Verteilt als Build 38/39 (unten). **USA-Bulldozer + GLA-Arbeiter HD in `dx11` `950a8fad6`** (Code: `.tga` aus `Art/EffectsHD` für Hausfarben-Texturen), verteilt als Build 40/41.
- **MIRV ohne eigene Ansage in `dx11` `9a0c8f815`** (Nutzer 2026-12-17: „zweite Stimme … muss raus, nur die standard“): nur Daten, MIRV-Replay bis zum Ende pixelgleich. Verteilt als Build 36/37 (unten).
- **`kollege/effekte-hd` bis `d5612abe5` ist in `dx11` (`4097e9cd6`, 2026-12-16):** Glühgrenze, Quellgrenze, Superwaffen- und Flammenwerfer-INI. Geprüft: `-bloomLimit 0 -bloomSourceLimit 0` gegen `dx11` `34ae305d4` 8/8 Bilder pixelgleich, Prüf-Replays 10/10. Releases brauchen dafür die neue `EffectsHDZH.big` ([[Anleitung-Veroeffentlichen]]).
- **Haupt-PC:** Launcher, Verteilen, Fehlerbehebung aus dem Spielen, Grafik Teil D/E. **Kollege:** Effekte auf `kollege/effekte-hd` ([[Plan/Grafik-3b]]).
- **Auf `dx11` (`8a7fc858b`, 2026-12-16 auf `kollege/grafik-3b` vorgespult, Nutzer „ja, vorspulen“ und „erst seine Sachen verteilen“): Bloom, Glühen, weiche Partikel, Bodentexturen (anisotrop, Bodenabwandlung), HD-Boden-Umbau, Druckwellen;** Prüf-Replays 10/10 gleich (x64). Etappe 3 fertig, D3D8 gelöscht; dazu gemergt (2026-12-15, Nutzer „ja, mach das“ / „ja, mergen“):
  - `kollege/x64` (`e1eb1b2da`), `kollege/logik-3` mit logik-1/2 (`2aaed0846`)
  - `kollege/fps-kamera` (`c4f74ae79`): `-fps`/`-noFPSLimit` in jedem Build, Spieltempo von der Bildrate getrennt, Netzwerkspiele Logik fest 30, Regler Kamerahöhe
  - `kollege/lan-version` (`5cf255d0f`): Beitritt nur mit gleicher exe- und INI-Prüfsumme; `kollege/joinlan` (`d2fed7ee8`): `-joinLAN <IPv4>`
  - Launcher-Sperre (`422f0ab57`); Ton-Absturz-Fix (`8e1b2eb82`): OpenAL-Ende-Rückrufe laufen auf dem Spiel-Thread statt ungesperrt im Ton-Thread (Wettlauf mit geteilten Umgebungsgeräuschen, Absturz beim Nutzer in `playSample3D`). Miles-x86 hat denselben Wettlauf aus dem Original. Ton-Fix im Spiel bestätigt (Nutzer 2026-12-16: „funktioniert“), eigene Replay-Prüfung dafür nicht nötig.
  - **Geprüft** mit [[Werkzeuge/pruef-replays.ps1]] (10 Prüf-Replays, Referenz des Haupt-PCs): bis `d2fed7ee8` x86 = x64, je 20/20. Die Kennzahlen weichen von der Tabelle des Kollegen ab (andere Spieldaten, nicht geklärt).
- **Auf `dx11` `0b49159b7` (2026-12-16, Nutzerwünsche):** **LAN-Spielgeschwindigkeit** (Gastgeber-Regler 15–60, 30 = normal; Nutzer „das ist insane geil“), **Startgeld bis 1 Million** (75k/150k/500k/1M, auch im Gefecht), **Schuss-Rauch** an Maschinengewehren und -kanonen. Daten in `GameData/Judgement`, gebaut von `judgement_big.py` zu `JudgementDaten.big`. Prüf-Replays 10/10 ohne und mit der .big. Einzelheiten [[Plan/Judgement-Daten]].
- **Beitritt in laufende Partien (Nutzer 2026-12-18, Haupt-PC, begonnen):** freier Platz in der Lobby (z. B. 5/6), Neuer kommt später mit eigener Basis dazu, Pausenfenster bei allen. Erst Etappe 1: geladenes Spiel läuft exakt weiter. [[Plan/Beitritt]].
- **Fünf neue FX (2026-12-18, Haupt-PC, in `dx11` `10d7a0972`, vorgespult von `haupt/fx2`, Nutzer „Ja, übernehmen“):** B9 Mündungslicht, B7 Funken und Glut, B10 Querschläger, B11 Staubfahnen, B12 Krater. Nur Darstellung, alles aus 8/8 pixelgleich, Prüf-Replays 10/10 (auch mit allen Effekten aktiv). Für eine Verteilung neue `JudgementDaten.big` und `EffectsHDZH.big`. [[Plan/Grafik-Gesamtplan]] „B7, B9–B12 Stand“.
- **B6 Explosionslicht (2026-12-18, Haupt-PC):** in `dx11` `2b1263116` (Nutzer „Passt, übernehmen“), verteilt als Build 44/45 (unten): Explosionen ohne eigenen Lichtpuls werfen farbiges Licht pro Pixel, eigene Lichtpulse größer. Nur Darstellung, Schalter `ExplosionLights`. Aus 8/8 pixelgleich, 10/10, keine Mehrzeit. [[Plan/Grafik-Gesamtplan]] „B6 Stand“.
- **B8 Brandflecken HD (2026-12-18, Haupt-PC):** in `dx11` `1b9a69c8e` (Nutzer „Ja, übernehmen“), verteilt als Build 42/43 (unten): neuer 1024er-Atlas `EXScorch01` (in `EffectsHDZH.big` zu tauschen) + anisotroper Filter für Brandflecken. 8/8 ohne Filter, 10/10. [[Plan/Grafik-Gesamtplan]] „B8 Stand“.
- **Verteilt (2026-12-19 nachts, Kollege, Nutzer „Ja, beide Kanäle“):** Build 60 (stable) / 61 (test) = `0.1.29-557ebeee4`: Build 58 plus **Rechts fahren bei Gegenverkehr** (`PRESERVE_RETAIL_ONCOMING_VEHICLES` 0, Zweig `kollege/glatte-wege` `557ebeee44`, [[Plan/Logik]]). Verhalten geändert: **alte Replays mit Fahrzeugbegegnungen passen nicht mehr** (8 von 10 Prüf-Replays laufen auseinander, alle ohne Absturz); deterministisch (Szene zweimal gleich). `.big`/DLLs gleich Build 58. Probelauf, exe nach dem Hochladen neu geholt, Hash gleich (`5104b606…`). Release-Ordner `D:\ZH-Messung\release-557ebeee4`.
- **Verteilt (2026-12-19 abends, Kollege, Nutzer „Ja, veröffentlichen“):** Build 58 (stable) / 59 (test) = `0.1.28-78182de31`: Build 56 plus **weiche Partikel bündeln**. Der Verblass-Abstand steht in den Ecken statt im Zeichen-Zustand. Dadurch halbieren sich die Zeichenaufrufe an der Heli-Schlacht von „Neues Grafik test fur claudi“ (6.493 → 3.111), Minute 15 49,5 → 45,8 ms. Zweig `kollege/partikel-mehrkern` (`78182de31c`), dx11 hatte nichts Neues, `.big`/DLLs gleich Build 56. Geprüft: schwere Bilder pixelgleich, Logik 10/10, Sperre, Probelauf, exe nach dem Hochladen neu geholt, Hash gleich (`94eae5de…`). Release-Ordner `D:\ZH-Messung\release-78182de31`.
- **Verteilt (2026-12-19 nachmittags, Kollege, Nutzer „Ja, veröffentlichen“):** Build 56 (stable) / 57 (test) = `0.1.27-17b8b921b`: Build 54 plus **Staub-Umbau** (ein `JGVehicleDust`-System je Fahrzeug statt eines je Staubwolke: in der großen Schlacht 4.700 statt 18.300 Partikelsysteme, gleich viel Staub) und **Partikel-Update auf mehreren Kernen** (`-particleThreads`, Standard Kerne−1, höchstens 7). Schlimmste Stelle von „Grafik test claudi“ 73 → 62 ms je Bild. Zweig `kollege/partikel-mehrkern` (`17b8b921ba`, das verteilte Sortieren per Revert wieder raus), dx11 hatte nichts Neues. `.big` und DLLs gleich Build 54. Geprüft: Logik 10/10 Prüf-Replays, Bilder (Kerne bitgleich, Staub nur Zufallsreihenfolge anders), Sperre, Probelauf, exe nach dem Hochladen neu geholt, Hash gleich (`87863a7b…`). Release-Ordner `D:\ZH-Messung\release-17b8b921b`.
- **Verteilt (2026-12-19 nachts, Kollege, Nutzer „Ja, veröffentlichen“):** Build 54 (stable) / 55 (test) = `0.1.26-ae9416446`: Build 52 plus **Absturz-Fix beim Zeichnen sehr vieler Partikel** (Absturzabbild des Nutzers: `memcpy` in `SortingRendererClass::Flush_Sorting_Pool`, sortingrenderer.cpp:483. Seit dem Partikel-Limit von 1 Mrd. (`d99f75251`) kamen über 65535 sortierte Eckpunkte in einen Topf, 16-Bit-Anzahl und -Indizes liefen über. Jetzt zeichnet ein zu großer Topf seine eine Sortierung in Stücken mit eigenem Puffer.) Commit `ae9416446` auf `kollege/gpu-entlastung` (**nicht** in `dx11`, dx11 hatte nichts Neues). Nur die exe ist neu (gesperrt `3d1e88e4…`), `.big` und DLLs byte-gleich Build 52. Geprüft: Absturz mit 200-fachen Partikeln (TEST-ONLY `ZH_TEST_PMUL`) nachgestellt, alte exe stürzt an derselben Stelle ab, neue läuft durch; Stück-Weg erzwungen 9/9 pixelgleich; Logik 11 Prüf-Replays gleich Build 52; Probelauf; nach dem Hochladen exe aus Build 54 frisch geladen, Prüfsumme richtig. Offen: Rauch von Gebäuden/Bulldozern wirkt seit dem Limit sehr dicht (Nutzer wollte vorerst nur den Fix). Release-Ordner `D:\ZH-Messung\release-ae9416446`.
- **Verteilt (2026-12-19, Kollege, Nutzer „Ja, veröffentlichen“):** Build 52 (stable) / 53 (test) = `0.1.25-81db7ee7e`: Build 50 plus **Gelände-Normalen nicht bei jedem Scrollen** (mit Licht pro Pixel rechnete das Spiel beim Scrollen die Normalen der ganzen Karte neu und lud sie hoch; gemessen in der großen Schlacht: CPU-Zeichnen 4,29 → 2,43 ms je Bild, Arbeit je Bild −12 %; Einzelheiten [[Plan/DirectX11]] unter Zeitmessung). Merge `81db7ee7e` auf `kollege/gpu-entlastung` (= `kollege/ingame-ui` `7d939391b` + `31e9efd8e`, **nicht** in `dx11`); gegenüber Build 50 nur `HeightMap.cpp` anders. exe gesperrt `60442bce…`; alle vier `.big` und DLLs byte-gleich Build 50 (gegen dessen Manifest geprüft). Geprüft: Fix allein 8/8 pixelgleich, Logik 11 Prüf-Replays gleich (Prüfsummen-Folge mit Release-Daten), Probelauf, nach dem Hochladen Build 52 und 53 frisch geladen, exe-Prüfsumme und Manifeste richtig. Release-Ordner `D:\ZH-Messung\release-81db7ee7e`.
- **Verteilt (2026-12-18, Kollege, Nutzer „Du kannst sie jetzt als update im launcher verfügbar machen“):** Build 50 (stable) / 51 (test) = `0.1.24-7d939391b`: **Tastenbelegung** als eigenes Kapitel im Optionsmenü (General → Arbeiter/Gebäude/Einheit → Knopffeld mit Bildern und Tasten, Knopf anklicken und Taste drücken; Tasten je Knopf-Beschriftung, gelten bei allen Generälen mit demselben Knopf), Speicherfehler der Hotkeys behoben, Absturz bei Esc auf den Seiten „Oberfläche“/„Tastenbelegung“ behoben; „Oberfläche“ nur noch Stil und Farbe. Von `kollege/ingame-ui` `7d939391b` (dx11 hatte nichts Neues, **nicht** in `dx11`). exe gesperrt `2ea5d43c…`; `JudgementDaten.big` neu `f5327c57…` (56 Dateien: neu `judgementtasten.wnd`, geändert `judgementoberflaeche.wnd`, `optionsmenu.wnd`, beide `generals.csf`); `EffectsHDZH` `39fb55cd…`, `ModelleHDZH` `a3bb8f02…`, `TerrainHDZH` `5c635a24…` und DLLs byte-gleich Build 49. Geprüft: im Spiel Taste setzen, Speichern, Neustart, Laser-General, Bauen per Taste im Gefecht, Esc/„Alles zurücksetzen“; Prüf-Replays 10/10; Server-Abgleich danach stable 50 / test 51. Release-Ordner `D:\ZH-Messung\release-7d939391b`.
- **Verteilt (2026-12-18, Kollege, Nutzer „Release beide“):** Build 48 (stable) / 49 (test) = `0.1.23-6b0ec22d4`: **Ingame-UI** von `kollege/ingame-ui` ([[Plan/Ingame-UI]]): 6 Stile + freie Farbe, Hotkeys je Knopf, Optionsseite „Oberfläche“, kleine Knöpfe, Minimap ohne schwarze Balken, Erfahrungsleiste; mit `origin/dx11` `10d7a0972` gemergt (Merge `6b0ec22d4`, **nicht** in `dx11`). exe gesperrt `7664af5e…`; `JudgementDaten.big` neu `a0ba0181…` (55 Dateien, nur Dateien dazu: Stil-Texturen, Farbrad, `judgementoberflaeche.wnd`, `optionsmenu.wnd`, `german\generals.csf`); `EffectsHDZH` `39fb55cd…`, `ModelleHDZH` `a3bb8f02…`, `TerrainHDZH` `5c635a24…` und DLLs aus Build 47. Geprüft: Prüf-Replays 10/10 mit dem Merge, Server-Abgleich danach stable 48 / test 49, alle Manifest-Prüfsummen = Release-Ordner `D:\ZH-Messung\release-6b0ec22d4`.
- **Verteilt (2026-12-18, Haupt-PC, Nutzer „Ja, hochladen“):** Build 46 (stable) / 47 (test) = `0.1.22-10d7a0972`: **fünf neue FX** (B9 Mündungslicht, B7 Funken/Glut, B10 Querschläger, B11 Staubfahnen, B12 Krater). exe gesperrt `2ed12c9b…`; neu `JudgementDaten.big` `f3ee347b…` (mit `JudgementExplosionen.ini`) und `EffectsHDZH.big` `39fb55cd…` (Krater im Brandfleck-Atlas); `ModelleHDZH` `a3bb8f02…`, `TerrainHDZH` `5c635a24…`, DLLs byte-gleich Build 44. Geprüft: aus 8/8, Prüf-Replays 10/10 (auch mit allen Effekten), Probelauf mit dem Release-Ordner als Mod, nach dem Hochladen exe und `.big` aus Build 46 und 47 frisch geladen, Prüfsummen richtig. Logik gleich, Replays von Build 44/45 passen weiter. Release-Ordner Scratchpad `release-10d7a0972`.
- **Verteilt (2026-12-18, Haupt-PC, Nutzer „Ja, hochladen“):** Build 44 (stable) / 45 (test) = `0.1.21-2b1263116`: **Explosionslicht** (B6). Nur die exe ist neu (gesperrt `0b3ea0b7…`); alle vier `.big` und DLLs byte-gleich Build 42 (`EffectsHDZH` `0a4a0bf3…`, `JudgementDaten` `f34e8180…`, `ModelleHDZH` `a3bb8f02…`, `TerrainHDZH` `5c635a24…`; nichts unter `GameData` geändert). Geprüft: aus 8/8, Prüf-Replays 10/10, Probelauf mit dem Release-Ordner als Mod, nach dem Hochladen exe und `.big` aus Build 44 und 45 frisch geladen, Prüfsummen richtig. Replays von Build 42/43 passen weiter (Logik gleich). Release-Ordner Scratchpad `release-2b1263116`.
- **Verteilt (2026-12-18, Haupt-PC, Nutzer „Ja, hochladen“):** Build 42 (stable) / 43 (test) = `0.1.20-1b9a69c8e`: **Brandflecken HD** (B8). `EffectsHDZH.big` neu `0a4a0bf3…` (312 Dateien, nur `EXScorch01.dds` getauscht); `JudgementDaten.big` `f34e8180…` (= Repo), `ModelleHDZH.big` `a3bb8f02…`, `TerrainHDZH.big` `5c635a24…`, DLLs byte-gleich Build 40. exe gesperrt `84013cf5…`. Nach dem Hochladen exe und alle drei geänderten/geprüften `.big` aus Build 42 und 43 frisch geladen, Prüfsummen richtig. Release-Ordner Scratchpad `release-1b9a69c8e`.
- **Verteilt (2026-12-18, Haupt-PC, Nutzer „lad das was fertig ist hoch“):** Build 40 (stable) / 41 (test) = `0.1.19-950a8fad6`: dazu **USA-Bulldozer und GLA-Arbeiter in HD** (doppelte Auflösung, Arbeiter 64→256 in Spielerfarbe). `ModelleHDZH.big` neu `a3bb8f02…` (6 Dateien); `JudgementDaten.big` `f34e8180…`, `EffectsHDZH.big`/`TerrainHDZH.big`/DLLs byte-gleich Build 38. exe gesperrt `203ab4bb…`. Geprüft: ohne neue `.big` 8/8 pixelgleich mit `481ebe775`, Prüf-Replays 10/10, nah im Spiel; nach dem Hochladen exe, `JudgementDaten.big`, `ModelleHDZH.big` aus Build 40 und 41 frisch geladen, Prüfsummen richtig.
- **Verteilt (2026-12-17 nachts, Haupt-PC, Nutzer „erstmal alles so lassen und hochladen“):** Build 38 (stable) / 39 (test) = `0.1.18-481ebe775`: **weiche Schatten** (C2 Stufe 1, Schalter `ShadowMaps`, Standard an) und **HD-Bulldozer** (China). Neu: vierte Daten-`.big` **`ModelleHDZH.big`** (`c0983a5e…`); `JudgementDaten.big` `f34e8180…`, `EffectsHDZH.big`/`TerrainHDZH.big`/DLLs byte-gleich Build 36. exe gesperrt `92f572ed…`. Geprüft: Release-Ordner als Mod mit ungesperrter exe (Bulldozer-Textur kommt an), Probelauf, nach dem Hochladen exe, `JudgementDaten.big` und `ModelleHDZH.big` aus Build 38 und 39 frisch geladen, Prüfsummen richtig. Replays von Build 36/37 passen weiter (Logik gleich).
- **Verteilt (2026-12-17 spät, Haupt-PC, Nutzer „Ja, hochladen“):** Build 36 (stable) / 37 (test) = `0.1.17-9a0c8f815`: wie Build 34/35, nur **ohne die eigene MIRV-Ansage** (nur Standard-Töne beim Abschuss). `JudgementDaten.big` neu `f34e8180…` (ohne `jskyfire.wav` und Ansage-Ereignis), exe aus `9a0c8f815` (Code gleich `c717d5cd0`), `EffectsHDZH.big`/`TerrainHDZH.big`/DLLs byte-gleich. Geprüft: MIRV-Replay mit neuen Daten bis Bild 36000 pixelgleich mit den alten, Probelauf, nach dem Hochladen exe und Daten aus Build 36 und 37 frisch geladen, Prüfsummen richtig.
- **Verteilt (2026-12-17 abends, Haupt-PC, Nutzer „Ja, hochladen“):** Build 34 (stable) / 35 (test) = `0.1.16-c717d5cd0`: `dx11` mit **Licht pro Pixel** (C1 Stufe 1+2: Boden, Straßen, Einheiten, Gebäude; [[Plan/Licht-pro-Pixel]]). Nur die exe ist neu; `JudgementDaten.big` `82285f03…`, `EffectsHDZH.big` `774979bc…`, `TerrainHDZH.big` `5c635a24…` und DLLs byte-gleich Build 32 (keine Änderung unter `GameData` seit `4a8143afe`). Geprüft: Prüf-Replays 10/10 und Pixelsatz (aus 8/8, an ohne Lichter 8/8 gleich `4a8143afe`) mit ungesperrter exe desselben Commits; Probelauf; nach dem Hochladen exe und Daten aus Build 34 und 35 frisch geladen, Prüfsummen richtig, exe = gebaute gesperrte exe (`b39135a2…`). Replays von Build 32/33 passen weiter (Logik gleich).
- **Verteilt (2026-12-17, Haupt-PC, Nutzer „Ja, hochladen“, „Ja, erst übernehmen“):** Build 32 (stable) / 33 (test) = `0.1.15-4a8143afe`: `dx11` mit MIRV (sichtbare Teilung) + neuem Atomsilo, dazu `kollege/effekte-hd` `27277612c` (scharfe Modelle, Superwaffen-Gebäude HD) nach `dx11` übernommen, ohne Konflikt (`4a8143afe`). **Ohne die Fahr-KI-Vorschau** von `kollege/fahr-ki` (Build 28–31), die bleibt auf ihrem Zweig; Code sonst gleich wie Build 30 bis auf MIRV und Fahr-KI. `JudgementDaten.big` neu `82285f03…` (32 MB, Silo-Modell, Texturen, Töne), `EffectsHDZH.big`/`TerrainHDZH.big` byte-gleich Build 30. Geprüft: Prüf-Replays 10/10 (exe allein), Bild im Spiel, alle `ParticleName` vorhanden, Probelauf, nach dem Hochladen exe und Daten frisch geladen, Prüfsummen richtig. **Alte Replays passen nicht mehr** (neue Daten; Gruppenfahrten aus Build 28–31 ebenfalls nicht).
- **Verteilt (2026-12-16 nachts, Kollege):** Build 30 (stable) / 31 (test) = `0.1.14-897444278`: `kollege/fahr-ki` (Fahr-KI wie Build 28) mit `dx11` `fe96be034` zusammengeführt, ohne Konflikt: rote Leuchtspuren mit Glow, Partikel-Limit 1 Mrd., Glut an Gebäuden (D3), Panzerrauch (B5), Staub und Neigen beim Einsturz (D4). `JudgementDaten.big` neu `7587285f…` (JudgementFXList, Gebäudeschaden, SchussRauch), `EffectsHDZH.big`/`TerrainHDZH.big` wie Build 26. Geprüft: Prüf-Replays ohne Absturz, Logik-Prüfsummen gleich wie Build 28 (5 Replays mit Gruppenfahrten), Probelauf, Prüfsummen nach dem Hochladen richtig.
- **Verteilt (2026-12-16 spät, Kollege):** Build 28 (stable) / 29 (test) = `0.1.13-c890e2eda`, Zweig `kollege/fahr-ki` (gepusht) mit `dx11` `ad75689e2` zusammengeführt (glühender Boden, Linsenreflex, Brocken dabei, ohne Konflikt). Neu: **Fahr-KI als Vorschau** (Nutzer: „zeig mir das erstmal bevor wir es endgültig verabschieden“, dann „Lad alles hoch“): Wegpunkte auf befahrbarem Boden, breite Front, Sammelpunkt vor dem Ziel, gemeinsamer Angriff ([[Plan/Logik]] Abschnitt Fahr-KI). `JudgementDaten.big` neu `636b37bc…` (mit `JudgementGebaeudeschaden.ini`), `EffectsHDZH.big` `774979bc…` und `TerrainHDZH.big` wie Build 26. Geprüft: 10 Prüf-Replays ohne Absturz; 5 mit Gruppenbefehlen laufen absichtlich auseinander (Verhalten geändert), 5 synchron; zweiter Lauf CRC-gleich mit dem ersten (deterministisch); Probelauf, Prüfsummen nach dem Hochladen richtig. **Alte Replays mit Gruppenfahrten passen nicht mehr zu dieser Version.**
- **Verteilt (2026-12-16 abends, Kollege):** Build 26 (stable) / 27 (test) = `0.1.12-27277612c`: `kollege/effekte-hd` mit `dx11` `4097e9cd6` zusammengeführt (Trefferspuren dabei; Konflikt nur in `D3D11Backend.cpp`, beide Seiten behalten). Neu: scharfe Modelle (ganze Stufe), Superwaffen-Gebäude HD + kräftig überarbeitet ([[Plan/Grafik-3b]]), Glüh-/Quellgrenze, Superwaffen- und Flammenwerfer-Texturen. **Neue `EffectsHDZH.big`** (312 Dateien, 29,5 MB, SHA256 `774979bc…`, auf dem Server in 2 Stücken; enthält alle `JGSW*`/`JGFlameExplo`), `JudgementDaten.big` `bff828c9…`, `TerrainHDZH.big` und DLLs wie Build 24. Geprüft: Prüf-Replays 10/10 mit dem zusammengeführten Stand, Probelauf, nach dem Hochladen beide Builds frisch geladen, alle Prüfsummen richtig. **Haupt-PC: `kollege/effekte-hd` `27277612c` ist `dx11` + neue Commits, lässt sich vorspulen.**
- **Verteilt (2026-12-16 nachmittags, Kollege):** Build 16 (stable) / 17 (test) = `0.1.7-0b49159b7`: **Build 14 byte-gleich (exe, DLLs, `JudgementDaten.big`) + `TerrainHDZH.big`** (HD-Boden, 223 MB, SHA256 `5c635a24…`, auf dem Server in 9 Stücken), Launcher 0.0.4 von der Download-Seite. Geprüft: Engine-Stand `0b49159b7` ohne Sperre lädt die .big über `-mod` wie der Launcher (4K-Bild gleich der HD-Referenz); beide Builds frisch vom Server geladen, alle Prüfsummen richtig. Hochgeladen mit der alten `publish.mjs` des Kollegen, lokal und nur für diesen Lauf um „jede .big geht mit“ ergänzt, danach zurückgestellt (die neue ZIP fehlt beim Kollegen noch). **Launcher 0.0.5 ist nicht dabei** (Code nur beim Haupt-PC), Hitzeflimmern `c24ecd5db0` auch nicht.
- **Gebäudeschaden nur Optik (Nutzer 2026-12-16)**, Gebäude funktionieren weiter bis zum Einsturz — [[Plan/Grafik-Gesamtplan]] Teil D: **D1 Trefferspuren fertig** (`dx11` `b6cb75f80`, Risse `34ae305d4`, Nutzer: passt); D2, D3, D4 fertig (in `dx11` `fe96be034`); offen: D5 Probe Bruchstücke.
- **Verteilt (2026-12-16 nachmittags, Kollege):** Build 22/23 = `0.1.10-9eeefc9e7`: Aufgabe 44 (HD-Effekttexturen `EffectsHDZH.big`, scharfe Partikel, 11 überarbeitete Feuertexturen) auf `dx11` `f6bd15e6f`; Zweig `kollege/effekte-hd`, **vom Haupt-PC nach `dx11` vorgespult (`9eeefc9e7`, 2026-12-16), `dx11` = Build 22/23**. Hochgeladen mit Launcher-Code `b6abad0`. Nutzer will den Flammenpanzer darüber anspielen und ein Replay schicken ([[Plan/Grafik-3b]] Aufgabe 44: `EXfthrower05`, der Flammenkörper, ist noch nicht überarbeitet).
- **Verteilt (2026-12-16 nachmittags):** Build 20/21 = `0.1.9-f6bd15e6f` (weiche Partikel je Größe: Raketen-Einschläge wieder sichtbar; Hitzeflimmern mit Bildzeit; `-captureFastForward`). Davor Build 18/19 = `0.1.8-c24ecd5db` (Hitzeflimmern, HD-Boden, Launcher 0.0.5). Davor Build 16/17 vom Kollegen (`0.1.7-0b49159b7` + HD-Boden).
- **Verteilt (2026-12-16 mittags):** Build 14/15 = `0.1.6-0b49159b7` + Launcher 0.0.4 (startet nach Selbst-Update von selbst neu, [[Plan/Launcher]]). Davor Build 12 (stable) / 13 (test) = `0.1.5-0b49159b7` mit `JudgementDaten.big` (beide Kanäle frisch geladen, Start über Launcher-Weg 40 s ohne Absturz). **Offen: Regler zu zweit über Radmin testen** (auf einem PC scheiterte der Beitritt zwischen zwei Testspielen, vermutlich Firewall für die neue Test-exe; allein im Netzwerk-Spiel gemessen: Tempo 54 = 1,8-fach, auch gleich ab Start).
- **Davor verteilt (2026-12-16):** Kanal `stable` Build 10, Kanal `test` Build 11 = Version `0.1.4-8a7fc858b` (alles aus `dx11` oben), Launcher **0.0.3** (lädt eigene `.big` der Version mit `-mod <Versionsordner>`; mit einer roten Test-.big im Spiel bewiesen). Geprüft: beide Kanäle laden und Signatur, Start über den Launcher-Weg 40 s ohne Absturz. **Noch ohne `TerrainHDZH.big`** (liegt nur beim Kollegen, `D:\ZH-Messung\3b\`, SHA256 `5c635a24…`); ohne sie nimmt das Spiel die Originale verdoppelt. Davor Build 8/9 = `0.1.3-5e73b39f8` (Glühen). Wie man veröffentlicht: [[Anleitung-Veroeffentlichen]]. **LAN-Beitritt zwischen zwei PCs mit dem Launcher funktioniert** (Nutzer 2026-12-16).
- **Offen:**
  - Die neueren Schritte auf `kollege/grafik-3b` (weiche Partikel, Bodentexturen, HD-Boden mit `TerrainHDZH.big`, Druckwellen) sind noch nicht in `dx11`.
  - `kollege/spitzen` `adfd33801`: Verhalten geändert (Nutzer „1 mit 3“). **Vom Nutzer abgenommen** (2026-12-16: „funktioniert, passt so“). Vor dem Merge in `dx11`: Kollege fasst die „WIP“-Commits sauber zusammen, neue Referenz-Kennzahlen für die Prüf-Replays (altes Verhalten nur noch im Vergleichsbau mit den Schaltern auf 1); offen bleibt `messung1` mit mehr Takten über 50 ms.
  - Referenzbilder auf AMD; `messung1-neu` ohne `-ignoreReplaySyncErrors` (liegt nur beim Kollegen).
  - Kollege braucht für eigenes Hochladen ein Token mit Schreibrecht. Danach: `TerrainHDZH.big` in `build\win64\GeneralsMD\Release` legen und `release … beide` ([[Anleitung-Veroeffentlichen]]); oder er schickt die Datei dem Haupt-PC.
  - Mehrspieler „langsam, aber ohne Ruckler“ (Nutzer 2026-12-16): Ursache war die Geschwindigkeit, nicht das Netz. Das Gefecht lief mit Regler 57 (fast doppelt), Netzwerkspiele fest mit 30 (Original). Gelöst mit dem LAN-Regler (`0b49159b7`).
- **Launcher:** nur der eigene Launcher des Nutzers (Judgement-Launcher, [[Plan/Launcher]]). Der Launcher des Kollegen (`kollege/launcher`) wird nicht verwendet.
- **Alter Verteilweg:** Der Zweig `releases` hat Build 3 und 4 im Kanal `test` für den verworfenen Launcher des Kollegen; der Judgement-Launcher liest ihn nicht.
- **Alte Zweige** (löschen nur nach OK des Nutzers):
  - Ganz in `dx11` aufgegangen: `kollege/6g4`, `kollege/6g5`, `kollege/6g8`, `kollege/6g9`, `kollege/alle-karten`, `kollege/bildschirmfilter`, `kollege/texture-mapper`, `kollege/werkzeuge`, `kollege/replay-gruppe`, `kollege/dx8-loeschen`.
  - Überholt: `haupt/6g8`, `kollege/kampagnen` (`--campaign` ist in `dx11`).
  - Nicht in `dx11`, Entscheidung offen: `kollege/mip-gleichstand` (Szene `mipround`, Konflikt in `MaterialTest.cpp`), `kollege/effekt-ausloeser` (Skript `effect-triggers.py`).
- **Rechner:** Haupt-PC (AMD) Engine `C:\Users\tanki\Desktop\ZH-Engine`, Testordner `C:\Users\tanki\ZH-Engine-Test`. Kollege (NVIDIA RTX 3060) Engine `C:\Users\leonh\ZH-Engine`, Testordner `D:\ZH-Engine-Test` (Hardlinks/Junctions auf die Steam-Installation in `D:\SteamLibrary`), Messdaten `D:\ZH-Messung`.

## Etappe 1 — Fundament ✅
- [x] TheSuperHackers-Code geklont → `Desktop\ZH-Engine`, auf GitHub `Gamertake1008/ZH-Engine` (seit 2026-12-15 öffentlich)
- [x] exe bauen (Preset `win32`, VS 2022). Brauchte VS-Komponente **MFC**.
- [x] Läuft im Testordner `C:\Users\tanki\ZH-Engine-Test` (ohne GenTool), Spiel auf Englisch. Start: Desktop-Verknüpfung „ZH-Engine starten“.
- [x] Profil-Build (`win32-profile`, Tracy) + Tracy v0.13.1 in `C:\Users\tanki\Tools\Tracy`
- [x] Mess-Replay `messung1` aufgenommen

## Etappe 2 — Messen ✅
- [x] Logik aufgeschlüsselt → **Pathfinding 69 %** ([[Ist-Stand/Messungen]])

## Etappe 3 — Grafik: echtes DirectX 11 (✅ fertig 2026-12-13 bis auf die AMD-Referenzbilder, Zweig `dx11`)
Plan und Stand: [[Plan/DirectX11]]. Bis zur Abnahme bleibt `main` (D3D8) spielbar.
> **PRIO 1:** keine Abkürzungen, Zeit lassen ([[CLAUDE]]). Kein Übersetzer, nirgends ([[Entscheidungen]]).
- [x] **Vorarbeiten**
  - [x] RHI + D3D11-Gerät, Bildvergleichs-Werkzeuge (Replay-Vergleich, `materialtest`, `surfaceopstest`, `imagediff`)
  - [x] Render-Bibliothek: Vertex- und Texturformate, Textur-/Puffer-Klassen, DeviceResources, SurfaceOps (alles gegen D3D8 geprüft)
  - [x] Spielcode greift nicht mehr am Wrapper vorbei aufs D3D8-Gerät zu; Puffer/Surfaces/Texturen sind neutrale `Renderer`-Handles (Replay-geprüft)
  - [x] Prüf-Bibliothek `core_render_check`: alles, was D3D8 nachbaut, ist vom Laufzeit-Code getrennt
  - [x] Zähler `count-d3d-terms.py` (Zeilen mit D3D-Begriffen im Spielcode; am Anfang 997, jetzt 22; aktuelle Zahl in [[Plan/DirectX11]])
  - [x] Gelesen und beschrieben: Wasser, Shader-Manager, `TerrainTex` ([[Plan/Effekte]]); Entwurf Material-Shader ([[Plan/Material-Shader]])
- [x] **Weg Schritt 1:** Material-Shader `W3DMaterial.hlsl` in `core_render` gebaut, mit `materialtest` gegen echtes D3D8 geprüft
- [x] **Weg Schritt 2:** Grundbegriffe in `Renderer` angelegt und im DX8-Backend umgesetzt, soweit sie nicht an Effekten hängen ([[Plan/DirectX11]])
  - [x] Sperr-Flags, Vertex-Material, Lichter, Texture-Mapper, Farben, eigene D3DX-Mathe, Vertex-Formate
- [x] **Weg Schritt 3:** Erster Effekt Wasser (`Renderer::Draw_Water`, `DX8Effects.cpp`, pixelgleich; [[Plan/Effekte]])
- [x] **Weg Schritt 4:** Shader-Manager, `TerrainTex`, `W3DScene`, Schatten ([[Plan/Effekte]], [[Plan/Szene-und-Schatten]])
  - [x] 4a alte Grafikkarten-Fassungen gelöscht
  - [x] 4b projizierte Schichten auf Materialien
  - [x] 4c1 Gelände, 4c2 Straßen, 4c3 flaches Gelände, 4c4 `TerrainTex`
  - [x] 4d Bildschirmfilter
  - [x] 4e Kartenerkennung (Mindestanforderung Feature-Level 11_0)
  - [x] 4f Totes gelöscht
  - [x] 4g Szenen-Durchgänge
  - [x] 4h Umrisse hinter Gebäuden
  - [x] 4i Volumen-Schatten
  - [x] 4j Textur-Schatten (danach Absturz-Reparatur großer Textur-Schatten)
- [x] **Weg Schritt 5:** Spielcode Datei für Datei umstellen, jeweils Replay-pixelgleich. Zähler „Ziel“ 22 (nur noch Bezier, seit Schritt 9 0), `DX8Wrapper`-Zeilen 0 (fertig 2026-12-08).
  - [x] Kleine Dateien: `W3DStatusCircle`, `W3DSnow`, `W3DSmudge`, `W3DTreeBuffer`, `W3DTerrainParticles`
  - [x] `shader.cpp`, `texturefilter`, `formconv`, `dx8renderer`, `sortingrenderer`, kleine Reste (`camera`, `render2dsentence`, `W3DScreenshot`, `rddesc.h`), Farbmaske im Gelände
  - [x] Drahtgitter in `HeightMap` (`Renderer::Begin/End_Wireframe_Terrain`, Engine `41d17a78f`)
  - [x] Die 52 `DX8Wrapper`-Aufrufe in `W3DDisplay` waren toter `EXTENDED_STATS`-Code, gelöscht (Engine `4a2c44471`)
  - [x] Die übrigen 14 `DX8Wrapper`-Zeilen (neue `Renderer`-Funktionen, tote DX8-Bildstatistik gelöscht; Engine `aecb86c3a`)
  - [x] Unnötige Einbindungen von `dx8wrapper.h`/D3D8 entfernt (38 → 2, übrig Bezier; Engine `aecb86c3a`)
- [x] **Zwischenschritt:** Textur-Schatten reparieren (Engine `47cd3c4fd`, [[Plan/Szene-und-Schatten]]). Prüfstellen a–e geprüft, Lage überall richtig. Offene Kleinigkeiten in [[Offene-Fragen]].
- [x] **Weg Schritt 6:** Natives `D3D11Backend.cpp` ([[Plan/DirectX11]])
  - [x] 6a Einbindungen
  - [x] 6b vorkompilierte Kopfdatei
  - [x] 6c Bau aufteilen (`z_ww3d2_dx8`)
  - [x] 6d Gerüst, zweite exe `generalszh-dx11.exe`
  - [x] 6e Ressourcen
  - [x] 6f Materialien (Menü pixelgleich, Modelle bis auf Rundung gleich, Glättung, Mauszeiger, Gamma)
  - [x] 6g Effekte mit eigenen Shadern, 9 Teilschritte (fertig 2026-12-10):
    - [x] 6g1 Gelände (Engine `ca9d5cb3b`)
    - [x] 6g2 Straßen, Drei-Wege-Kacheln, Brandflecken (Engine `b857c92ca`)
    - [x] 6g3 Nebel-Durchgang und Schichten (Shroud, Uferwellen, Wolken, Überblend-Maske; Engine `d6dedd2a4`)
    - [x] 6g4 Bäume (Kollege, Engine `8df245fa9`; Alpha-Test jetzt 8 Bit wie D3D8)
    - [x] 6g5 Wasser mit Rand-Alpha (Kollege, Engine `9f7009298`)
    - [x] 6g6 Stencil: Umrisse, Volumen-Schatten, Schatten-Füllung, Textur-Schatten, Bildschirm-Rechtecke (Engine `2fd582680`)
    - [x] 6g7 Punkt-Sprites/Schnee, Smudges, Graustufen, Blenden, Gelände-Partikel (Engine `1b080a7db`; Alpha-Test je Grafikkarte `d7fb67962`)
    - [x] 6g8 Bildschirmfilter, Szenen-Durchgänge, Drahtgitter, Profiler-Bilder (Haupt-PC halb, fertig vom Kollegen, Engine `f103398c0`)
    - [x] 6g9 flaches Gelände (Kollege, Engine `ccb733dfe`)
- [x] **Weg Schritt 7:** DX8-exe gegen DX11-exe pixelgleich, automatisch per Skript (`all-maps.py`, `s7-parallel.py`, `s7-stabil.py`) — **auf AMD und NVIDIA fertig** (NVIDIA: Kollege, Reste vom Nutzer 2026-12-12 hingenommen; AMD: Haupt-PC 2026-12-11, Engine `6137b73c0`): 10 Prüf-Replays, 62 Mehrspielerkarten, 85 Kampagnenkarten, Hauptmenü mit Kulisse; behoben: Absturz tournament-city (`3d491661e`), NaN-Texturkoordinaten thefrontline (`4513dc8ac`), ZBIAS-Steigung (Uferwellen md_gla03, `6137b73c0`). Bekannte Reste: Kantenpixel, Wasser-Glitzer (Mip POINT). Baum-Zeitrauschen in DX11 behoben (`b29f462a9`). Haken erst nach NVIDIA (Kollege Aufgaben 40–41, [[Plan/DirectX11]] Weg Schritt 7 „Stand“)
  - [x] AMD: Prüf-Replays, 62 Mehrspielerkarten, 85 Kampagnenkarten, Hauptmenü mit Kulisse (Haupt-PC 2026-12-11)
  - [x] ZBIAS und Alpha einer fehlenden Textur je Grafikkarte (Haupt-PC, Engine `39e6b5bc4`; auf AMD byte-gleich, NVIDIA-Gegenprobe Kollege Aufgabe 40)
  - [x] Baum-Zeitrauschen DX11 (Haupt-PC, Engine `b29f462a9`: Bäume schreiben die Tiefe im Pixel-Shader; AMD gla08 12/12, 62 Karten 797/797)
  - [x] NVIDIA Aufgaben 37–39 (Schritt 7 mit `6137b73c0`, Zeitrauschen gemessen, Mip-Rundung gleich)
  - [x] NVIDIA: Gegenprobe `39e6b5bc4` und `b29f462a9` (Kollege, Aufgaben 40 und 41; Baum-Zeitrauschen bleibt auf NVIDIA, vom Nutzer 2026-12-12 hingenommen)
- [x] **Weg Schritt 8:** WorldBuilder (Zero Hour) auf DX11 — **auf AMD und NVIDIA fertig** (Haupt-PC 2026-12-11, Engine `794557086`, [[Plan/DirectX11]] Weg Schritt 8). Haken nach NVIDIA (Kollege Aufgabe 42)
  - [x] WorldBuilder ohne D3D8: Füllart/Culling/Licht über `Renderer`, Vorschau über `Read_Render_Target_Rect`, Beschriftungen/Rahmen/Lineal mit dem 2D-Zeichner ins Bild (Zähler „Editoren“ 22 → 0)
  - [x] Zwei exe `WorldBuilderZH.exe` und `WorldBuilderZH-dx11.exe`; auf AMD gleiches Bild (bis auf den laufenden Fluss), Vorschau byte-gleich
  - [x] Behoben: Kasten hinter den Beschriftungen in DX8 (Fluss ließ `ALPHAOP ADD` liegen) und verschobene Beschriftungen nach Größenänderung
  - [x] Prüflücke „doppeltes Multiplizieren“ (Platzier-Objekt) geschlossen
  - [x] NVIDIA (Kollege, Aufgabe 42: DX8 gegen DX11 nur ±1–2 im Gelände, Werkzeuge ohne Zusatz)
- [ ] **Weg Schritt 9:** Checkpunkt vor dem Löschen ([[Plan/DirectX11]])
  - [x] Prüflücken auf AMD geschlossen (Haupt-PC 2026-12-11 nachts, [[Plan/DirectX11]] Punkt 9): alle 17 seltenen Texture-Mapper, Abziehbilder, WorldBuilder-Ufer, Bildschirmfilter mit Glättung, BumpEnv (unerreichbar). Fund behoben: zwei Grid-WS-Mapper stürzten ab (Engine `155927508`)
  - [x] Kantenglättung in Replays: auf NVIDIA eingegrenzt (Auflösen im NVIDIA-D3D8-Treiber, vor allem 2D-Linien der Bauleiste), vom Nutzer 2026-12-12 hingenommen
  - [x] Retail-Schalter umgelegt (2026-12-11, Engine `823bf63ae`, [[Plan/Retail-Schalter]]): Bezier ohne D3DX, Zähler „Ziel“ 0, Logik in zwei Läufen und DX8/DX11 gleich (11 Prüf-Replays)
  - [x] Replay-Fehler mit Retail aus behoben (Kollege 2026-12-12, `kollege/replay-gruppe` `8ae035f9b`): die Vergeltungs-Nachricht in Frame 0 verschob die KI-Gruppen-Nummern, neu aufgenommene Replays liefen ab Frame 0 nicht
  - [x] Neues Mess-Replay `messung1-neu` (Nutzer 2026-12-12, 34 min, ohne Mismatch in DX8 und DX11)
  - [x] Referenzbilder mit der DX8-exe auf NVIDIA (Kollege 2026-12-12: 15 Bilder, jede Seite gegen sich 0, DX8 gegen DX11 nur ±1 bis auf 15 Einzelpixel); AMD mit demselben Replay beim Haupt-PC
- [x] **Weg Schritt 10:** D3D8/D3DX8 komplett gelöscht (Kollege 2026-12-13, Engine `dx11` `9768fd094`, Nutzer-Go): `generalszh.exe` ist die DX11-exe, Werkzeuge auf DX11, DX8-Referenz eingefroren (exe + Bilder je Karte), Bild der neuen exe gleich der DX11-exe davor ([[Plan/DirectX11]] Weg Schritt 10). Offen nur: AMD-Referenzbilder (Haupt-PC)
- **Messungen des Kollegen für DirectX 11** (Ergebnisse in [[Plan/DirectX11]] und [[Replays/Liste]]):
  - [x] B12 D3D8-Antworten auf NVIDIA (NVIDIA lädt DXT1 als DXT2)
  - [x] B13 Erster Start der DX11-exe auf NVIDIA (kein Absturz, Menü ohne Kulisse gleich DX8; mit Kulisse schien das Menü in DX11 zu fehlen: es wartet auf eine Mausbewegung, siehe B21)
  - [x] B14 Vergleichs-Werkzeug `dx8-dx11-compare.ps1` (seit 2026-12-10 auf `dx11` `3776434f1`, erstmals mit DX11-exe gelaufen)
  - [x] B15 Test-Patches für Prüflücken (BumpEnv offen)
  - [x] B16 Kampagnen-Ausreißer (Wanduhr beim Laden)
  - [x] B17 Zeit je Logik-Tick der 8-Spieler-Replays
  - [x] B18 Welche Effekte zeigen die Prüf-Replays (Zählung je Frame; [[Replays/Liste]], 6g)
  - [x] B19 Fehlende Prüfstellen für 6g: alle fehlenden Effekte im Gefecht nicht erreichbar, Begründung in [[Replays/Liste]]
  - [x] B20 Trilinear auf NVIDIA: D3D8 = D3D11-Hardware, 0 Pixel; der Shader-Ausgleich weicht dort um ±1 ab (1,75 %), Entscheidung beim Nutzer ([[Plan/DirectX11]], Prüflücken)
  - [x] B21 Menü mit Kulisse wieder prüfen (2026-12-11: kein Fehler; das Menü wartet mit Kulisse in DX8 und DX11 auf eine Mausbewegung, dann gleich, kein `missing:`)
  - [x] Kollege baute mit: 6g4 Bäume, 6g5 Wasser, Szene `sixteenbit`, Werkzeug für Schritt 7 (Aufgaben 25–29)
  - [x] Aufgabe 35 ZBIAS auf NVIDIA: 1 Einheit + ZBIAS/4 × Steigung (AMD anders); fehlende Textur liest dort Alpha 1 (AMD 0)
  - [x] Aufgabe 36 Drahtgitter: Paare sind Linien-Rasterung bei Gleichstand, nicht ZBIAS (nur Debug-Taste)
  - [x] Aufgaben 37–39: Schritt 7 auf NVIDIA mit zwei Läufen je exe, Baum-Zeitrauschen gla08, Wasser-Glitzer
  - [x] Aufgaben 40–43: Gegenproben auf NVIDIA, WorldBuilder, Retail aus auf NVIDIA ([[Plan/DirectX11]], [[Plan/Retail-Schalter]])

## Etappe 3b — Sichtbare Grafik-Verbesserungen (vorgezogen)
Teilschritte und Stand: [[Plan/Grafik-3b]] (Kollege, ab 2026-12-15).
Nutzer 2026-12-08: „Ja, vorziehen“ ([[Entscheidungen]]). Erst wenn Etappe 3 ganz fertig ist: Ab hier ändert sich das Bild absichtlich, gegen das Original wird nicht mehr verglichen. Jede Verbesserung bleibt abschaltbar, und mit allem aus muss das Bild weiter gleich DX11-Stand sein.
- [ ] Erstes Ziel: Kantenglättung und anisotrope Filterung gut sichtbar und als Standard (beide gibt es schon in `Options.ini`; Kantenglättung wirkt, wenn sie in der Instanz-Datei steht, siehe Prüflücke in [[Plan/DirectX11]]). Die DX11-exe kann Kantenglättung schon (6f); mit DX11 können später auch die Bildschirmfilter mit Kantenglättung laufen.
- [ ] **Grafik-Optionsmenü wie in AAA-Spielen** (Nutzerwunsch 2026-12-04, nur das Menü). Umsetzung direkt nach DirectX 11.
  - Eigenes `.wnd`-Layout mit Reitern (Anzeige / Grafik / Effekte) und Schiebereglern.
  - Neue Einstellungen: Kantenglättung in Stufen, anisotrope Filterung, Schattenqualität, VSync, Bildrate (das Limit ist schon frei: `kollege/fps-kamera`, Etappe 6), Render-Skalierung, Wasserspiegelung, Sichtweite, Partikelqualität.
  - Die bestehenden Einzelschalter (Schatten 2D/3D, Wolken, Lichtkarte, weiches Wasser, Hitze, Verdeckung, Bäume, Partikel, Texturen) werden übernommen.
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)
  - [ ] **Funken (B7) unbedingt sparsamer machen** (Nutzerwunsch 2026-12-18): Die neuen Funken und die Glut (B7, in `dx11` `10d7a0972`, verteilt ab Build 46/47) müssen unbedingt Leistung sparen. Erst messen, mit Frametime vorher/nachher auf demselben Replay mit vielen Treffern und Explosionen. Dann gezielt kürzen: weniger Partikel je Treffer, kürzere Lebensdauer, Obergrenze gleichzeitig sichtbarer Funken, Abstufung nach Partikelqualität und Entfernung zur Kamera. Nur Darstellung, Prüf-Replays bleiben 10/10.
    - Mitverdächtig: das Partikel-Limit von 1 Milliarde (`d99f75251`). Seitdem gibt es praktisch keine Obergrenze mehr, und die neuen Funken, Staubfahnen und Querschläger können sich in großen Schlachten unbegrenzt stapeln. Bei der Messung die Partikelzahl mit aufschreiben. Statt einer Milliarde eine echte Obergrenze über 5000 (gemessen ~4934 in einer großen Schlacht) nach Partikelqualität. Funken/Glut bekommen eine niedrige Priorität (`Priority` im Partikelsystem), damit bei vollem Limit zuerst sie wegfallen und nie Flammenwände, Mündungsfeuer oder Raketenschweife.
  - [ ] **Schuss-Rauch** (Nutzerwunsch 2026-12-15): Waffen hinterlassen beim Schießen sichtbaren Rauch (Mündung, Panzer- und Artillerie-Abschuss). Nur Darstellung über Partikel auf der Client-Seite, die Spiellogik bleibt unberührt (Prüf-Replays ohne Mismatch), abschaltbar über die Partikelqualität. Selbst gebaut, nichts aus Contra übernommen. Noch nicht zerlegt: zuerst nachsehen, welche Waffen heute schon `FireFX`/`FireOCL` mit Rauch haben.
- [ ] **Gesamtplan Texturen/Grafik** (Nutzer 2026-12-16, Entwurf vom Kollegen, noch nicht abgestimmt): [[Plan/Grafik-Gesamtplan]]
  - Schon fertig (Zweig `kollege/grafik-3b`): [x] Glühen · [x] weiche Partikel · [x] anisotrope Filterung als Standard · [x] Bodenabwandlung · [x] HD-Boden (`TerrainHDZH.big`) · [x] Druckwellen
  - [ ] 1. Effekttexturen HD (81 Partikeltexturen, zuerst die 12 häufigsten) — offen, braucht ein Hochskalier-Werkzeug (Download nur mit OK); Hitzeflimmern fertig (`c24ecd5db`), Schuss-Rauch fertig (`0b49159b7`)
  - [ ] 2. Licht pro Pixel, danach Licht von Explosionen (65 LightPulse-Auslöser)
  - [ ] 3. Modelltexturen HD (6770 Texturen, zuerst Gebäude der Fraktionen, dann Fahrzeuge), eigene `.big`
  - [ ] 4. Weiche Schatten (Schattenkarten), Umgebungsverdeckung, Farbgebung
  - [ ] 5. Normal-, Glanz- und Leucht-Karten für Gebäude und Fahrzeuge
  - [ ] 6. Wasser, Oberfläche (UI) in HD, Grafikmenü
  - [ ] 7. Modelle überarbeiten, nur gezielt nach Absprache

## Etappe 3c — Leistung (Nutzerwunsch 2026-12-18)
Die Engine ist von 2003: fast alles läuft auf einem Kern, gezeichnet wird Stück für Stück. Regeln: erst messen, jede Änderung mit Zahlen vorher und nachher (Bildzeit, Logik-Tick, Ladezeit) auf demselben Replay; Prüf-Replays 10/10; Grafikänderungen bleiben abschaltbar.
- [ ] **0. Messen zuerst:** Profiler (zum Beispiel Tracy, Download nur mit OK) einbauen, nur als Messschalter. Großes Schlacht-Replay durchmessen. Ergebnis: wie viel Zeit Logik, Wegsuche, Partikel, Zeichnen und Schatten je Bild brauchen. Erst danach die Reihenfolge der Punkte unten festlegen und hier eintragen.
- Nur Grafik (Logik unberührt):
  - [ ] 1. Partikel auf der Grafikkarte (Compute-Shader in DX11): Bewegung und Zeichnen der Partikel dort, damit auch zehntausende fast nichts kosten. Hängt mit dem Funken-Punkt und dem Partikel-Limit in Etappe 3b zusammen.
  - [ ] 2. Instanzen für Modelle: gleiche Einheiten, Bäume und Gebäudeteile in einem Rutsch zeichnen (für Punkt-Partikel schon gemacht, 6g7).
  - [ ] 3. Animationen (Skinning) auf der Grafikkarte.
  - [ ] 4. Verdecktes und Fernes weglassen (Verdeckungsprüfung, weniger Detail in der Ferne).
  - [ ] 5. Schatten von Unbewegtem zwischenspeichern statt jedes Bild neu.
- Großer Gewinn, aber heikel wegen der Logik (Determinismus):
  - [ ] 6. Grafik auf eigenem Thread = **L5** in [[Plan/Logik]] (Bildrate ist schon frei, `-noFPSLimit`; Vorschlag dort: erst L5a Einheiten weich zwischen den Takten, L5b Thread erst danach).
  - [ ] 7. Mehrkern in der Logik: **L4** Partition-Update ([[Plan/Logik]], ~4 %).
  - [ ] 8. 64 Bit fertig machen (Etappe 4, Kollege).
- Ladezeiten:
  - [ ] 9. `.big` und Texturen parallel laden, Texturen in moderne komprimierte Formate (BC7), Shader und Modelle zwischenspeichern.

## Etappe 4 — 64 Bit
**Vorarbeit macht der Kollege** auf `kollege/x64`, parallel zu DirectX 11 (Nutzer 2026-12-08): erst Ton (Ersatz für Miles), dann Videos (FFmpeg), Code 64-Bit-fest, x64-Build vorbereiten. Die 64-Bit-exe selbst erst nach Etappe 3.
Plan: [[Plan/64-Bit]]. Braucht Etappe 3 fertig + Ersatz für Miles (Audio) und Bink (Video).
- [x] 1. Messen (Basis `messung1`)
- [x] 2. Grafik auf DirectX 11 (Etappe 3, zwingend: kein 64-Bit-D3D8; seit 2026-12-13 gibt es kein D3D8 mehr)
- [x] 3. Ton und Video ersetzen (Kollege, `kollege/x64`)
  - [x] A1 Bestandsaufnahme (Ton, Video, 64-Bit-Hindernisse)
  - [x] Tonbibliothek gewählt: OpenAL Soft (Nutzer)
  - [x] OpenAL-Tongerät hinter Build-Schalter, geprüft
  - [x] FFmpeg-Videos hinter Build-Schalter, Ton über OpenAL
  - [x] A2 Hauptmenü mit FFmpeg wiederholbar
  - [x] A3 OpenAL mit hörbarem Ton (kein Mismatch; die anderen `isCurrentlyPlaying`-Antworten kamen von 11 gleichzeitigen Spielen, einzeln gleich wie Miles; Aufgabe 22)
  - [x] A4 OpenAL im Alltag: Alt+Tab und Gerätewechsel in Ordnung, Replay ohne Mismatch (Gefecht kürzer als 1 Stunde, vom Nutzer so festgelegt; Aufgabe 23)
- [x] 4. Code 64-Bit-fest, x64-Build (Kollege 2026-12-14, `kollege/x64` `dc8252f6f`; offen: Spielen unter x64 durch den Nutzer, Merge nach `dx11` nach Entscheidung des Nutzers)
  - [x] A5 FPU-Studie (Abweichung allein durch `Inv_Sqrt_Legacy`, bitgleicher Nachbau; offen nur die x64-C-Laufzeit)
  - [x] x64-C-Laufzeit (Aufgabe 33, Kollege, in `dx11` `ddf189767`): `float`-Mathe in der x86-Form, bitgleich bis auf `atan2` (1 in ~1 Mrd.). Entschieden 2026-12-10: jetzt so lassen, mit `RETAIL_COMPATIBLE_GAME=OFF` GameMath für die ganze Logik-Mathe; GameMath-`float`-Funktionen x86/x64 über alle Eingaben bitgleich geprüft ([[Plan/64-Bit]])
  - [x] A6 x64-Presets, erster x64-Bau mit Fehlerliste
  - [x] A7 Drittbibliotheken für x64
  - [x] A8 Zeiger in `int`/`long`/`DWORD` außerhalb von Grafik und Logik
  - [x] A9 `GetWindowLong`/`SetWindowLong` auf `…Ptr`
  - [x] A10 `__asm` außerhalb von Grafik und Logik ersetzt
  - [x] A11 Dateiformate unter 32 und 64 Bit
  - [x] Logik und Mathe: `Inv_Sqrt_Legacy`/`Float_To_Long` ohne x87, CRC- und Spielstand-Stellen, `static_assert` (Haupt-PC 2026-12-10, in `dx11` `5237ce110`, 10 Replays ohne Mismatch, auch mit den x64-Zweigen)
  - [x] Spielstände: Laden wendet nichts doppelt an, Laden + Speichern ist im Logik-Teil byte-gleich (Haupt-PC 2026-12-10, `dx11` `041e00c16`, [[Plan/64-Bit]])
  - [x] Spielstand aus dem Replay gegen den ersten geladenen: 9 weitere Lade-Fehler behoben, Logik-Teil byte-gleich (Haupt-PC 2026-12-10, `dx11` `ef6478b99`, [[Plan/64-Bit]])
  - [x] Laden + Speichern in allen Blöcken gleich (Zeichen-ID-Zähler, Geisterobjekte; nur Darstellung, Haupt-PC 2026-12-10, `dx11` `e7803d15e`)
  - [x] Darstellung im Spielstand aus dem Replay gleich dem geladenen (Superwaffen-Anzeige, Baumdrehung, Versorgungslager, Übergangs-Animation, Drawable-Reihenfolge; Haupt-PC 2026-12-10, `dx11` `1301af770`)
  - [x] Zeiger, `__asm` und Dateiformate in der Grafik (Kollege 2026-12-14, `kollege/x64` `dc8252f6f`): DDS-Dateikopf war auf x64 4 Byte zu groß (alle 3D-Texturen fehlten), behoben; `__asm` nur in WWMath mit C-Ersatz; keine abgeschnittenen Zeiger in der Grafik; Werkzeuge GUIEdit/W3DView/WorldBuilder bauen und starten unter x64. **Bild x64 = x86 pixelgleich (70 Bildstellen)**
  - [x] x64-exe bauen und starten (Kollege 2026-12-12, `kollege/x64` `3af269c5f`): 0 Fehler, alle 10 Prüf-Replays mit denselben Prüfsummen wie x86 und AMD, Absturz beim Beenden behoben; Bild x64 = x86 seit 2026-12-14 (DDS-Fix); Spielen mit Grafik unter x64 noch offen (Nutzer)
- [ ] 5. Prüfen, was GeneralsX schon gelöst hat, bevor wir es selbst bauen — Hinweis: Code von GeneralsX wird nach Sperrregel nicht übernommen, höchstens Ideen ansehen

## Etappe 5 — Logik
Plan: [[Plan/Logik]] (Kollege 2026-12-14, gemessen mit `messung1-neu`: Wegfindung 66 % der Logik und 96 % der Ruckler; eine einzelne Suche bis 592 ms). Schritte: L1 eine Suche schneller → L2 Suchzustand lösen → L3 Pfadsuchen auf mehrere Kerne → L4 Partition parallel → L5 Logik/Bild entkoppeln.
- [ ] Pathfinding beschleunigen (die schnellere Wegfindung der Basis ist seit dem Retail-Schalter an, Engine `823bf63ae`; zuerst mit neuem `messung1` nachmessen, dann eigene Algorithmen)
  - [x] L0 Messen mit `messung1-neu`: Wegfindung 66 % der Logik, 96 % der Ruckler
  - [ ] L1 eine Suche schneller: 2 Teile fertig (Open-List-Index, Bewegungs-Zwischenspeicher; `kollege/logik-1`), messung1-neu x64 564 s → 428 s, Ticks über 250 ms 19 → 1. **Rest bewusst ans Ende** (Nutzer 2026-12-14)
  - [x] L2 Suchzustand aus dem Gitter lösen: L2a–L2e fertig und bitgleich (`kollege/logik-2` `c367a51ab`); Zellinfo-Überlagerung je Suche hinter Bauschalter (kostet sonst ~10 %), für L3
- [x] L3 gemessen (Kollege 2026-12-14): Pfadsuchen über mehrere Kerne bringen nur 1,01× (schwere Frames haben genau eine große Suche). Stattdessen die große Suche bitgleich beschleunigt, auf einem Kern: L3c/L3d (`kollege/logik-3`), messung1-neu −22 % ([[Plan/Logik]])
  - [x] L4 Partition-Update parallel gemessen: höchstens 0,5 % → nicht gebaut
  - [ ] Gegnersuche (`getClosestObjects`, 12 %) bitgleich beschleunigen (Kollege, läuft): G2 leere Zellen überspringen `d9023187a`, ~2–3 %
  - Mehrkern bleibt offen: L5 (Grafik eigener Kern) oder Vorausrechnen über Frames (nicht gemessen)
  - [ ] **L5-Vorstufe: Logik-Spitzen senken** (Kollege, `kollege/spitzen`; Verhalten geändert, Nutzer-Entscheidung 2026-12-15 „1 mit 3 kombinieren“): festgefahrene Einheiten lassen nach Fehlversuchen nach, Zell-Vorrat je Karte mit Grenze 30.000 je Suche, Ersatzweg aus der ersten Suche; Commits noch „WIP“, vor dem Merge zusammenfassen. messung1-neu: Sekunden mit Ruckler 52 % → 11 %. Offen: messung1 schwere Takte, Abnahme im Spiel durch den Nutzer ([[Plan/Logik]])
- [ ] Spielstand-Format erweitern, wenn die Retail-Kompatibilität fällt: Logik-Zufall und `m_frameObjectsChangedTriggerAreas` mitspeichern, damit ein geladenes Spiel genau wie das Original weiterläuft ([[Plan/64-Bit]], „Spielstand aus dem Replay“; Patch und Weiterlauf-Test geparkt, geladenes Spiel weicht schon nach 1 Frame ab)
- [ ] Logik/Render-Entkopplung: L5a Einheiten weich zwischen den Logik-Takten ([[Plan/Logik]]); das FPS-Limit selbst ist schon frei (`kollege/fps-kamera`, die Einheiten bewegen sich aber weiter in 30er-Schritten)
- [ ] Mismatch-Ursachen fixen

## Etappe 6 — Launcher & Netzwerk
Plan: [[Plan/Launcher]]. **Launcher ist nur der eigene Judgement-Launcher des Nutzers** (`C:\Users\tanki\Desktop\judgement-launcher`, Tauri 2 + React; Nutzer 2026-12-15: „wir benutzen nur den, kein anderen“). Seit 2026-12-15 eingebunden (lokales Git, `0672e15`).
- [x] Launcher: Spiel finden, eigener Spielordner, Dateien prüfen, Spiel starten, Updates, Einstellungen, Netzwerk-Spiele (JL0–JL5, [[Plan/Launcher]])
- [ ] Launcher JL6: erste echte Version signiert veröffentlichen und an Tester (braucht OK des Nutzers)
- [ ] Spielseitig: `-fps`/`-noFPSLimit` wirken nur im Debug-Build, aus `RTS_DEBUG` holen
- [x] Download-Server bei Cloudflare, nur der Judgement-Launcher wird bedient, Spiel startet nur über ihn (2026-12-15, [[Plan/Launcher]])
- [ ] **Online-Spiel ohne VPN** (Idee 2026-12-15, Nutzerfrage „kostenfreie Möglichkeiten“): Lobby als Cloudflare-Worker + Durable Object (gratis, kein UDP), Weiterleitung (UDP-Relay) auf Oracle Cloud Always Free; spielseitig den toten GameSpy-Weg ersetzen. Bis dahin Radmin VPN (Netze bis 150 Leute).
- [ ] **Nachjoinen in freie Plätze** (Idee 2026-12-15, Nutzer: „Spiel kurz pausiert, er lädt die Dateien runter und ist drin“): Gastgeber pausiert alle, schickt Spielstand in Takt N (Speichern ist im Logik-Teil byte-gleich geprüft), Neuer lädt und alle laufen ab N gemeinsam weiter. Offen und schwer: Spielerliste und Netz-Plätze stehen ab Spielstart fest (neuer Spieler, Startposition, Startgebäude nachträglich anlegen), Mehrspieler-Pause und Speichern im Netzspiel gibt es im Original nicht. Erster Schritt erst nach dem Online-Weg: messen, ob Speichern in Takt N + Laden + Weiterspielen dieselben Prüfsummen gibt wie ungestörtes Weiterspielen. Danach Wiedereinstieg nach Abbruch, dann Nachjoinen.
  - **Ablauf aus Sicht des Spielers (Nutzer 2026-12-15):** Vor dem Beitreten wählt der Neue seinen General und seine Farbe; angeboten werden nur Farben, die in der Partie noch frei sind. Danach bekommt **nur der Gastgeber** im laufenden Spiel eine Anfrage und muss den Beitritt erst annehmen (Nutzer: „Nur der Gastgeber“); erst dann pausiert das Spiel und der Spielstand wird übertragen. Ohne Annahme läuft die Partie normal weiter.
- [ ] Spielseitig, gebaut vom Kollegen, noch nicht in `dx11` (Abschnitt „Wer arbeitet gerade woran“):
  - [x] Gleiche Version im LAN: Beitritt prüft exe- und INI-Prüfsumme (`kollege/lan-version`; offen: Test über zwei PCs mit Radmin)
  - [x] Beitritt per Kommandozeile `-joinLAN <IP>` (`kollege/joinlan`)
  - [ ] Bildrate frei und Regler Kamerahöhe (`kollege/fps-kamera`; offen: Logik-Kennzahlen gleich beweisen)
Für das Netzwerk gilt: noch nicht in Teilschritte zerlegt. Das passiert, wenn es dran ist (vorher messen).
- [ ] Netzcode für Radmin/Hamachi optimieren
- [ ] Online-Lobby, wenn kostenlos machbar
- [ ] **Mehr als 8 Spieler** (Nutzerwunsch 2026-12-04). Dafür muss erweitert werden:
  - `MAX_SLOTS` = 8 im Netzcode (Verbindungen, Frame-Daten, Lobby-Format)
  - die festen Spielerplätze (`MAX_PLAYER_COUNT` = 16, davon Neutral/Zivil fest vergeben)
  - Lobby- und Menü-Slots
  - Replay- und Spielstand-Format
  - Karten mit mehr als 8 Startpositionen
  Kompatibilität mit dem Original ist egal: Alle spielen über unseren Launcher mit unseren Dateien. Wegen der Einheitenzahl erst nach 64 Bit und der Logik-Etappe.

## Etappe 7 — Inhalt
Noch nicht in Teilschritte zerlegt: Das passiert, wenn die Etappe dran ist (vorher messen). Bis dahin sind die Punkte unten die Schritte.
- [ ] Balance / neue Inhalte nach Wunsch der Community
