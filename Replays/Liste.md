# Replays für die Prüflücken

> **Seit 2026-12-11 (Engine `823bf63ae`, Retail-Kompatibilität aus) spielen alle diese Replays mit der neuen exe eine andere Partie:** Mismatch ab der ersten Prüfsumme, und ein Mismatch hält das Spiel an. Abspielen nur mit `-ignoreReplaySyncErrors` (Vergleichsskript: `-ExtraArgs`). Für Bildvergleiche taugen sie weiter, die beschriebenen Szenen (EMP-Treffer, späte Bilder) stimmen aber nicht mehr sicher. Neue Replays spielt der Nutzer.

Aufgenommen mit der selbst gebauten `generalszh.exe` vom Zweig `dx11` (Commit steht je Zeile dabei). Jedes Replay ist mit derselben exe bis zum Ende abgelaufen, ohne Meldung über eine Abweichung (`generalszh.exe -headless -replay <name>.rep`, Exitcode 0). Wozu: [[Plan/DirectX11]], „Bekannte Prüflücken“. Zum Abspielen die Datei in den Replay-Ordner der Nutzerdaten kopieren (`-replay` sucht nur dort, Unterordner gehen: `-replay pruefluecken\lights-out.rep`).

| Datei | Karte | exe (Commit) | Länge (Frames) | Was zu sehen ist |
|---|---|---|---|---|
| `lights-out.rep` | Lights Out | `bddba6f8` | 6.400 (3:33) | Nacht, fallender Schnee in jedem Bild, Schnee-Modelle, Scheinwerfer; 1 Spieler gegen 3 KI (leicht) |
| `bitter-winter.rep` | Bitter Winter | `bddba6f8` | 2.103 (1:10) | Fallender Schnee bei Tag in jedem Bild, Schnee-Modelle, Kartenrand (Frame 900); 1 gegen 1 KI (schwer) |
| `winding-river.rep` | Winding River | `bddba6f8` | 2.584 (1:26) | Fluss in jedem Bild, Regen (Striche über dem Wasser), Brücke (Frame 900); 1 gegen 1 KI (schwer) |
| `tournament-city.rep` | Tournament City | `bddba6f8` | 18.042 (10:01) | Nacht, viele Einheiten und Fraktionen, Explosionen, Laser, Partikelkanone; 1 Spieler gegen 5 KI (schwer). Die Kamera bleibt in der Nähe der eigenen Basis: **kein Fluss im Bild** (Fluss: Winding River) |
| `emp-patriot.rep` | Tournament Desert | `bddba6f8` | 12.732 (7:04) | EMP-Kugeln (Texture-Mapper **Grid**, Modell `EXEMPSPHERE`) bei jedem Treffer der EMP-Patriot-Batterien; Superwaffen-General gegen 1 KI China (schwer). Aufgenommen 2026-12-07 vom Nutzer für die Prüflücke „Texture-Mapper“ |
| `blitze.rep` | Rocky Rampage | `4c12252f` | 8.041 (4:28) | Blitze des Kartenskripts `Rain / Lightning` (Addieren-Blende in `W3DStatusCircle`), Regen; Spieler mit einer China-Fraktion (Fraktion 8 im Replay-Kopf) gegen 3 KI (schwer). Aufgenommen 2026-12-07 vom Nutzer für die Prüflücke „Skript-Blenden“ (Aufgabe 3) |

## Frames für den Bildvergleich
Ausgesucht 2026-12-07 aus Bildern alle 300 Frames. Jede Liste wurde zweimal mit derselben exe aufgenommen und mit `imagediff --tolerance 0 --max-bad-percent 0` verglichen: alle 37 Bilder pixelgleich (0 abweichende Pixel). Bildgröße 1280 × 720.

| Datei | Frames (`-captureFrames`) | Beispielbild |
|---|---|---|
| `lights-out.rep` | `300,2100,2400,4200,5400,5700,6000` | ![[lights-out-frame2400.jpg]] |
| `bitter-winter.rep` | `300,900,1200,1800,2100` | ![[bitter-winter-frame2100.jpg]] |
| `winding-river.rep` | `600,900,1500,2100,2400` | ![[winding-river-frame600.jpg]] |
| `tournament-city.rep` | `2100,3300,5100,5400,6900,9900,10200,11400,12600,13500` | ![[tournament-city-frame5400.jpg]] |
| `emp-patriot.rep` | `3600,3750,5850,6000,6750,7050,7800,11100,11250,11400` | ![[emp-patriot-frame3750.jpg]] |
| `blitze.rep` | `576,579,583,584,1358,1362,1363,2136,2138,2139,2142,2146,2147` | ![[blitze-frame576.jpg]] |

- **Tournament City ab Frame 13.800 nicht verwenden:** Dort weichen zwei Läufe derselben exe in Explosionen und Rauch ab (dynamische Detailstufe hängt an der echten Bildrate, [[Technik-Fallen]]). Bis Frame 13.500 waren alle 45 Bilder (alle 300 Frames) in zwei Läufen gleich.
- Lights Out, Bitter Winter, Winding River: alle Bilder alle 300 Frames waren in zwei Läufen gleich; die Auswahl nimmt die mit Gebäuden, Einheiten oder Fluss im Bild.
- EMP-Patriot: alle 84 Bilder alle 150 Frames waren in zwei Läufen gleich. Die Auswahl nimmt die Bilder, in denen eine EMP-Kugel groß im Bild ist; vor Frame 3.600 gibt es noch keine Treffer.
- Bitter Winter und Winding River sind kurz (1:10, 1:26), zeigen das Gesuchte aber in jedem Bild; neu aufnehmen ist nicht nötig.
- **Blitze (2026-12-07, Build `4c12252f`, zweiter PC):** Die ersten 2.400 Frames wurden in jedem zweiten Frame aufgenommen, die Helligkeit wurde im 3D-Bereich gemessen (ohne Leiste unten). Normal ist sie etwa 60, bei einem Blitz etwa 210. Drei Blitze, etwa alle 780 Frames: um 576, 1.358 und 2.136. Danach wurde dort jeder einzelne Frame aufgenommen. Ein Blitz ist kein gleichmäßiges Aufhellen, sondern flackert: Einzelne Frames sind ganz hell (576, 579, 584, 1.358, 1.363, 2.136, 2.138, 2.139, 2.142, 2.147), einige halb hell (583, 1.362, 2.146), dazwischen normale. Die Liste nimmt alle hellen und halb hellen Frames. Zwei Läufe mit dieser Liste waren bei allen 13 Bildern pixelgleich, ebenso gegen einen dritten Lauf mit einer anderen Liste (jeder Frame um die Blitze). `-headless -replay` läuft durch, Exitcode 0.
- **Tournament City, Nachprüfung 2026-12-07 (Build `4c12252f`, zweiter PC):** vier Läufe mit der Liste oben. Drei davon sind bei allen 10 Bildern bitgleich. Der erste Lauf der frisch gebauten Test-exe wich ab Bild 2100 in Explosionen, Rauch und Animationen ab, bei Bild 5400 in 32 % der Pixel. Geld, Erfahrung und Einheiten waren gleich, die Logik also nicht. Die Regel „eine Abweichung zählt erst, wenn sie sich wiederholt“ gilt also auch hier.
- **In allen fünf Replays spielt der Mensch den Superwaffen-General** (Fraktion 5 im Replay-Kopf `S=H…,TT,-1,5,…`). Seine Einheiten heißen `SupW_…` und stehen in `SuperWeaponGeneral.ini`, nicht in `AmericaVehicle.ini`.

## Umrisse hinter Gebäuden (Aufgabe 1, 2026-12-07)
Gezählt mit `Werkzeuge/occlusion-test.patch` auf `dx11` `4c12252f`, nur lokal gebaut und danach mit `git apply -R` zurückgenommen. Mit `ZH_TEST_OCCLUSION_LOG`, **ohne** `ZH_TEST_OCCLUSION8`. Aufruf wie `frame-compare.ps1`: `-win -xres 1280 -yres 720 -mute -noFPSLimit -replay … -captureFrames <Liste oben> -captureDir …`. Gezählt wird nur bis zum letzten Bild der Liste, weil sich die exe dort beendet.

| Datei | gezählt bis Frame | `frames` | `fills` | `clears` |
|---|---|---|---|---|
| `bitter-winter.rep` | 2.100 | 633 | 633 | 0 |
| `winding-river.rep` | 2.400 | 90 | 90 | 0 |
| `lights-out.rep` | 6.000 | 335 | 335 | 0 |
| `tournament-city.rep` | 13.500 | 12.612 | 16.592 / 16.593 | 0 |
| `emp-patriot.rep` | 11.400 | 10.888 | 13.442 | 0 |

- **Der Fall „8 oder mehr Farben“ kommt in keinem Replay vor.** Gezählt werden Spieler mit Einheiten im Bild (`m_potentialOccludees` nach Spieler), sobald mindestens ein Gebäude im Bild ist. Die meisten Spieler hat Tournament City mit 6. Dort sind es im Mittel 1,3 Farben je Bild mit Umrissen (`fills`/`frames`).
- `fills` in Tournament City: zwei Läufe derselben Test-exe ergaben 16.592 und 16.593. Das ist dieselbe Abweichung beim ersten Lauf wie oben, die Bilder der späteren Läufe sind gleich.
- Die Test-exe und die normale exe `4c12252f` zeichnen gleich: Bitter Winter, alle 5 Bilder bitgleich (`imagediff --tolerance 0 --max-bad-percent 0`).
- **8-Spieler-Gefecht (2026-12-07, vom Nutzer gespielt):** Fortress Avalanche, der Nutzer gegen 7 KI (schwer), 21.597 Frames (12:00). Gezählt bis Frame 21.500: `frames=19.950 fills=32.423 clears=0`. **Auch hier kein 8-Farben-Fall.** Eine lokale Erweiterung des Test-Patches zählte zusätzlich, wie viele Bilder es mit wie vielen Farben gab. Sie wurde nicht eingecheckt und nach dem Bauen zurückgenommen.

  | Farben im Bild | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
  |---|---|---|---|---|---|---|---|---|
  | Bilder | 10.496 | 7.364 | 1.421 | 426 | 226 | 17 (zuletzt Frame 5.058) | 0 | 0 |

  Zwei Läufe ergaben genau dieselben Zahlen. **Warum es so schwer ist:** Abgespielt wird mit der Kamera des Spielers, und gegnerische Einheiten im Nebel werden nicht gezeichnet, zählen also nicht. Es müssen also Einheiten aller 8 Spieler gleichzeitig sichtbar im Bild des Spielers stehen, auch eigene. Ein künstliches Replay wie in `all-maps.py` hilft nicht: Der Beobachter sieht zwar die ganze Karte, hat aber keine Einheiten, dann sind es höchstens 7 Farben. Das Replay liegt nur auf dem zweiten PC (`pruefluecken\acht-farben.rep`), noch nicht im Vault.
- **Zweiter Versuch (2026-12-07):** Whiteout, der Nutzer gegen 7 KI, die alle in einem Team sind (alle greifen ihn an), 14.864 Frames (8:15), endet mit dem Fall seiner Basis. Gezählt bis 14.800: `frames=14.800 fills=19.064 clears=0`, Verteilung 1/2/3/4/5 Farben = 12.049 / 1.610 / 857 / 196 / 88 Bilder, **höchstens 5**. `-headless` Exitcode 0. Die Grenze von 512 verdeckbaren Einheiten (`m_maxVisibleOccludeeObjects`) spielt keine Rolle. Lokal als `pruefluecken\acht-farben-2.rep`.

## Textur-Schatten als Mod (Aufgabe 2, 2026-12-07; seit der Reparatur `47cd3c4fd` prüfbar)
Versucht auf dem zweiten PC mit Build `4c12252f`:
1. **Lädt das Spiel eine lose INI?** Ja. `Data` im Testordner war eine Junction direkt auf den Steam-Ordner. Deshalb ist es jetzt ein echter Ordner: `Cursors`, `German`, `Movies`, `Scripts`, `WaterPlane` als Junctions, dazu ein eigener Ordner `INI`. Eine `Data\INI\Object\AmericaVehicle.ini` mit einem unbekannten Block ganz oben lässt das Spiel beim Start abbrechen („Uncaught Exception during initialization“). Die Datei wird also gelesen, vor der Version aus `INIZH.big`. Achtung: **Unbekannte Felder innerhalb eines Blocks übergeht der Release-Build still** (`DEBUG_CRASH`), das taugt nicht als Ladetest.
2. **Die Mod-INI:** vollständige Kopie der Datei aus `INIZH.big` (wie Mods es tun; als EA-Datei nicht im Vault), darin nur `Shadow = SHADOW_VOLUME` durch `Shadow = SHADOW_PROJECTION` ersetzt. Für ein selbst gespieltes Gefecht mit dem normalen USA-General: `AmericaVehicle.ini`, Humvee und Crusader. Für die vorhandenen Replays: `SuperWeaponGeneral.ini`, siehe oben.
3. **Sieht man den Schatten?** Nein. Prüffall `bitter-winter.rep`, Bild 300 (Dozer bei Tag vor der Kommandozentrale), `SupW_AmericaVehicleDozer` mit `SHADOW_PROJECTION`: Der Volumen-Schatten des Dozers verschwindet (1.983 Pixel anders), **ein Textur-Schatten wird aber nicht gezeichnet**, der Dozer steht ganz ohne Schatten. Die Bilder 900 und 2100 bleiben bitgleich. Die ältere exe `bddba6f8` liefert dasselbe Bild, Pixel für Pixel. Die Schatten-Commits 4h–4j sind also nicht die Ursache.
4. **Was das Original tut, ist offen.** Die Basis `0e728c77d` ohne `capture.patch` erzwingt beim Aufnehmen noch nicht „Very High“. Dort fehlt in diesem Bild jeder Dozer-Schatten, auch mit `UseShadowVolumes = yes`. Für den Vergleich taugt sie also nicht. **Frage an den Haupt-PC:** Mit der Basis-exe (`0e728c77d` + `capture.patch` + `sky.patch`) einmal `bitter-winter.rep`, Bild 300, mit der Diagnose-INI aufnehmen. So entsteht sie (sie ist eine EA-Datei, deshalb nicht im Vault): `Data\INI\Object\SuperWeaponGeneral.ini` aus `INIZH.big` kopieren. Im Block `Object SupW_AmericaVehicleDozer` die Zeile `Shadow = SHADOW_VOLUME` (Zeile 6621) durch `Shadow = SHADOW_PROJECTION` ersetzen, Zeilenenden CRLF lassen. Als `Data\INI\Object\SuperWeaponGeneral.ini` in den Testordner legen, danach wieder entfernen. Zeigt die Basis einen Textur-Schatten, ist er im Umbau verloren gegangen. Zeigt sie keinen, zeichnet schon das Original ihn nicht. In beiden Fällen hat 4j heute kein Prüfbild dafür.
5. **Nachtrag nach 4j: Auf dem zweiten PC sind Textur-Schatten unsichtbar, auch mit dem Test-Schalter des Haupt-PCs.** Gebaut: `dx11` `45ee65fe2` + `projection-test.patch` (nur lokal). `bitter-winter.rep`, Bilder 300 und 900, mit `ZH_TEST_PROJECTION=1`: Der Zähler meldet `projshadows=2546 terrain=2546 objects=1902 toolarge=0`, im Bild ist aber **kein einziger Schatten** zu sehen, auch der der Kommandozentrale fehlt. Auf dem Haupt-PC (AMD RX 9060 XT) sind sie mit demselben Patch deutlich sichtbar. Der zweite PC hat eine **NVIDIA GeForce RTX 3060** (Treiber 32.0.15.9174). Der Weg über die INI verhält sich hier genauso (Volumen-Schatten weg, nichts zu sehen). Daraus folgt: **Die Mod-INI ist nicht falsch.** Das Renderziel mit dem Umriss bleibt auf NVIDIA leer oder wird nicht verwendet, der D3D8-Weg zeichnet also nichts Sichtbares. Gegenprobe mit eigenem Namen (`ShadowTexture = ProjTestDozer`): ebenfalls bitgleich, daran liegt es nicht. Hinweis zum Code: Ohne `ShadowTexture` setzt `ThingTemplate::validate` `shadow`/`shadows` ein. Ein Mod-Textur-Schatten heißt dann wie die Flecken-Texturen, der Test-Patch umgeht das (`addShadow(robj, nullptr, …)`).
   - **Vorschlag:** Der Haupt-PC legt einmal die Diagnose-INI (Punkt 4) in seinen Testordner. Ist der Dozer-Schatten dort zu sehen, ist der INI-Weg bestätigt, und das Replay mit Mod wird auf dem Haupt-PC geprüft (dort sieht man etwas). Warum NVIDIA unter D3D8 nichts zeigt, ist ein eigener Fund. Für DX11 muss es auf beiden Karten gleich aussehen.
7. **Ursache auf NVIDIA (neue Aufgabe 1, 2026-12-07 nachmittags), gemessen mit [[Werkzeuge/projection-diag.patch]]** (enthält `projection-test.patch`, nur lokal, nie einchecken; Schalter `ZH_TEST_PROJDIAG=<Ordner>` schreibt `diag*.txt` und TGA-Bilder des Renderziels). Prüffall `bitter-winter.rep`, Bild 300, `ZH_TEST_PROJECTION=1`, RTX 3060.
   - **In einem Satz:** Der Projektor kennt beim Zeichnen des Umrisses seine Texturgröße noch nicht (`Get_Texture_Size() = 0`, sie wird erst später in `Pre_Render_Update` gesetzt). `TexProjectClass::Configure_Camera` rechnet `1/0` und gibt der Kamera den Viewport `min=(inf,inf) max=(-inf,-inf)`, und `CameraClass::Apply` macht daraus auf dem Gerät einen **Viewport von 0×0 Pixeln**. NVIDIA zeichnet deshalb kein einziges Pixel ins Renderziel.
   - **Belege:**
     - Ausgeschlossen: Das Renderziel wird mit Alpha angelegt (`A8R8G8B8`, `hasAlpha=1`). Die Kopie gelingt (`CopyRects hr=0`, Textur = Renderziel). Tiefenpuffer 1280×720 `D24S8` ohne Multisampling, Tiefe vorher gelöscht: keine Änderung. Tiefentest, Rückseitenentfernung und Clipping abgeschaltet: keine Änderung. Es kommen 1–40 Zeichenaufrufe je Umriss an, alle mit `hr=0`.
     - Inhalt des Renderziels nach dem Zeichnen: In 19 von 20 Proben sind alle 262.144 Pixel weiß mit Alpha 0, die zwanzigste hat 1 schwarzes Pixel.
     - Wird die Größe lokal vor `Configure_Camera` auf 512 gesetzt, wird der Viewport `1,1 510×510`, und der Umriss ist da: 52.419 / 98.541 / 8.224 / 38.258 / 6.608 schwarze Pixel mit Alpha 255.
   - **Weitere Funde, das fertige Bild bleibt trotzdem pixelgleich** (`imagediff --tolerance 0`: 0 Pixel anders):
     - (a) Beim Auftragen ist nicht die kopierte Schattentextur gebunden, sondern das **gemeinsame Renderziel** (`tex0 = sharedRenderTarget`), weil `TexProjectClass::Set_Render_Target` es per `Set_Texture` zur Projektor-Textur macht. Zum Zeitpunkt des Auftragens ist es leer (262.144 weiß, Alpha 0).
     - (b) Auch mit Größe 512 **und** der Kopie als Projektor-Textur ergibt das Auftragen nur Weiß: Stufe 0 rechnet `ADD(Textur, Diffus)`. Die Geländeschatten-Vertices haben nur `XYZ` (FVF 0x2), die Beleuchtung ist aus, also ist Diffus Weiß. Das Ergebnis ist überall Weiß, und Weiß mal Untergrund ändert nichts. Mit abgeschaltetem Alpha-Test und abgeschalteter Mischung erscheinen die Schattenflächen als **weiße Flächen** an der richtigen Stelle. Mit `SELECTARG1` (nur Textur) sieht man nur einen kleinen schwarzen Fleck; die Texturkoordinaten passen also wohl auch noch nicht.
   - **Was AMD anders macht, ist nicht gemessen.** Vermutung: Der AMD-Treiber verwirft den ungültigen Viewport und behält den alten (512×512), und er nimmt ohne Diffus-Farbe nicht Weiß an. **Vorschlag an den Haupt-PC:** `projection-diag.patch` auf der AMD-Karte mit `ZH_TEST_PROJDIAG` laufen lassen und `diag-states.txt` (Viewport) sowie `diag.txt` (Inhalt des Renderziels) mit den Zahlen oben vergleichen. Für DX11 heißt das: Größe vor dem Zeichnen setzen, mit der eigenen Kopie projizieren und die Farbe der Schattenfläche ausdrücklich festlegen, statt sich auf Treiber-Standardwerte zu verlassen.
6. **`textur-schatten.rep` ist aufgenommen** (2026-12-07, Nutzer, zweiter PC, Build `dx11` `6542bb6c7`, liegt hier im Ordner Replays). Normaler USA-General gegen KI, Humvees, Crusader und ein Mikrowellen-Panzer. Länge etwa 13.200 Frames. **Abspielen nur mit der Mod-INI** (Rezept):
   - `Data\INI\Object\AmericaVehicle.ini` aus `INIZH.big` kopieren.
   - Zeile 267 (Humvee) und Zeile 1588 (Crusader) `Shadow = SHADOW_VOLUME` → `Shadow = SHADOW_PROJECTION`, sonst nichts ändern, Zeilenenden CRLF lassen.
   - Als `Data\INI\Object\AmericaVehicle.ini` in den Testordner legen (dazu muss `Data` ein echter Ordner sein, siehe Punkt 1) und danach wieder entfernen.
   - **Geprüft nach der Reparatur (Haupt-PC, AMD, 2026-12-08):** Mit der Mod-INI zeigen Humvee und Crusader ihre Textur-Schatten dort, wo sonst die Volumen-Schatten liegen. Seit der Reparatur sollten sie auch auf NVIDIA sichtbar sein (dort noch nicht nachgesehen).
   - Im Testordner des zweiten PCs liegt die Mod-INI danach nicht mehr.

8. **Prüfstellen für die Reparatur (Kollege, Aufgabe 3, 2026-12-08 spät, RTX 3060).**
   - **Gebaut:** `dx11` `aecb86c3a` + `projection-test.patch` (`ZH_TEST_PROJECTION=1`) + ein Zähler je Frame. Alles nur lokal, nicht eingecheckt.
     - Der Zähler je Frame steht in `D:\ZH-Messung\werkzeuge\proj-frames-apply.py` auf dem zweiten PC. Er schreibt mit `ZH_TEST_PROJECTION_FRAMES=<datei>` je Frame mit Textur-Schatten im Bild eine Zeile `frame vis terrain objects toolarge mindist fogged shrouded edge`:
       - `vis`: Textur-Schatten im Blickfeld.
       - `terrain`, `objects`, `toolarge`: die bekannten Zähler, nur für dieses Bild.
       - `mindist`: kleinster Abstand Kamera–Werfer.
       - `fogged`, `shrouded`: Werfer-Mitte im Nebel bzw. im Schwarz des lokalen Spielers.
       - `edge`: Schatten, deren Rechteck über eine Nebel- oder Schwarz-Grenze reicht.
     - **`projection-test.patch` passt nicht mehr direkt** auf `dx11`, weil der Haupt-PC große Schatten jetzt in Kacheln zeichnet (`renderProjectedTerrainShadowPatch`, `TILE = 36`). Aufgelöst mit `git apply --3way`: Die Kacheln bleiben, `++TestProjectionTooLarge` steht vor `const Int TILE = 36;`.
     - **`toolarge` zählt deshalb jetzt Schatten, die in Kacheln gezeichnet werden, nicht übersprungene.** `proj-kachelzwang.patch` braucht es nicht mehr: `toolarge > 0` kommt von selbst vor.
   - **Gelaufen:** die 9 Prüf-Replays bis zum Ende, Bild alle 300 Frames (`wellen` alle 20), `-mute`, alle 9 gleichzeitig, zweimal (a und b, je 926 s).
   - **Zwei Läufe sind gleich:**
     - Die Zählerdateien sind in allen 9 Replays **Byte für Byte gleich**: 48.323 Zeilen.
     - Alle **203 von 203 Bildern sind gleich, 0 Pixel anders.**
     - Summe messung1 in beiden Läufen: `projshadows=94553 terrain=94553 objects=148661 toolarge=279`.
   - Auf NVIDIA war vor der Reparatur im Bild kein Textur-Schatten zu sehen (Punkt 7). Die Bilder hat der Haupt-PC aufgenommen, Ergebnis unten.

| Stelle | Replay, Frame | Zähler (`vis terrain objects toolarge mindist`) | Was im Bild steht | Weitere Frames |
|---|---|---|---|---|
| a) Gelände nah an der Kamera | `winding-river` `600` | 7 7 6 0 **153** | Felsen im Fluss direkt vor der Kamera. Kleinster Abstand aller Bild-Frames. | `emp-patriot` `1800` (Abstand 268), `7200` (297, dazu 29 auf Modellen) |
| b) Schatten auf Modellen | `messung-wasser` `2400` | 31 31 **131** 0 386 | Basis am Wasser: Fabriken, Zäune, Fahrzeuge dicht beieinander | `messung-wasser` `2100` (41 Schatten, 113 Modelle), `4200` (65) |
| c) große Fläche (in Kacheln) | `blitze` `2100` | 16 16 17 **1** 380 | Basis mit Gerüstbau. Welcher Schatten gekachelt wird, sagt der Zähler nicht. | `emp-patriot` `1500`, `tournament-city` `3300` (26 Schatten, Nacht), `messung1` `900`/`1200`. Je Bild ist es höchstens 1 Schatten. Frames mit Kacheln: emp-patriot 2.832, tournament-city 2.730, blitze 830, messung1 279. |
| d) Nacht | `lights-out` `300` | 4 4 3 0 408 | Nachtbasis mit Radarschüssel im Schnee | `tournament-city` (Nachtkarte) `3000`/`3300`: 26 Schatten, 45/51 auf Modellen, mit Kacheln |
| e) Rand von Schwarz | `messung1` `6600` | 23 23 35 0 444, **edge 4** | Basis, links im Bild der schwarze Rand | `messung1` `5400` (edge 3), `4500` (edge 1) |

   - **Nacht, lights-out:** Textur-Schatten gibt es nur in den Frames 1–427. Danach zeigt die Kamera Schneefelder ohne Gebäude (Bild 600), es liegt also nicht an der Nacht.
   - **Nebel und Schwarz:** In keiner der 48.323 Zeilen liegt die Werfer-Mitte im Nebel oder im Schwarz (`fogged` = `shrouded` = 0). Am Rand liegen nur Schatten, deren Rechteck über die Grenze reicht:
     - `messung1`: 1.263 Frames.
     - `tournament-city`: 59 Frames, keiner davon ein Bild-Frame (Vielfaches von 300). Für ein zweites Rand-Bild eignet sich ein Frame daraus, die Liste liegt in `D:\ZH-Messung\proj\a\tournament-city\frames.txt`.
   - Kein Textur-Schatten im Blickfeld haben: `bitter-winter` ab Frame 658, `winding-river` außer 735 Frames, `wellen` (nur 160 Frames lang).
   - **Bilder nach der Reparatur (Haupt-PC, AMD, `47cd3c4fd` + `projection-test.patch`, je Textur- gegen Volumen-Schatten):**
     - a) `winding-river` 600: Lage richtig. Ein Felsen unter der unteren Leiste wirft einen langen, streifigen Schatten auf flaches Wasser. Beide Schattenarten werden vor dem Wasser gezeichnet, der Volumen-Schatten reicht nur nicht so weit. Das Original zeigte dort nichts.
     - b) `messung-wasser` 2400: Schatten von Fahrzeugen, Bäumen, Schild und Radarschüssel neben ihren Werfern. Der Gitterturm der Schüssel wirft keinen ([[Offene-Fragen]]).
     - c) `blitze` 2100: dämmrig, kein Fehler zu sehen. Der gekachelte Schatten ist im Bild nicht zu erkennen.
     - d) `lights-out` 300: Schüssel-Schatten an derselben Stelle wie der Volumen-Schatten, etwas kleiner.
     - e) `messung1` 6600: Schatten am Rand von Schwarz normal, nichts ragt ins Schwarz.

## Prüfbilder für Weg Schritt 5 (neue Aufgabe 2, 2026-12-07)
Werkzeuge:
- [[Werkzeuge/effects-test.patch]] (nur lokal, nie einchecken): zählt je Datei die Zeichenaufrufe je Logik-Frame (`ZH_TEST_EFFECTS_LOG=<Datei>`). Mit `ZH_TEST_EFFECTS_OFF=name,name` lässt es einzelne Effekte weg. Ein Frame, der sich dann ändert, zeigt den Effekt wirklich im Bild.
- Auslöser sucht `scripts/renderer/effect-triggers.py` auf dem Zweig `kollege/effekt-ausloeser` (liest INI und Karten, ändert nichts).

Gezählt mit `dx11` `6542bb6c7` + Patch, jedes Replay ganz (Tournament City bis 13.500). „Im Bild“ heißt: Das Bild mit dem Effekt weicht vom Bild ohne ihn ab. **Alle Listen wurden zweimal aufgenommen und waren pixelgleich** (`imagediff --tolerance 0 --max-bad-percent 0`).

| Datei | Was löst es aus (INI, Karte) | Replay | Gezeichnet in Frames | Prüf-Frames (im Bild, zwei Läufe gleich) |
|---|---|---|---|---|
| `W3DSnow` | `SnowEnabled = yes` im `Weather`-Block. In `Weather.ini` ist er aus, 12 Karten schalten ihn in ihrer `map.ini` ein (u. a. Bitter Winter, Lights Out, Winding River, Rocky Rampage). Der Regen auf Winding River und Rocky Rampage ist dasselbe System mit anderer Textur. Nur Punkte (`Draw_Points`), Vierecke (`renderAsQuads`) kommen nirgends vor | `bitter-winter`, `winding-river`, `lights-out`, `blitze` | jeder Frame | bitter-winter `300,600,900,1200,1500,1800,2100` (1.280–1.610 Pixel); winding-river `300`–`2400` alle 300 (2.189–2.946); lights-out `600,1800,3000,4200,5400`; blitze `600,2400,5480,7860` |
| `W3DTreeBuffer` | Objekte mit `Draw = W3DTreeDraw` (128 in `NatureProp.ini`, 101 davon mit `DoTopple = Yes`); 137 von 150 Karten setzen sie | alle | fast immer | bitter-winter `1200,1500,1800,2100` (12.087–30.194 Pixel); lights-out `600,1800,3000`; emp-patriot `1800` (13.299); tournament-city `4360,4390,9160` |
| `W3DTreeBuffer`, umkippende Bäume | Fahrzeuge über Bäume mit `DoTopple = Yes` | `lights-out` 3.816–4.046, `blitze` 5.473–5.658 und 7.848–8.028, `tournament-city` 4.355–4.417, 4.725–4.848, 9.150–9.186, `textur-schatten` 5.362–10.653 (sechs Stellen) | – | lights-out `3840,3870,3900,3930,3960,3990,4020` (7.186–36.426 Pixel, wächst mit dem Fallen); blitze `5480,5520,5560,5600,5640` |
| `W3DWaterTracks` | eine `.wak`-Datei neben der Karte (19 Karten, u. a. Tournament Desert, Bombardment Beach, Flash Fire, Seaside Mutiny, TournamentA/B). Wird ohne Sichtprüfung immer gezeichnet | `wellen.rep` (Bombardment Beach, aus `all-maps.py make`); `emp-patriot` zeichnet sie zwar, aber nie im Bild | wellen: jeder Frame (182 Aufrufe je Frame) | wellen `80,140,150` (1.152 / 40.691 / 56.757 Pixel); emp-patriot keiner |
| `W3DSmudge` | Partikel mit `ParticleName = SMUDGE.tga`: `MicrowaveEmitter` (FX `FX_MicrowaveTankEmitter` der Waffe `MicrowaveTankEmitterWeapon`, Mikrowellen-Panzer) und `GPSMicrowaveScambler` (GPS-Störsender). Typ `SMUDGE` steht in keiner INI, das Spiel erkennt sie am Namen | `textur-schatten` (nur mit Mod-INI abspielen, Punkt 6) | 7.033–8.105, 8.146–9.926 | textur-schatten `7100,7500,8500,9000,9500,9900` (63.379–147.623 Pixel, 7–16 %); `5400` und `8000` ohne Smudge im Bild |
| `W3DTerrainParticles` | nur `IsGroundAligned = Conforming`, das steht in **keiner** EA-INI. Ohne Mod nie gezeichnet | keines; mit Test-INI (alle 145 `IsGroundAligned = Yes` → `Conforming` in einer losen `Data\INI\ParticleSystem.ini`) `tournament-city` 5.255–5.652 | – | nur mit Test-INI: tournament-city `5260,5280,5380,5470,5520,5560,5630,5650` (605–24.703 Pixel). Rezept: `ParticleSystem.ini` aus `INIZH.big` kopieren, jedes `IsGroundAligned = Yes` durch `Conforming` ersetzen, als lose Datei nach `Data\INI\` legen, danach entfernen |
| `DecalMeshClass` (Abziehbilder, `Render_Decal_Meshes`, Z-Verschiebung 8) | nichts: Das Spiel legt nie ein `DecalSystemClass` an, keine INI und kein Modell erreicht den Weg (Abschnitt „Abziehbilder“ unten) | keines; in allen 159 Läufen 0 angelegt | nie | – |

- Smudge: Der Mikrowellen-Panzer kann laut Nutzer weder Infanterie töten noch Gebäude räumen. Sein Strahl wird trotzdem gezeichnet, solange er feuert.
- **Wellen am Strand (2026-12-07 abends):** Ein selbst gespieltes Gefecht taugt dafür nicht. Das Replay speichert die Kamera nicht, beim Abspielen bleibt sie an der Startbasis (Nutzer-Replay Bombardment Beach, 1.865 Frames: Wellen in jedem Frame gezeichnet, in keinem der 12 Bilder 150–1.800 sichtbar). `wellen.rep` ist deshalb das künstliche Replay aus `scripts/renderer/all-maps.py make --maps "bombardment beach"`: Ein Beobachter führt die Kamera über Startpunkte und ein 3×3-Raster, je 10 Frames, Bilder bei `60,70,…,160`. Mit `ZH_TEST_EFFECTS_OFF=water-tracks` ändern sich die Frames 80, 140 und 150, zwei Läufe sind bei allen 11 Bildern pixelgleich. Neu erzeugen geht jederzeit mit dem Skript (gleicher Seed). Gebaut mit `dx11` `6542bb6c7` + `effects-test.patch`.

### Gegenprobe Weg Schritt 5 auf NVIDIA (2026-12-07 abends, zweiter PC, RTX 3060)
Neueste `dx11`-exe `4535cb833` (W3DStatusCircle, W3DSnow und W3DSmudge umgebaut) gegen die exe von `6542bb6c7` (vor Weg 5; aufgenommen mit `effects-test.patch` ohne `ZH_TEST_EFFECTS_OFF`, der nur zählt). Gleiche Frame-Listen wie in der Tabelle, `imagediff --tolerance 0 --max-bad-percent 0`:

| Datei | Replay, Frames | Ergebnis |
|---|---|---|
| `W3DSnow` (Schnee) | bitter-winter `300`–`2100` (7), lights-out `600`–`5400` (12) | gleich, 0 Pixel |
| `W3DSnow` (Regen) | winding-river `300`–`2400` (8) | gleich, 0 Pixel |
| `W3DStatusCircle` (Blitze, Addieren-Blende) | blitze `576,579,583,584,1358,1362,1363,2136,2138,2139,2142,2146,2147` (13) | gleich, 0 Pixel |
| `W3DSmudge` (Hitzeflimmern) | textur-schatten mit Mod-INI `5400`–`9900` (8, davon 6 mit Flimmern) | gleich, 0 Pixel |
| `W3DTerrainParticles` (noch nicht umgebaut) | tournament-city mit Test-INI `5260`–`5650` (8) | gleich, 0 Pixel |
| `W3DTreeBuffer` | – | noch nicht geprüft, in [[Plan/DirectX11]] noch nicht abgehakt |

Zusammen 56 von 56 Bildern pixelgleich. Auch auf NVIDIA zeichnet Weg 5 bisher also dasselbe wie vorher.

### Gegenprobe Weg Schritt 5, Teil 2 auf NVIDIA (2026-12-07 nachts, zweiter PC, RTX 3060)
Neueste `dx11`-exe `017524e9` (dazu umgebaut: W3DTreeBuffer, W3DTerrainParticles, W3DWaterTracks) gegen die exe von `6542bb6c7`, gleiche Frame-Listen, `imagediff --tolerance 0 --max-bad-percent 0`:

| Datei | Replay, Frames | Ergebnis |
|---|---|---|
| `W3DTreeBuffer` (umkippende Bäume) | lights-out `3840`–`4020` alle 30 (7), blitze `5480,5520,5560,5600,5640` (5) | gleich, 0 Pixel |
| `W3DTerrainParticles` | tournament-city mit Test-INI `5260,5280,5380,5470,5520,5560,5630,5650` (8) | gleich, 0 Pixel |
| `W3DWaterTracks` (Wellen) | wellen `80,140,150` (3) | gleich, 0 Pixel |

Zusammen 23 von 23 Bildern pixelgleich. Die Test-INI lag nur für diesen Lauf in `Data\INI\` und ist danach wieder entfernt.

## Graue Knöpfe (neue Aufgabe 2, 2026-12-07 nachts)
Grau gezeichnet wird nur an einer Stelle: `W3DPushButton.cpp` (`DRAW_IMAGE_GRAYSCALE` → `Render2DClass::Enable_Grayscale`), und nur bei Knöpfen mit `WIN_STATUS_USE_OVERLAY_STATES`, die gesperrt sind, nicht „noch nicht bereit“ (`NOT_READY`) und nicht `ALWAYS_COLOR`. Solche Knöpfe setzt nur die Leiste unten (`ControlBar.cpp`, `ControlBarCommand.cpp`: Befehlsknöpfe, Upgrade-Bilder, Generalsfähigkeiten, Warteschlange) und die Beobachter-Leiste (`ControlBarObserver.cpp`). **Die Menüs zeichnen nie grau**, dort braucht man also keine Prüfbilder. Anders als `grayscale-test.patch` des Haupt-PCs (macht jedes 2D-Bild grau) zeigen diese Bilder echte gesperrte Knöpfe, so wie das Spiel sie grau zeichnet.

Werkzeug: [[Werkzeuge/grauknopf-test.patch]] (nur lokal, nie einchecken). `ZH_TEST_GRAY_LOG=<Datei>` schreibt je grauem Knopf eine Zeile `Frame x y Breite Höhe`. Mit `ZH_TEST_EFFECTS_OFF=grayscale` zeichnet es dieselben Knöpfe normal statt grau. Gebaut auf `dx11` `0a82bb27`. Gesucht in allen neun Replays: wellen, bitter-winter, winding-river und lights-out zeichnen keinen grauen Knopf, acht-farben-2 auch nicht. Alle anderen tun es. Die Knöpfe stehen in 1280×720 an `1144,580`, `1144,622`, `1144,666`, `1068,666` und `995,666`.

| Replay | Grau gezeichnet (Frames, Knöpfe) | Prüf-Frames (zwei Läufe gleich) | Pixel anders ohne Grau |
|---|---|---|---|
| `blitze.rep` | 6.338–6.936 zwei Knöpfe, bis 8.030 einer | `6340,7000,8000` (4 von 4 gleich, mit `6330` als Bild ohne Grau) | 5.869 / 2.949 / 2.949; `6330` 0 |
| `textur-schatten.rep` | 1.489–1.647 einer, 6.751–7.035 und 7.256–7.437 fünf, 7.438–8.435 vier | `1550,6900,7800` (4 von 4 gleich, mit `6740` als Bild ohne Grau) | 2.920 / 15.107 / 12.102; `6740` 0 |
| `tournament-city.rep` | 3.251–6.338 meist fünf, 5.617–6.088 ohne Pause fünf | `3650,5850` (2 von 2 gleich) | 15.111 / 15.111 |
| `emp-patriot.rep` | 1.396–10.399 einer, in Abschnitten (z. B. 4.550–4.844, 8.787–9.061) | nicht aufgenommen | – |
| `acht-farben.rep` | 5.964–6.029 fünf, 16.093–17.127 vier | nicht aufgenommen (lang) | – |

- `textur-schatten.rep` lief hier **ohne** die Mod-INI. Die Schattenart ändert die Logik nicht, beide Läufe waren gleich. Für die grauen Knöpfe ist die Mod-INI also nicht nötig.
- Empfehlung für den Haupt-PC: `tournament-city` `3650,5850` und `textur-schatten` `6900,7800` (je fünf bzw. vier graue Knöpfe, über 12.000 Pixel). `blitze` `6340` ist der kurze Fall mit zwei Knöpfen.
- Einmal hing ein Lauf (blitze, erster Versuch) über 600 s ohne Bild. Die Wiederholung lief normal durch (145 s). Die Ursache ist nicht bekannt.

## Texturfilter-Einstellungen (neue Aufgabe 3, 2026-12-07 nachts)
Vorarbeit für `texturefilter.cpp` und `shader.cpp`. Gemessen auf dem zweiten PC (RTX 3060) mit `dx11` `017524e9`, `imagediff --tolerance 0 --max-bad-percent 0`.

**Welche Einstellungen die Filterung ändern:** nur zwei Zeilen in der Options-Datei, `TextureFilter` und `AnisotropyLevel`. Gelesen werden sie in `GlobalData.cpp`, angewendet in `W3DDisplay.cpp` (`WW3D::Set_Texture_Filter` → `Renderer::Set_Texture_Filter_Mode`). Erlaubt sind `None`, `Point`, `Bilinear` (Standard, wenn die Zeile fehlt), `Trilinear` und `Anisotropic`. `AnisotropyLevel` gilt nur bei `Anisotropic` und wird auf 2–16 begrenzt.
- Nicht geprüft und für Prüfbilder ohne Wirkung: Detailstufe und `TextureReduction`. `-captureFrames` erzwingt die Detailstufe „Very High“ (`GameLOD.cpp`), und `TextureReduction` wirkt nur bei der Detailstufe „Custom“.
- **Achtung, welche Datei:** Ein Replay-Lauf ist die zweite Instanz des Spiels und liest `Options_Instance02.ini`, nicht `Options.ini` (`OptionPreferences.cpp`). Die Zeilen müssen also dort stehen. Laufen mehrere Spiele gleichzeitig, liest jedes eine eigene Datei (`Options_Instance03.ini` usw.), siehe [[Technik-Fallen]].

Was die Modi tun (`texturefilter.cpp`, Stufe 0, „beste“ Filterung):

| `TextureFilter` | Verkleinern / Vergrößern | Mip-Stufen |
|---|---|---|
| `None` | Punkt | keine |
| `Point` | Punkt | Punkt |
| `Bilinear` (Standard) | linear | Punkt |
| `Trilinear` | linear | linear |
| `Anisotropic` + `AnisotropyLevel` | anisotrop (ab Stufe 1 linear) | linear |

**Prüfbilder:** `messung1` `300,900,1800,3600` und `tournament-city` `1250,2050,4300,4360,4390`. Je Einstellung zwei Läufe, **alle 18 Paare pixelgleich**. Bei der Anisotropie (Abkürzung, mit dem Nutzer abgesprochen) gab es den zweiten Lauf nur, wenn das Bild vom Standard abweicht. Das tun alle vier Stufen, darum haben auch sie zwei Läufe. Pixel anders gegen den Standard, je Bild in der Reihenfolge der Frames (von 921.600):

| Einstellung | messung1 | tournament-city |
|---|---|---|
| fehlt (Standard) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| `Bilinear` | 0 / 0 / 0 / 0 (gleich dem Standard) | 0 / 0 / 0 / 0 / 0 |
| `None` | 372.864 / 407.037 / 227.635 / 361.252 | 399.399 / 373.008 / 404.925 / 491.553 / 477.851 |
| `Point` | 362.219 / 392.234 / 227.216 / 353.856 | 393.377 / 362.969 / 371.499 / 461.266 / 448.279 |
| `Trilinear` | 104.488 / 125.250 / 15.178 / 72.036 | 97.337 / 141.407 / 122.261 / 188.535 / 192.226 |
| `Anisotropic`, 2 | 133.684 / 182.072 / 19.167 / 76.730 | 90.375 / 117.988 / 172.580 / 233.805 / 235.615 |
| `Anisotropic`, 4 | 132.873 / 181.102 / 18.876 / 76.888 | 90.277 / 117.922 / 172.979 / 233.012 / 235.006 |
| `Anisotropic`, 8 | 132.648 / 180.382 / 18.603 / 76.915 | 90.197 / 117.651 / 172.969 / 231.682 / 233.748 |
| `Anisotropic`, 16 | 132.657 / 180.386 / 18.604 / 76.917 | 90.198 / 117.654 / 172.967 / 231.684 / 233.757 |

Die Stufen untereinander sind ebenfalls verschieden, der Abstand wird aber kleiner:
- `None` gegen `Point`: messung1 16.770–144.361, tournament-city 62.120–217.519.
- 2 gegen 4: 6.041–53.494 bzw. 16.647–74.371.
- 4 gegen 8: 3.131–27.874 bzw. 6.170–24.340.
- 8 gegen 16: nur noch 85–1.830 bzw. 228–620.
- Für den Umbau reichen also `None`, `Point`, `Bilinear`, `Trilinear`, `Anisotropic` 2 und 16. 4 und 8 liegen dazwischen.

**Rezept (zum Nachmachen):**
1. `Options_Instance02.ini` aus `Dokumente\Command and Conquer Generals Zero Hour Data` sichern (beim zweiten PC stand darin nur `IdealStaticGameLOD = Low` und `StaticGameLOD = Low`).
2. Für eine Einstellung die Zeilen anhängen, z. B. `TextureFilter = Anisotropic` und `AnisotropyLevel = 16`. Für `Bilinear` usw. nur die erste Zeile.
3. Replay mit `-win -xres 1280 -yres 720 -mute -noFPSLimit -replay pruefluecken\<name>.rep -captureFrames <liste> -captureDir <ordner>` aufnehmen, zweimal, dann vergleichen.
4. Danach die gesicherte Datei zurückkopieren und den Hash vergleichen. Auf dem zweiten PC sind `Options_Instance02.ini` und `Options.ini` danach wieder gleich der Sicherung (Hash geprüft).
- `messung1.rep` liegt im Vault unter `Messungen/`. Für den Lauf muss es nach `Replays\pruefluecken\` kopiert werden.

## Shader-Kombinationen (neue Aufgabe 1, 2026-12-08)
Vorarbeit für `shader.cpp`. Gezählt auf dem zweiten PC (RTX 3060) mit `dx11` `39d7c3abe` + [[Werkzeuge/shader-zaehl-test.patch]] (nur lokal, nie einchecken).
- `ZH_TEST_SHADERBITS=<Datei>`: zählt bei **jedem Zeichenaufruf** die `ShaderBits` des Wrapper-Zustands.
  - `DX8Wrapper::Draw`: `indexed`.
  - `Renderer::Draw_Points`: `points`.
  - `Renderer::Draw_User_Primitives`: `up`. Dieser Weg wendet `ShaderClass` nicht an, gezählt ist der zuletzt angewendete Shader.
  - Je Kombination stehen in der Datei Anzahl und erster Logik-Frame.
- `ZH_TEST_TRACKSHADER=hex,hex`: schreibt jeden Frame, in dem diese Kombinationen gezeichnet werden.
- `ZH_TEST_SKIPSHADER=hex`: lässt die Zeichenaufrufe mit dieser Kombination weg.
- Derselbe Patch zählt auch die Abziehbilder, die Textur-Formate und die Kantenglättung (Abschnitte unten).

**Gezählt wurden 159 Läufe:**

| Gruppe | Läufe | Wie weit |
|---|---|---|
| `messung1` | 1 | bis Frame 9.000 |
| Hauptmenü | 1 | `-nologo`, bis Frame 900 |
| Prüf-Replays | 11 | jedes ganz, tournament-city bis 13.500 |
| Mehrspielerkarten | 62 | `all-maps.py` |
| Kampagnenkarten | 85 | `all-maps.py --campaign` |

Ergebnis:
- Es gibt **35 Kombinationen**.
- 20 davon kommen in `messung1` vor, **15 nicht**.
- **Nachtrag messung-wasser (2026-12-08 tags):** `messung-wasser.rep` bis Frame 4.800 gezählt (Spalte „messung-wasser“). Dort kommen 22 der 35 Kombinationen vor.
  - **5 der 15 fehlenden** sind darin: `000184b3` (Frame 1–4.800), `00094013` (1–4.800), `010984b3` (1–4.800, 4.502 Frames), `00014433` (3.299–4.800), `000884b3` (3.304–4.788).
  - In **beiden Haupt-Replays fehlen damit noch 10**: `0001441b`, `0000441b`, `00294433`, `00084632`, `00214433`, `000884bb`, `00084633`, `0049441b`, `004984b3`, `0005451b`. Ihre Prüfstellen stehen in der Tabelle unten.
  - Umgekehrt fehlen in messung-wasser 3, die in messung1 vorkommen: `0009401b`, `000984bb`, `000d84bb`.
- „zuerst gesehen“ ist der erste Lauf in der Reihenfolge der Zählung (messung1, Menü, Prüf-Replays, Karten), nicht der früheste im Spiel.

| Bits | Einstellungen | Zeichenaufrufe (davon `up`/`points`) | Läufe | messung1 | messung-wasser | zuerst gesehen (Lauf, Frame) |
|---|---|---|---|---|---|---|
| `0009441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Cull | 32.517.402 (up 128646) | 158 | ja | ja | messung/messung1, Frame 1 |
| `000984b7` | Tiefe ALWAYS, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Cull | 9.722.369 | 159 | ja | ja | messung/messung1, Frame 0 |
| `000184b3` | Tiefe LEQUAL, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, kein Cull | 5.310.515 | 118 | ja | nein | menue/menue, Frame 1 |
| `000984b3` | Tiefe LEQUAL, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Cull | 4.316.670 (points 137163) | 158 | ja | ja | messung/messung1, Frame 2 |
| `00094433` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ONE, Verlauf MODULATE, Textur, Cull | 3.874.329 | 139 | ja | ja | messung/messung1, Frame 155 |
| `000884b7` | Tiefe ALWAYS, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, ohne Textur, Cull | 2.779.607 | 159 | ja | ja | messung/messung1, Frame 0 |
| `00090053` | Tiefe LEQUAL, schreibt nicht, Mischen ZERO/SRC_COLOR, Verlauf DISABLE, Textur, Cull | 2.643.224 | 159 | ja | ja | messung/messung1, Frame 1 |
| `0029441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Cull, Detail-Farbe SCALE | 2.314.260 | 159 | ja | ja | messung/messung1, Frame 1 |
| `000144b3` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/INV_SRC_ALPHA, Verlauf MODULATE, Textur, kein Cull | 2.311.670 | 148 | ja | ja | messung/messung1, Frame 1 |
| `000d441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Alpha-Test, Cull | 1.621.316 | 155 | ja | ja | messung/messung1, Frame 1 |
| `00014433` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ONE, Verlauf MODULATE, Textur, kein Cull | 984.672 | 16 | ja | nein | menue/menue, Frame 367 |
| `0008441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, ohne Textur, Cull | 476.913 | 152 | ja | ja | messung/messung1, Frame 1 |
| `00094413` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Cull | 360.062 | 147 | ja | ja | messung/messung1, Frame 1 |
| `0005441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Alpha-Test, kein Cull | 342.694 | 147 | ja | ja | messung/messung1, Frame 464 |
| `0009401b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf DISABLE, Textur, Cull | 182.882 | 61 | nein | ja | messung/messung1, Frame 155 |
| `00084417` | Tiefe ALWAYS, schreibt nicht, Mischen ONE/ZERO, Verlauf MODULATE, ohne Textur, Cull | 125.504 (up 125504) | 150 | ja | ja | messung/messung1, Frame 1 |
| `00090453` | Tiefe LEQUAL, schreibt nicht, Mischen ZERO/SRC_COLOR, Verlauf MODULATE, Textur, Cull | 123.802 | 153 | ja | ja | messung/messung1, Frame 464 |
| `0001441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, kein Cull | 110.983 | 21 | nein | nein | pruef/acht-farben-2, Frame 12760 |
| `00094013` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ZERO, Verlauf DISABLE, Textur, Cull | 71.353 | 126 | ja | nein | menue/menue, Frame 1 |
| `000584bb` | Tiefe LEQUAL, schreibt, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Alpha-Test, kein Cull | 59.070 | 72 | ja | ja | messung/messung1, Frame 1 |
| `0000441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, ohne Textur, kein Cull | 58.158 | 3 | nein | nein | pruef/lights-out, Frame 1 |
| `010984b3` | Tiefe LEQUAL, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Cull, Detail-Alpha DETAIL | 53.234 | 82 | ja | nein | pruef/acht-farben-2, Frame 1 |
| `000d84bb` | Tiefe LEQUAL, schreibt, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Alpha-Test, Cull | 41.528 | 82 | nein | ja | messung/messung1, Frame 1460 |
| `000884b3` | Tiefe LEQUAL, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, ohne Textur, Cull | 37.665 | 6 | ja | nein | pruef/acht-farben-2, Frame 5648 |
| `00014437` | Tiefe ALWAYS, schreibt nicht, Mischen ONE/ONE, Verlauf MODULATE, Textur, kein Cull | 20.415 | 5 | ja | ja | messung/messung1, Frame 403 |
| `000984bb` | Tiefe LEQUAL, schreibt, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Cull | 17.659 | 20 | nein | ja | messung/messung1, Frame 4271 |
| `00094037` | Tiefe ALWAYS, schreibt nicht, Mischen ONE/ONE, Verlauf DISABLE, Textur, Cull | 5.440 | 158 | ja | ja | messung/messung1, Frame 1 |
| `00294433` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ONE, Verlauf MODULATE, Textur, Cull, Detail-Farbe SCALE | 3.180 | 7 | nein | nein | all-maps-campaign/hovercraft, Frame 102 |
| `00084632` | Tiefe EQUAL, schreibt nicht, Mischen ONE/ONE, Nebel SCALE_FRAGMENT, Verlauf MODULATE, ohne Textur, Cull | 2.548 | 1 | nein | nein | pruef/acht-farben-2, Frame 10195 |
| `00214433` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ONE, Verlauf MODULATE, Textur, kein Cull, Detail-Farbe SCALE | 2.243 | 4 | nein | nein | all-maps/manic-aggression, Frame 172 |
| `000884bb` | Tiefe LEQUAL, schreibt, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, ohne Textur, Cull | 110 | 3 | nein | nein | all-maps-campaign/md_chi05_intro, Frame 62 |
| `00084633` | Tiefe LEQUAL, schreibt nicht, Mischen ONE/ONE, Nebel SCALE_FRAGMENT, Verlauf MODULATE, ohne Textur, Cull | 88 | 2 | nein | nein | pruef/acht-farben, Frame 21254 |
| `0049441b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Verlauf MODULATE, Textur, Cull, Detail-Farbe ADD | 70 | 5 | nein | nein | all-maps/free-fire-zone, Frame 142 |
| `004984b3` | Tiefe LEQUAL, schreibt nicht, Mischen SRC_ALPHA/INV_SRC_ALPHA, Verlauf MODULATE, Textur, Cull, Detail-Farbe ADD | 70 | 5 | nein | nein | all-maps/free-fire-zone, Frame 142 |
| `0005451b` | Tiefe LEQUAL, schreibt, Mischen ONE/ZERO, Nebel an, Verlauf MODULATE, Textur, Alpha-Test, kein Cull | 10 | 1 | nein | nein | all-maps/seaside-mutiny, Frame 102 |

**Prüfstellen für die 15 Kombinationen, die in messung1 fehlen:**
- „Pixel anders“ heißt: Bild mit `ZH_TEST_SKIPSHADER=<Kombination>` gegen das normale Bild.
- „Zwei Läufe gleich“: Lauf a gegen Lauf b, `imagediff --tolerance 0 --max-bad-percent 0`.
- Aufgenommen mit bis zu 12 Spielen gleichzeitig. Bei tournament-city war ein dritter Kontroll-Lauf in derselben Runde bei allen 8 Bildern gleich.

| Kombination | Was es ist (gekürzt) | Prüfstelle | Pixel anders ohne sie | zwei Läufe gleich |
|---|---|---|---|---|
| `000184b3` | Alpha-Mischen, ohne Cull | tournament-city `2407,3169,5400,12741,12818` | 3.435 / 3.409 / 6.953 / 22.325 / 42.781 | ja |
| `00014433` | Addieren (ONE/ONE), ohne Cull | tournament-city `5400,12715,12741,12818` | 11.938 / 2.750 / 27.416 / 420 | ja |
| `0001441b` | deckend, ohne Cull | tournament-city `2407,12818` | 13 / 31 | ja |
| `010984b3` | Alpha-Mischen, Detail-Alpha DETAIL | tournament-city `1641,2407,3169` | 2.451 / 2.621 / 627 | ja |
| `000884b3` | Alpha-Mischen, ohne Textur | tournament-city `5400,12715` | 38 / 668 | ja |
| `00094013` | ONE/ZERO, schreibt keine Tiefe, Verlauf DISABLE | seaside-mutiny `152,156,160` (all-maps); md_gla03 `66,70` | 68.759 / 68.750 / 68.785; 109.745 / 109.744 | ja |
| `00084632` | Tiefe EQUAL, Addieren, Nebel SCALE_FRAGMENT, ohne Textur | acht-farben-2 `12300,12509` | 113 / 138 | ja |
| `0049441b` | deckend, Detail-Farbe ADD | free-fire-zone `142,146,150` (all-maps) | 2.207 je Bild | ja |
| `004984b3` | Alpha-Mischen, Detail-Farbe ADD | free-fire-zone `142,146,150` (all-maps) | 2.886 je Bild | ja |
| `00214433` | Addieren, ohne Cull, Detail-Farbe SCALE | manic-aggression `175,180` (all-maps) | 165 je Bild | ja |
| `000884bb` | Alpha-Mischen, schreibt Tiefe, ohne Textur | md_gla02 `92,96` (all-maps-campaign) | 1 je Bild | ja |
| `0000441b` | deckend, ohne Textur, ohne Cull | gezeichnet in tournament-city (6.971 Frames) und lights-out (1–363) | 0 bei tournament-city `2407,9820` und lights-out `120,240,300,360` | – |
| `00084633` | wie `00084632`, aber Tiefe LEQUAL | gezeichnet in tournament-city 4.061–4.738 (30 Frames) und acht-farben | 0 bei `4061,4065,4070,4730` | – |
| `0005451b` | deckend, **Nebel an**, Alpha-Test, ohne Cull | nur seaside-mutiny 102–111, 1 Aufruf je Frame | 0 bei `102`–`111` | – |
| `00294433` | Addieren, Detail-Farbe SCALE | nur Kampagnenkarten (hovercraft, md_gla03, md_usa02 …) | 0 bei hovercraft `105,112,120`, md_gla03 `82,86,90` | – |

Was beim Suchen auffiel:
- **Unter Last weicht tournament-city an späten Frames ab.** Frame 9995 war in einer Runde mit 12 Spielen gleichzeitig zwischen a und b 54.382 Pixel anders. Die Frames oben waren in beiden Runden gleich. Grund ist wohl die dynamische Detailstufe ([[Technik-Fallen]]).
- **Kampagnenkarten sind teils nicht wiederholbar.** md_chi05_intro und md_usa02 weichen schon zwischen a und b ab (Ladebildschirm, siehe [[Plan/DirectX11]], Werkzeuge). Für `000884bb` ist deshalb md_gla02 genommen.
- **Vier Kombinationen werden gezeichnet, ohne dass man es im Bild sieht** (letzte vier Zeilen). Prüfbar sind sie nur über die Zählung, also über den Vergleich der Zeichenzustände.
- **`0005451b` hat das Nebel-Bit an.** Ob D3D-Nebel dabei wirklich gezeichnet wird, ist nicht gemessen (laut Code schaltet die Szene ihn nie ein).

## Abziehbilder (neue Aufgabe 2, 2026-12-08): kommen in Zero Hour nicht vor
- **Im Code:** Eine `DecalMeshClass` entsteht nur in `MeshClass::Create_Decal`. Dafür braucht es einen `DecalGeneratorClass` aus einem `DecalSystemClass` (`Lock_Decal_Generator`). Weder `GameEngine` noch `GameEngineDevice` legen je ein `DecalSystemClass` an oder rufen `Create_Decal` auf. Das tun nur `composite.cpp`, `hlod.cpp` und `mesh.cpp` innerhalb von WW3D2, die es weiterreichen. `w3d_file.h` kennt keinen Abziehbild-Block, Modelle bringen also keine mit.
- **Gemessen:** In allen 159 Läufen der Zählung oben (Replays, alle 62 Mehrspieler- und 85 Kampagnenkarten, Hauptmenü) zählt der Patch **0 angelegte `DecalMeshClass`** und keinen Frame, in dem `Render_Decal_Meshes` etwas zu zeichnen hat. Der Schalter `ZH_TEST_DECALS_OFF` hat deshalb nichts zum Weglassen.
- **Nicht zu verwechseln mit:**
  - den „decals“ im Spiel-Code: Das sind die Textur-Schatten und Bodenmarken (`W3DProjectedShadow`, `W3DShadow`), ein eigener Weg.
  - `GRADIENT_DISABLE`: Das steht im Code als „OpenGL ‚decal‘ texture blend“ und ist ein Shader-Wert, kein Abziehbild.
- **Wodurch könnten Abziehbilder entstehen?** Nur durch neuen Code, der ein `DecalSystemClass` anlegt. Weder eine INI noch ein Modell kommt an diesen Weg heran, also auch keine Mod. Für den Umbau heißt das: `Render_Decal_Meshes` mit `ZBIAS 8` ist im Spiel toter Code, ein Prüfbild gibt es nicht.

## 16-Bit-Texturen und Textur-Formate (neue Aufgabe 4, 2026-12-08)
**Kann das Spiel Texturen in 16 Bit laden?** Ohne Code-Änderung nur in Notfällen.
- `Options.ini` hat keinen Eintrag für die Bit-Tiefe, die Befehlszeile hat keinen Schalter, die Detailstufe ändert sie nicht.
- `W3DDisplay::init` setzt die Textur-Bit-Tiefe auf die Bit-Tiefe der Anzeige, und die ist 32. 16 Bit gibt es nur in zwei Fällen:
  - wenn das Gerät mit 32 Bit nicht entsteht (zweiter Versuch, „Voodoo“);
  - wenn im Fenster der Desktop selbst 16 Bit hat (`Get_Device_Resolution`, dann wird in `Get_Valid_Texture_Format` A8R8G8B8 zu A4R4G4B4 und X8R8G8B8 zu R5G6B5).
- Den Desktop auf 16 Bit zu stellen habe ich nicht versucht. Das wäre eine Windows-Einstellung, über den Kompatibilitätsmodus „Reduzierter Farbmodus“.
- Nebenbei: `DEFAULT_TEXTURE_BIT_DEPTH` ist 16. Bis `W3DDisplay` die 32 setzt, steht die Textur-Bit-Tiefe also auf 16 (der Patch meldet direkt nach dem Gerätestart `texbits=16`). Texturen, die vor dieser Zeile angelegt werden, kämen als 16 Bit heraus.

**Prüfbilder mit 16 Bit über einen lokalen Schalter:** `ZH_TEST_TEXBITS=16` im selben Patch setzt nach dem Start `Set_Texture_Bitdepth(16)`.
- `messung1` `300,900,1800,3600`: zwei Läufe mit 16 Bit gleich (4 von 4).
- Gegen 32 Bit (dieselbe exe ohne Schalter) sind **177.615–177.772 Pixel anders (19,3 %)**, in allen vier Bildern fast gleich viel. Betroffen sein können nur die unkomprimierten Formate (A8R8G8B8 → A4R4G4B4, X8R8G8B8 → R5G6B5). DXT bleibt DXT.
- Die exe mit Patch, aber ohne Schalter, zeichnet genau wie die saubere `39d7c3abe` (0 Pixel).
- Es wurde keine Options-Datei geändert.

**Welche Textur-Formate vorkommen** (alle 159 Läufe, Anzahl angelegter Texturen; `texload` = aus Datei geladen, Quelle → angelegt):

| Format | Anzahl | Woher |
|---|---|---|
| DXT1 → **DXT2** | 41.654 | DDS-Dateien. **Auf NVIDIA schaltet `DX8Caps::Vendor_Specific_Hacks` DXT1 ab** („DXT1 is broken on NVidia hardware“), `Get_Valid_Texture_Format` nimmt dann DXT2. Auf AMD bleibt es DXT1. Die DX8-Referenzbilder sind also je nach Karte mit anderem Format entstanden |
| DXT5 | 42.101 | DDS-Dateien |
| DXT3 | 3 | DDS, nur Hauptmenü, acht-farben, tournament-city |
| A8R8G8B8 | 3.450 | u. a. TGA mit Alpha (1.479 Ladevorgänge) und 318 Renderziele (Pool Default) |
| X8R8G8B8 | 548 | TGA ohne Alpha (R8G8B8 → X8R8G8B8, 381 Ladevorgänge) |
| A4R4G4B4 | 171.492 | fast alles Schrift (`render2dsentence.cpp`, `font3d.cpp`), dazu Radar und eine weiße 1×1-Textur |
| A1R5G5B5 | 318 | Gelände (`TerrainTex.cpp`), 2 je Lauf |
| R5G6B5 | 159 | 1 je Lauf (Anleger nicht einzeln zugeordnet; im Code legen `W3DRadar.cpp` und `W3DDisplay.cpp` R5G6B5 an) |

Nicht vorgekommen: L8, A8, P8, A8L8, die Bumpmap-Formate und DXT4. Ein Format, das die Karte nicht kann, kam auf NVIDIA nur bei DXT1 vor.

EOF

## Sortier-Renderer (neue Aufgabe 3, 2026-12-08 tags)
Vorarbeit für `sortingrenderer.cpp`. Gezählt auf dem zweiten PC (RTX 3060) mit `dx11` `39d7c3abe` + [[Werkzeuge/sort-modell-zaehl-test.patch]] (nur lokal, nie einchecken; enthält den Shader-Zählpatch).
- Jede Aufrufstelle von `SortingRendererClass::Insert_Triangles` setzt vor dem Aufruf eine Marke.
  - `ZH_TEST_SHADERBITS=<Datei>` zählt `sort <Marke>`.
  - `ZH_TEST_TRACKSORT=1` schreibt jeden Logik-Frame mit dieser Marke.
  - `ZH_TEST_SKIPSORT=<Marke>` lässt die Aufrufe weg.
- Es sind **160 Läufe**: die 159 der Shader-Zählung und dazu messung-wasser bis 4.800.

| Marke | Aufrufer | Aufrufe | Läufe | Frames mit | Prüfstelle | Pixel anders ohne ihn | a = b |
|---|---|---|---|---|---|---|---|
| `modell` | `DX8PolygonRendererClass::Render_Sorted` (Modelle mit `SORT`-Flag, aus `dx8renderer.cpp`) | 733.291 | 152 | 88.080 | messung1 `8826,8830`; messung-wasser `4467` | 1.340 / 1.359; 3.208 | ja |
| `punkte` | `PointGroupClass::Render` (`pointgr.cpp` Zeile 611, Partikel als Punkte) | 354.419 | 149 | 105.679 | messung1 `403,1825,6382` | 1.363 / 436 / 46.346 | ja |
| `streak` | `StreakRendererClass` (`streakRender.cpp`, Partikel-Schweife) | 174.701 | 18 | 26.310 | emp-patriot `6729,6819`; messung-wasser `4504` | 6.920 / 7.628; 6.396 | ja |
| `segline` | `SegLineRendererClass` (`seglinerenderer.cpp`, Linien aus Segmenten: Laser, Strahlen) | 168.525 | 7 | 12.243 | messung1 `403`; emp-patriot `6729`; messung-wasser `2684` | 2.423; 12.483; 2.541 | ja |
| `pktzwei` | `PointGroupClass::RenderVolumeParticle` (`pointgr.cpp` Zeile 1497, Volumen-Partikel) | 34.728 | 9 | 2.380 | textur-schatten `8860` | 5.020 | ja |
| `dynamesh` | `DynamicMeshClass::Render` (2 Stellen) | 0 | 0 | – | – | – | – |
| `ring` | `RingRenderObjClass::Render` | 0 | 0 | – | – | – | – |
| `kugel` | `SphereRenderObjClass::Render` | 0 | 0 | – | – | – | – |
| `linie` | `LineGroupClass::Render` (`linegrp.cpp`) | 0 | 0 | – | – | – | – |
| `box` | `BoxRenderObjClass` über `DX8Wrapper::Draw_Triangles` mit Sortier-Puffer | 0 | 0 | – | – | – | – |

- Die Spalte „Pixel anders ohne ihn“ gibt die Werte in derselben Reihenfolge wie die Frames der Prüfstelle an.
- Alle Prüfstellen: a gegen b mit `imagediff --tolerance 0 --max-bad-percent 0` gleich (13 von 13 Bildern).
  - Aufgenommen mit 6 Spielen gleichzeitig. Jeder Lauf hat die Stufenwechsel der dynamischen Detailstufe mitgeschrieben (siehe [[Technik-Fallen]]).
  - In messung1 wechselt sie bei a und b an denselben Stellen (2638, 5456, 7253, 8127 …).
- Außerhalb der Marken kam nichts an (`unbekannt` = 0). `DX8Wrapper::Draw_Triangles` mit Sortier-Puffer wird also nur von `boxrobj` erreicht.
- **Die fünf Aufrufer, die nie vorkommen, und wodurch sie entstehen könnten:**
  - `ring`, `kugel` und `box` entstehen nur aus Blöcken in W3D-Modellen (Prototypen in `ringobj.cpp`, `sphereobj.cpp`, `boxrobj.cpp`; im Spiel-Code legt sie niemand an).
    - Ring und Kugel gehen nur dann in den Sortierer, wenn ihr Shader mischt.
    - Box-Objekte sind in Modellen meist Kollisionskästen und werden nicht gezeichnet.
    - Eine Mod mit solchen Modellen könnte sie auslösen.
  - `linie` entsteht in `part_buf.cpp`: W3D-eigene Partikel-Emitter in Modellen mit Linien-Darstellung. Die Partikel von Zero Hour laufen über das eigene Partikelsystem (`punkte`, `streak`).
  - `dynamesh` entsteht nur in `shattersystem.cpp` (Zersplittern von Modellen). Das benutzt das Spiel nicht.
- **Auffällig:** Die Marke `punkte` kommt im Hauptmenü und auf fast allen Karten vor. `pktzwei` (Volumen-Partikel) kommt nur im Hauptmenü, auf textur-schatten und auf 7 Kampagnenkarten vor.

## Modelle (neue Aufgabe 4, 2026-12-08 tags)
Vorarbeit für `dx8renderer.cpp`. Gleicher Patch und gleiche 160 Läufe wie beim Sortier-Renderer. In `DX8MeshRendererClass` (bei `Get_ObjectScale`/`Get_Alpha_Override`) wird jedes Modellteil einem Fall zugeordnet und mit Namen gezählt (`modell <Fall>`, `modellname <Fall> <Name>`). `ZH_TEST_TRACKMODEL=1` schreibt die Frames, `ZH_TEST_SKIPMODEL=<Fall>` lässt die Teile weg.

| Fall | Was der Code tut | Aufrufe | Läufe | Prüfstelle | Pixel anders ohne ihn | a = b |
|---|---|---|---|---|---|---|
| `ausblenden-alphatest` | Deckkraft < 1, Shader mit Alpha-Test: Material-Deckkraft = Wert, `ALPHAREF` = 0x60 × Wert | 15.885 | 9 | messung1 `6382,8658` | 6.207 / 18.609 | ja |
| `ausblenden-ohnetest` | Deckkraft < 1, ohne Alpha-Test: Material-Deckkraft, Shader auf SRC_ALPHA/INV_SRC_ALPHA | 17.819 | 20 | messung1 `6382,8651,8658` | 2.917 / 134 / 12.157 | ja |
| `ausblenden-additiv` | Deckkraft < 1 bei additivem Modell: Diffus statt Deckkraft | 0 | 0 | – | – | – |
| `ausblenden-sortiert` | Deckkraft < 1, aber das Modell ist sortiert: **das Ausblenden wird nicht angewendet** (Sortier-Weg kennt es nicht) | 60 | 3 | – (acht-farben-2 10683–12445, je 2 Teile) | nicht gemessen | – |
| `material-uv` | `USER_DATA_MATERIAL_OVERRIDE` mit Linear-Offset-Mapper: eigene UV-Verschiebung | 320.235 | 65 | messung1 `6382` | 2.092 | ja |
| `material-ohneuv` / `material-sortiert` | Ersatz ohne passenden Mapper bzw. bei sortiertem Modell | 0 | 0 | – | – | – |
| `skaliert` | `Get_ObjectScale() != 1`: Normalen werden normiert | 0 | 0 | – | – | – |

- Die Spalte „Pixel anders ohne ihn“ gibt die Werte in derselben Reihenfolge wie die Frames der Prüfstelle an.
- Bild gegen Lauf a; Lauf a gegen b gleich (5 von 5). An den übrigen messung1-Frames (`403,1825` und teils `8651`) ändert das Weglassen nichts.
- **Ausblenden kommt von `Drawable::getEffectiveOpacity()`** (`W3DScene.cpp`, `rinfo.alphaOverride`), also Tarnung (`StealthUpdate`) und Ein-/Ausblenden (`Drawable::setDrawableOpacity`).
  - Gesehen: getarnte Einheiten und Gebäude, z. B. `UBSTINGERS` (Stinger-Stellung), `UBUNDTUNN` (Tunnel), `AVSPYDRONE` (Spionagedrohne), `AVSENTRY` (Sentry-Drohne), `NVLOUTPOST`, `AIHERO`/`NIHERO` (Helden, Tarnung), `UISABOTR`, `NIHCKR` (Hacker), `UISMSD`.
  - Mit Alpha-Test: `UBUNDTUNN.DIRT`, `UBSTINGERS.OILTANK01`/`PLANE01`, `AIPFDR_SKN`.
- **Material-Ersatz** setzen nur `W3DTankDraw`/`W3DTankTruckDraw` (Ketten-Laufbänder, UV-Verschiebung je Fahrt) und `W3DGhostObject` (eingefrorene Gebäude im Nebel).
  - Gesehen wurden nur Ketten: `*.TREADSL01`/`TREADSR01` von Laser-Panzer, Leopard (Crusader), Bulldozer, Thunderbolt, Quad-Kanone, Gattling, Dragon, Paladin, Overlord, Inferno, Nuke-Kanone … in 65 Läufen.
  - Die Nebel-Platzhalter würden ebenfalls als `material-uv` zählen, kamen aber in keinem Lauf vor.
- **Skaliert kommt nie vor.**
  - W3D-Modelle werden beim Laden fest umgerechnet (`W3DAssetManager::Create_Render_Obj`, `Scale()` und eigener Prototyp).
  - `Set_ObjectScale` setzen nur `W3DModelDraw`, `W3DDefaultDraw` und `W3DDebrisDraw` (Zufalls-Größe `getInstanceScale`), `W3DPropBuffer` und Granny-Modelle. Das geschieht auf dem ganzen Render-Objekt, die einzelnen Modellteile behalten 1.
  - Der Normalen-Weg in `dx8renderer.cpp` greift deshalb nur bei einem einzelnen Mesh als Render-Objekt mit eigener Skalierung, und das kam in 160 Läufen nicht vor.

## Farbmaske im Gelände (Aufgabe 1, 2026-12-08 abends)
Vorarbeit für den Umbau von `BaseHeightMap`, `HeightMap` und `FlatHeightMap`. Gezählt auf dem zweiten PC (RTX 3060) mit `dx11` `ff3bb441a` + lokalem Zählpatch `gelaende-zaehl-test.patch` (nur lokal, liegt in `D:\ZH-Messung\werkzeuge`, nie einchecken).
- An jeder Stelle mit `D3DRS_COLORWRITEENABLE` steht eine Marke, dazu jede Zeichnung des Ufers.
- `ZH_TEST_TERRAINCOUNT=<Datei>` schreibt je Logik-Frame die Marken, Back-Buffer-Format, weichen Wasserrand und die Geländeart.
- `ZH_TEST_SKIPSHORE=1` lässt das Ufer-Alpha des Spiels weg. `ZH_TEST_TERRAINALPHA=1` lässt das Gelände alle Kanäle schreiben statt nur RGB.
- Gezählt wurde in denselben **160 Läufen** wie beim Sortier-Renderer, 12 gleichzeitig, alle mit Exit 0 (17 Minuten).

| Marke | Stelle | Aufrufe | Läufe | Frames mit | Prüfstelle | Pixel anders ohne sie | a = b |
|---|---|---|---|---|---|---|---|
| `ufer-start` / `ufer-ende` | `renderShoreLinesSorted` (Spiel): nur Alpha an, am Ende wieder RGB (Zeile ~2511 / ~2793) | je 82.521 | 127 | 82.521 | messung-wasser `2400,3600,4800` | 7.843 / 6.247 / 820 | ja |
| `ufer-zeichnung` | Zeichnungen mit nur Alpha in `renderShoreLinesSorted` | 73.029 | 127 | 47.924 | wie oben | – | – |
| `ufer-abbruch` | vorzeitiger Ausstieg bei `!ib` oder `!vb` (Zeile ~2529) | 0 | 0 | – | – | – | – |
| `ufer-wb-start` / `-abbruch` / `-ende` / `-zeichnung` | `renderShoreLines`, Weg nur für den WorldBuilder (Zeile ~2325 / 2341 / 2450) | 0 | 0 | – | – | – | – |
| `gelaende-ohnealpha-normal` | `HeightMap.cpp` (Zeile ~2013): Gelände schreibt kein Alpha, nur bei Back-Buffer `A8R8G8B8` | 148.446 | 160 | 148.446 | messung-wasser `2400,3600,4800` (mit allen Kanälen statt RGB) | 88.076 / 39.569 / 3.216 | ja |
| `gelaende-ohnealpha-flach` | `FlatHeightMap.cpp` (Zeile ~542), dasselbe für das flache Gelände | 0 | 0 | – | – | – | – |

- **Zustände:** In allen 160 Läufen war der Back-Buffer `A8R8G8B8`, der weiche Wasserrand an und das Gelände `HeightMap`, also das normale. Mit `-captureFrames` gilt die Detailstufe VeryHigh, mit weichem Wasserrand. Das flache Gelände zeichnet in keinem Lauf.
- **Gegenprobe Haupt-PC:** Nur-Alpha-Zeichnungen in messung-wasser 4.947 (Haupt-PC rund 4.900), im Menü 9.148 (rund 9.100), in messung1 keine. Das passt. messung1 hat kein Ufer (`m_numShoreLineTiles` = 0), dort läuft `renderShoreLinesSorted` gar nicht bis zur Farbmaske.
- `ufer-start` läuft auch ohne Zeichnung (82.521 Starts, 47.924 Frames mit Zeichnung): Das Ufer liegt außerhalb des Bildes, die Maske wird trotzdem gesetzt und zurückgesetzt.
- **Ufer-Alpha wirkt nur auf stehendes Wasser.**
  - Winding River zeichnet das Ufer-Alpha in jedem Frame (4.874 Zeichnungen). Ohne Ufer-Alpha ändert sich dort trotzdem kein Pixel (`600,900,1500,2400`), ebenso mit Gelände-Alpha.
  - Den Ziel-Alpha liest nur die Wasserfläche (`W3DWater`), nicht der Fluss.
  - messung1 (kein Wasser): ohne Ufer und mit Gelände-Alpha 0 Pixel anders.
- **Nur RGB im Gelände ist in den Läufen doppelt gesetzt.** Den Aufruf einfach wegzulassen ändert kein Bild (erster Versuch, alle Prüf-Frames 0 Pixel): Die Maske steht vom Ende des Ufer-Durchgangs im Frame davor noch auf RGB.
  - Sichtbar wird die Stelle erst, wenn man dort alle Kanäle erzwingt. Dann schreibt das Gelände seinen Alpha, und die Wasserfläche mischt anders (messung-wasser oben, 88.076 Pixel).
  - Für den Umbau heißt das: Die Gelände-Maske muss gesetzt bleiben, auch wenn das Bild ohne sie heute gleich aussieht. Sonst hängt das Ergebnis an der Reihenfolge.
- **Nie vorkommende Marken, und wodurch sie entstehen könnten:**
  - `ufer-wb-*`: nur, wenn `TheGlobalData->m_isWorldBuilder` gesetzt ist, also im WorldBuilder.
  - `ufer-abbruch`: nur, wenn ein dynamischer Puffer sich nicht sperren lässt (Gerät verloren oder Speicher voll).
  - `gelaende-ohnealpha-flach`: nur mit dem flachen Gelände (Test-Schalter `ZH_TEST_FLAT=3` aus `terrain-test.patch`, siehe [[Plan/DirectX11]], Werkzeuge).
  - Ein anderer Back-Buffer als `A8R8G8B8` (z. B. 16 Bit) schaltet Ufer-Alpha und Gelände-Maske ab. Das gibt es nur per Test-Schalter, siehe 16-Bit-Abschnitt.

## Drahtgitter im Gelände (Aufgabe 2, 2026-12-08 abends)
`HeightMap.cpp` Zeile ~1939–1975 (`doMultiPassWireFrame`). Gleicher Zählpatch und gleiche 160 Läufe. Marken: `draht-alphamaske` (`SCENE_PASS_ALPHA_MASK`), `draht-clearline` (`EXTRA_PASS_CLEAR_LINE`), `draht-textur`, `draht-textur-zusatzpass` (mit Zusatz-Durchgang, früher Ausstieg), `draht-ohnetextur` (Texturfaktor `0xff808080`, danach `0xff008000`).
- **Alle Marken 0, in keinem der 160 Läufe.**
- **Wodurch der Weg entstehen kann** (gelesen):
  - `EXTRA_PASS_CLEAR_LINE` setzt nur `W3DView` bei `m_isWireFrameEnabled`. Das schaltet nur `set3DWireFrameMode(TRUE)` ein, aus `CommandXlat` bei `MSG_META_DEMO_TOGGLE_BW_VIEW` (erster Druck).
    - Der zweite Druck schaltet den Überblend-Filter `FT_VIEW_CROSSFADE` (`FM_VIEW_CROSSFADE_FB_MASK`) ein. Dessen `preRender` setzt `SCENE_PASS_ALPHA_MASK`.
    - Dieser `case` steht im Block `#if defined(RTS_DEBUG)`. **In der Release-exe gibt es also keinen Weg dorthin.** Kein Kartenskript setzt `FT_VIEW_CROSSFADE`.
  - Im Drahtgitter-Durchgang (`W3DScene.cpp`, `EXTRA_PASS_CLEAR_LINE`) zeichnet die Szene erst die Maske, dann mit `WW3D::Enable_Texturing(false)` das Gitter.
    - Der Weg „ohne Texturen“ (grau, danach grün) ist also der zweite Teil desselben Debug-Drahtgitters.
    - Der Weg „mit Texturen“ gehört zur Maske, auch beim Überblend-Filter.
  - Der WorldBuilder hat ein eigenes Drahtgitter (`wbview3d.cpp`, `m_showWireframe`): `doTextures(false)` und `SceneClass::LINE`. Er nimmt **nicht** diesen Weg.
  - Prüfen ginge nur mit einem Debug-Build (Taste für `DEMO_TOGGLE_BW_VIEW`) oder einem Test-Schalter, der `set3DWireFrameMode(TRUE)` setzt.

## W3DDisplay: die 52 Aufrufe von `DX8Wrapper::` (Aufgabe 3, 2026-12-08 abends)
Gelesen in `dx11` `ff3bb441a`. **Alle 52 Aufrufe sind Zugriffe auf `DX8Wrapper::stats` und stehen in `#ifdef EXTENDED_STATS`.** Das wird nirgends definiert: `dx8wrapper.h:178` hat `#define no_EXTENDED_STATS`, und auch die Klasse `DX8_Stats` steht nur in diesem Block. Der Code wird in keinem Build übersetzt. Gezählt wurde deshalb nicht, in der exe gibt es nichts zu zählen.

| Funktion | Zeilen | Aufrufe | Wofür |
|---|---|---|---|
| `W3DDisplay::gatherDebugStats` | 1253–1380 (Block `EXTENDED_STATS`) | 48 | Zustandsmaschine für „erweiterte Statistik“: schaltet nacheinander Gelände, Wasser, Objekte, Konsole und Mehraufwand ab (`m_disableTerrain`, `m_disableWater`, `m_disableObjects`, `m_disableConsole`, `m_disableOverhead`), misst die Bildzeit und setzt `m_debugLinesToShow`, `m_sleepTime`, `m_showingStats` |
| `W3DDisplay::drawDebugStats` | 1706–1712 | 2 | liest `m_debugLinesToShow` (wie viele Zeilen der Statistik gezeigt werden) |
| `W3DDisplay::draw` | 2000–2005, 2250–2254 | 2 | `m_showingStats = false`, wenn die Statistik aus ist; `goto AGAIN` bei `m_disableOverhead` (Bild ohne Mehraufwand wiederholen) |

- Felder: `m_debugLinesToShow` 10, `m_disableConsole` 8, `m_disableOverhead` 8, `m_disableObjects` 7, `m_disableTerrain` 7, `m_disableWater` 7, `m_showingStats` 3, `m_sleepTime` 2.
- **Passende `Renderer::`-Funktion: keine.** `Renderer.h` hat keine Statistik-Schalter. Die Leser sitzen ebenfalls nur in `EXTENDED_STATS`-Blöcken: `dx8wrapper.cpp` (`Sleep(m_sleepTime)`), `W3DScene.cpp` und `BaseHeightMap.cpp` (`m_disableObjects`), `W3DInGameUI.cpp` (`m_disableConsole`), `HeightMap.cpp` (`m_disableTerrain`).
- Der Block würde mit `EXTENDED_STATS` vermutlich nicht einmal übersetzen, z. B. `static samples = 0;` ohne Typ in `W3DDisplay::draw`.
- Vorschlag (Entscheidung Haupt-PC): Alle `EXTENDED_STATS`-Blöcke als toten Code löschen, statt sie auf `Renderer` umzustellen. Dann fallen alle 52 Zeilen weg, ohne dass ein Bild sich ändern kann.

## Effekte je Prüf-Replay (6g) (Aufgabe 18, Kollege, 2026-12-09 abends, RTX 3060)
Lokaler Zähl-Einbau in der DX8-exe ([[Werkzeuge/effzaehl-apply.py]], nie einchecken; Patch [[Werkzeuge/effzaehl-test.patch]] nicht abgelegt, entsteht neu aus dem Skript). Jede Effekt-Funktion aus [[Werkzeuge/effekte_aus.py]] zählt ihre Aufrufe und die Zeichnungen bis zu ihrem Ende (Begin/Set bis End; `Begin_Scorches` und `Set_Shroud_Colour_Layer` haben kein Ende und zählen bis zum nächsten Effekt-Aufruf; `Draw_*` die Zeichnungen im Aufruf). Gezählte Zeichenstellen: `Draw_User_Primitives`, `Draw_Points`, das Bildschirm-Viereck in `DX8Effects.cpp`, die beiden `DrawIndexedPrimitive` in `dx8wrapper.cpp`. Wasser getrennt: Fluss (`RenderWater_River`) / Fläche und Gitter mit oder ohne Nebel (`water.shroud.texture`). Nebel-Durchgang getrennt nach Aufrufer: Gelände (`HeightMap.cpp`, zusätzliche Material-Durchgänge), Objekte (`W3DShroudMaterialPassClass` außerhalb des Geländes, auch Props), Brücken (`W3DBridgeBuffer.cpp`). `Set_Shroud_Layer` hat nur einen Aufrufer: die Uferwellen (`W3DWaterTracks.cpp:925`). Ablauf [[Werkzeuge/effzaehl-run.ps1]] (11 Replays gleichzeitig, Frames wie `multi-check-11.ps1`), Tabelle [[Werkzeuge/effekt-tabelle.py]].
- **Zwei Läufe je Replay, alle 11 bytegleich**, auf `dx11` `ac32b06c86` und `d6dedd2a4`; beide Stände zählen gleich.
- Zelle: Frames mit Zahl der Zeichnungen in Klammern; „alle (n)“ = in allen Prüf-Frames des Replays, „alle (a–b)“ mit wechselnder Zahl.

| Effekt | messung1 | messung-wasser | bitter-winter | blitze | emp-patriot | lights-out | tournament-city | wellen | winding-river | textur-schatten | acht-farben-2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `Draw_Water Fluss` | – | – | – | alle (9) | – | – | alle (12) | – | alle (2) | – | – |
| `Draw_Water Flaeche mit Nebel` | – | alle (1) | alle (1) | alle (1) | alle (6) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) |
| `Begin_Shroud_Pass Gelaende` | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) |
| `Begin_Shroud_Pass Objekte` | – | alle (2–66) | 1200 (4), 1800 (4), 2100 (32) | 8000 (66) | 5850 (10), 7050 (2) | 300 (22), 2100 (22), 2400 (22), 4200 (24), 5400 (14), 5700 (14) | 2100 (63) | – | 900 (4), 1500 (38), 2100 (8), 2400 (8) | – | – |
| `Begin_Shroud_Pass Bruecken` | alle (2) | alle (6) | – | – | – | – | – | – | alle (4) | – | – |
| `Set_Shroud_Layer (Uferwellen)` | – | alle (921) | – | – | alle (2) | – | – | alle (182) | – | – | – |
| `Set_Shroud_Colour_Layer` | 900 (0), 1800 (0), 7200 (0), 9000 (0) | 600 (0), 1800 (0), 2400 (0), 3000 (0), 3600 (0), 4200 (0), 4800 (0) | alle (0) | 576 (0), 1358 (0), 2136 (0), 8000 (0) | alle (0) | alle (0) | 5100 (0), 5260 (0), 5400 (0) | 80 (0), 100 (0), 120 (0), 160 (0) | 900 (0) | 5400 (0), 6900 (0), 7100 (0), 7500 (0), 7800 (0), 8500 (0), 9000 (0), 9500 (0), 9900 (0) | – |
| `Set_Cloud_Layer` | alle (2) | alle (6) | – | – | – | – | – | – | alle (4) | – | – |
| `Begin_Terrain` | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) | alle (16) |
| `Begin_Road` | alle (1–2) | alle (4) | alle (2–3) | alle (3) | alle (5) | alle (2) | alle (6–10) | alle (2–4) | alle (1) | alle (2) | alle (1) |
| `Begin_Scorches` | 5400 (1), 7200 (1), 9000 (1) | – | – | 6340 (1), 7000 (1), 8000 (1) | 6000 (1), 6750 (1), 7050 (1), 7800 (1) | – | 6900 (1), 9900 (1), 10200 (1), 11400 (1), 12600 (1), 13500 (1) | alle (1) | – | 6900 (1), 7100 (1), 7500 (1), 7800 (1), 8500 (1), 9000 (1), 9500 (1), 9900 (1) | 10195 (1), 12300 (1), 12509 (1), 12760 (1), 14023 (1) |
| `Reset_Terrain_Stages` | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) |
| `Begin_Water_Edge_Alpha` | – | alle (1) | 900 (0), 2100 (1) | alle (0–1) | alle (0) | – | alle (0–1) | alle (0–21) | alle (2) | alle (0–1) | – |
| `Write_Colour_Without_Alpha` | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) |
| `Draw_Screen_Fade` | – | – | – | 576 (1), 1358 (1), 2136 (1) | – | – | – | – | – | – | – |
| `Begin_Point_Sprites` | – | – | alle (8) | alle (4) | – | alle (8) | – | – | alle (4) | – | – |
| `Draw_Grayscale_2D` | 3600 (1), 5400 (1), 9000 (1) | 4200 (2) | – | 6340 (1), 7000 (1), 8000 (1) | – | – | 3300 (2) | – | – | 1550 (1), 6900 (2), 7500 (2), 7800 (2) | – |
| `Begin_Smudges` | – | – | – | – | – | – | – | – | – | 7100 (1), 7500 (1), 7800 (1), 8500 (1), 9000 (1), 9500 (1), 9900 (1) | – |
| `Begin_Trees` | 900 (1), 1800 (1), 7200 (1), 9000 (1) | 600 (1), 1800 (1), 2400 (1), 3000 (1), 3600 (1), 4200 (1), 4800 (1) | alle (1) | 576 (1), 1358 (1), 2136 (1), 8000 (1) | alle (1) | alle (1) | 5100 (1), 5260 (1), 5400 (1) | 80 (1), 100 (1), 120 (1), 160 (1) | 900 (1) | 5400 (1), 6900 (1), 7100 (1), 7500 (1), 7800 (1), 8500 (1), 9000 (1), 9500 (1), 9900 (1) | – |
| `Draw_Trees` | 900 (1), 1800 (1), 7200 (1), 9000 (1) | 600 (1), 1800 (1), 2400 (1), 3000 (1), 3600 (1), 4200 (1), 4800 (1) | alle (1) | 576 (1), 1358 (1), 2136 (1), 8000 (1) | alle (1) | alle (1) | 5100 (1), 5260 (1), 5400 (1) | 80 (1), 100 (1), 120 (1), 160 (1) | 900 (1) | 5400 (1), 6900 (1), 7100 (1), 7500 (1), 7800 (1), 8500 (1), 9000 (1), 9500 (1), 9900 (1) | – |
| `Set_Stencil` | 300 (101), 900 (135), 3600 (61), 5400 (171), 7200 (126), 9000 (174) | alle (184–249) | 300 (61) | alle (80–214) | alle (42–86) | 300 (61) | 2100 (130), 3300 (273), 5100 (68), 5260 (84), 5400 (68), 6900 (325), 9900 (141), 10200 (156), 11400 (45), 12600 (77) | 60 (47), 160 (47) | – | 1550 (133), 5400 (310), 6900 (215), 7100 (236), 7500 (40), 7800 (53), 8500 (239), 9000 (231), 9900 (45) | alle (161–212) |
| `Draw_Occluded_Colour` | 300 (1), 900 (1), 3600 (1), 5400 (2), 7200 (1), 9000 (1) | alle (1) | 300 (1) | alle (1) | alle (1–2) | 300 (1) | 2100 (1), 3300 (1), 5100 (2), 5260 (2), 5400 (2), 6900 (1), 9900 (2), 10200 (2), 11400 (2), 12600 (2) | 60 (1), 160 (1) | – | 1550 (1), 5400 (1), 6900 (1), 7100 (1), 7500 (2), 7800 (2), 8500 (1), 9000 (2), 9900 (2) | alle (1–3) |
| `Begin_Shadow_Volumes` | alle (0–278) | alle (238–406) | alle (0–54) | alle (94–332) | alle (80–142) | alle (0–58) | alle (72–420) | alle (4–68) | alle (0–22) | alle (46–464) | alle (200–264) |
| `Set_Shadow_Volume_Back_Faces` | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) | alle (0) |
| `Draw_Shadow_Fill` | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) | alle (1) |
| `Draw_Points` | – | – | alle (8) | alle (4) | – | alle (8) | – | – | alle (4) | – | – |
| `Draw_User_Primitives` | alle (1–3) | alle (2) | alle (1–2) | alle (2) | alle (2–3) | alle (1–2) | alle (1–3) | alle (1–2) | alle (1) | alle (1–3) | alle (2–4) |

Frames je Replay: messung1 300,900,1800,3600,5400,7200,9000; messung-wasser 600,1200,1800,2400,3000,3600,4200,4800; bitter-winter 300,900,1200,1800,2100; blitze 576,1358,2136,6340,7000,8000; emp-patriot 3600,3750,5850,6000,6750,7050,7800; lights-out 300,2100,2400,4200,5400,5700,6000; tournament-city 2100,3300,5100,5260,5400,6900,9900,10200,11400,12600,13500; wellen 60,80,100,120,140,160; winding-river 600,900,1500,2100,2400; textur-schatten 1550,5400,6900,7100,7500,7800,8500,9000,9500,9900; acht-farben-2 5648,10195,12300,12509,12760,14023

End-Funktionen genau in den Frames ihres Anfangs (ohne eigene Zeichnungen): `End_Shroud`, `End_Cloud_Layer`, `End_Terrain`, `End_Road`, `End_Water_Edge_Alpha`, `End_Point_Sprites`, `End_Smudges`, `End_Trees`, `Disable_Stencil`, `End_Shadow_Volumes`

Nirgends: `Draw_Water Flaeche ohne Nebel`, `Draw_Water_Grid ohne Nebel`, `Draw_Water_Grid mit Nebel`, `Begin_Shroud_Pass (anderer Aufrufer)`, `Begin_Mask_Pass`, `End_Mask_Pass`, `Begin_Flat_Terrain`, `Draw_Monochrome`, `Draw_Cross_Fade`, `Draw_Motion_Blur`, `Fill_Screen_Alpha`, `Begin_Terrain_Particles`, `End_Terrain_Particles`, `Create_Tree_Shader`, `Begin_Scene_Pass`, `End_Scene_Pass`, `Begin_Wireframe_Terrain`, `End_Wireframe_Terrain`, `Begin_Projected_Shadow`, `End_Projected_Shadow`

**Was das für 6g heißt:**
- `Create_Tree_Shader` läuft nur beim Laden, nie in einem Prüf-Frame (Bäume selbst: `Begin_Trees` in 10 Replays).
- Wasserfläche ohne Nebel und das Wasser-Gitter kommen nicht vor, Textur-Schatten (`Begin_Projected_Shadow`) auch nicht: textur-schatten zeichnet sie nur mit der Mod ([[#Textur-Schatten als Mod (Aufgabe 2, 2026-12-07; seit der Reparatur `47cd3c4fd` prüfbar)|oben]]), die Zählung lief ohne.
- Wolkenschatten (`Set_Cloud_Layer`) nur auf Brücken in messung1, messung-wasser, winding-river; Uferwellen mit Nebel nur in messung-wasser, emp-patriot, wellen; Schnee (`Draw_Points`) in bitter-winter, blitze, lights-out, winding-river; Smudges nur textur-schatten ab 7100; `Draw_Screen_Fade` nur blitze 576/1358/2136.
- Fehlende Prüfstellen nimmt Aufgabe 19 auf.

### Fehlende Prüfstellen (Aufgabe 19, Kollege, 2026-12-09 abends): im Gefecht nicht erreichbar
**Die in Aufgabe 19 besonders genannten Fälle sind schon in Prüf-Frames** (Tabelle oben): Brücke mit Wolkenschatten (`Set_Cloud_Layer`, messung1, messung-wasser, winding-river), Uferwellen mit Nebel (`Set_Shroud_Layer`, messung-wasser, emp-patriot, wellen), Bäume mit Nebel (`Set_Shroud_Colour_Layer`, 10 Replays), Volumen-Schatten bei Tag (`Begin_Shadow_Volumes` mit Zeichnungen in allen 11). **Neue Replays sind darum nicht aufgenommen.** Alle Effekte, die in keinem Prüf-Frame vorkommen, sind mit Original-Karten und Original-INI im Gefecht oder Mehrspieler **nicht erreichbar** (geprüft im Code, in `INIZH.big`, `PatchINI.big`, den 116 Karten aus `MapsZH.big` und `SkirmishScripts.scb`/`MultiplayerScripts.scb`):

| Effekt | Bedingung (Code) | Warum nicht im Gefecht |
|---|---|---|
| `Draw_Water_Grid` | `TerrainLogic.cpp:1098` Wegpunkt `WaveGuide1`, ab `:1129` Kartenname in `VertexWaterAvailableMaps1–4` | Liste: nVidiaDemo, CHI03, GLA01, USA06 (Generals-Kampagne); keine ZH-Karte hat `WaveGuide1` |
| `Draw_Water` Fläche ohne Nebel | `W3DWater.cpp:144-151`, Nebel-Textur fehlt nur ohne Shroud (`ShroudOn=No`, `BaseHeightMap.cpp:300`) | Original `ShroudOn = Yes`; `-noshroud` nur im Debug-Build |
| `Begin_Mask_Pass`, `Begin_Scene_Pass`, `Draw_Cross_Fade` | nur `ScreenCrossFadeFilter` (`W3DShaderManager.cpp:393`) | nur Debug-Taste (`CommandXlat.cpp:4414`, `RTS_DEBUG`) |
| `Begin_Wireframe_Terrain`, Drahtgitter-Szenendurchgang | `m_isWireFrameEnabled` (`W3DView.cpp:1865`) | nur Debug-Taste |
| `Begin_Flat_Terrain` | `TerrainLOD = AUTOMATIC` (`W3DDisplay.cpp:1815`) | Original `TerrainLOD = DISABLE`; Debug-Build erzwingt flach |
| `Draw_Monochrome` | Skript `CAMERA_BW_MODE_BEGIN` | nur Kampagne (MD_USA01, MD_USA05) |
| `Draw_Motion_Blur`, `Fill_Screen_Alpha` | Skripte `CAMERA_MOTION_BLUR*`; `Fill_Screen_Alpha` dazu mit weichem Wasserrand | nur Kampagne und Generals-Herausforderung (keine Replays) |
| `Begin_Terrain_Particles` | `IsGroundAligned = Conforming` | neuer Wert, nur mit Test-INI (siehe tournament-city) |
| `Begin_Projected_Shadow` | `Shadow = SHADOW_PROJECTION` | Original-INI hat nur `SHADOW_VOLUME` und `SHADOW_DECAL`; nur mit Mod (textur-schatten mit Mod-INI) |
| `Create_Tree_Shader` | beim Laden | nie in einem Bild, kein Effekt auf einem Bild |

- **Prüfen ohne Replay** geht wie bisher über Test-Patches (`grayscale-test.patch`, `fade-test.patch`, `wireframe-test.patch`, `terrain-test.patch` mit `ZH_TEST_FLAT`/`ZH_TEST_NOSHROUD`) und die Mod-INIs (Textur-Schatten, Conforming).
- **Möglich, aber nur mit dem Nutzer:** eine eigene Gefechtskarte im WorldBuilder mit Skripten (Schwarz-Weiß, Zoom-Unschärfe) oder als `GLA01.map` mit `WaveGuide1` (Wasser-Gitter). Kartenskripte laufen in der Logik und wären im Replay.

## Noch offen
- Wasser-Gitter: nur auf Generals-Kampagnenkarten (CHI03, GLA01, USA06), siehe [[Plan/DirectX11]].
