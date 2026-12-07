# Replays für die Prüflücken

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
Gezählt mit `Werkzeuge/occlusion-test.patch` auf `dx11` `4c12252f`, nur lokal gebaut und danach mit `git apply -R` zurückgenommen. Mit `ZH_TEST_OCCLUSION_LOG`, **ohne** `ZH_TEST_OCCLUSION8`. Aufruf wie `frame-compare.ps1`: `-win -xres 1280 -yres 720 -noaudio -nomusic -noFPSLimit -replay … -captureFrames <Liste oben> -captureDir …`. Gezählt wird nur bis zum letzten Bild der Liste, weil sich die exe dort beendet.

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

## Textur-Schatten als Mod (Aufgabe 2, 2026-12-07): noch nicht prüfbar
Versucht auf dem zweiten PC mit Build `4c12252f`:
1. **Lädt das Spiel eine lose INI?** Ja. `Data` im Testordner war eine Junction direkt auf den Steam-Ordner. Deshalb ist es jetzt ein echter Ordner: `Cursors`, `German`, `Movies`, `Scripts`, `WaterPlane` als Junctions, dazu ein eigener Ordner `INI`. Eine `Data\INI\Object\AmericaVehicle.ini` mit einem unbekannten Block ganz oben lässt das Spiel beim Start abbrechen („Uncaught Exception during initialization“). Die Datei wird also gelesen, vor der Version aus `INIZH.big`. Achtung: **Unbekannte Felder innerhalb eines Blocks übergeht der Release-Build still** (`DEBUG_CRASH`), das taugt nicht als Ladetest.
2. **Die Mod-INI:** vollständige Kopie der Datei aus `INIZH.big` (wie Mods es tun; als EA-Datei nicht im Vault), darin nur `Shadow = SHADOW_VOLUME` durch `Shadow = SHADOW_PROJECTION` ersetzt. Für ein selbst gespieltes Gefecht mit dem normalen USA-General: `AmericaVehicle.ini`, Humvee und Crusader. Für die vorhandenen Replays: `SuperWeaponGeneral.ini`, siehe oben.
3. **Sieht man den Schatten?** Nein. Prüffall `bitter-winter.rep`, Bild 300 (Dozer bei Tag vor der Kommandozentrale), `SupW_AmericaVehicleDozer` mit `SHADOW_PROJECTION`: Der Volumen-Schatten des Dozers verschwindet (1.983 Pixel anders), **ein Textur-Schatten wird aber nicht gezeichnet**, der Dozer steht ganz ohne Schatten. Die Bilder 900 und 2100 bleiben bitgleich. Die ältere exe `bddba6f8` liefert dasselbe Bild, Pixel für Pixel. Die Schatten-Commits 4h–4j sind also nicht die Ursache.
4. **Was das Original tut, ist offen.** Die Basis `0e728c77d` ohne `capture.patch` erzwingt beim Aufnehmen noch nicht „Very High“. Dort fehlt in diesem Bild jeder Dozer-Schatten, auch mit `UseShadowVolumes = yes`. Für den Vergleich taugt sie also nicht. **Frage an den Haupt-PC:** Mit der Basis-exe (`0e728c77d` + `capture.patch` + `sky.patch`) einmal `bitter-winter.rep`, Bild 300, mit der Diagnose-INI aufnehmen. So entsteht sie (sie ist eine EA-Datei, deshalb nicht im Vault): `Data\INI\Object\SuperWeaponGeneral.ini` aus `INIZH.big` kopieren. Im Block `Object SupW_AmericaVehicleDozer` die Zeile `Shadow = SHADOW_VOLUME` (Zeile 6621) durch `Shadow = SHADOW_PROJECTION` ersetzen, Zeilenenden CRLF lassen. Als `Data\INI\Object\SuperWeaponGeneral.ini` in den Testordner legen, danach wieder entfernen. Zeigt die Basis einen Textur-Schatten, ist er im Umbau verloren gegangen. Zeigt sie keinen, zeichnet schon das Original ihn nicht. In beiden Fällen hat 4j heute kein Prüfbild dafür.
5. **Nachtrag nach 4j: Auf dem zweiten PC sind Textur-Schatten unsichtbar, auch mit dem Test-Schalter des Haupt-PCs.** Gebaut: `dx11` `45ee65fe2` + `projection-test.patch` (nur lokal). `bitter-winter.rep`, Bilder 300 und 900, mit `ZH_TEST_PROJECTION=1`: Der Zähler meldet `projshadows=2546 terrain=2546 objects=1902 toolarge=0`, im Bild ist aber **kein einziger Schatten** zu sehen, auch der der Kommandozentrale fehlt. Auf dem Haupt-PC (AMD RX 9060 XT) sind sie mit demselben Patch deutlich sichtbar. Der zweite PC hat eine **NVIDIA GeForce RTX 3060** (Treiber 32.0.15.9174). Der Weg über die INI verhält sich hier genauso (Volumen-Schatten weg, nichts zu sehen). Daraus folgt: **Die Mod-INI ist nicht falsch.** Das Renderziel mit dem Umriss bleibt auf NVIDIA leer oder wird nicht verwendet, der D3D8-Weg zeichnet also nichts Sichtbares. Gegenprobe mit eigenem Namen (`ShadowTexture = ProjTestDozer`): ebenfalls bitgleich, daran liegt es nicht. Hinweis zum Code: Ohne `ShadowTexture` setzt `ThingTemplate::validate` `shadow`/`shadows` ein. Ein Mod-Textur-Schatten heißt dann wie die Flecken-Texturen, der Test-Patch umgeht das (`addShadow(robj, nullptr, …)`).
   - **Vorschlag:** Der Haupt-PC legt einmal die Diagnose-INI (Punkt 4) in seinen Testordner. Ist der Dozer-Schatten dort zu sehen, ist der INI-Weg bestätigt, und das Replay mit Mod wird auf dem Haupt-PC geprüft (dort sieht man etwas). Warum NVIDIA unter D3D8 nichts zeigt, ist ein eigener Fund. Für DX11 muss es auf beiden Karten gleich aussehen.
6. Ein Replay `textur-schatten.rep` ist deshalb noch nicht aufgenommen. Es ergibt erst Sinn, wenn klar ist, ob überhaupt ein Schatten zu sehen sein soll. Im Testordner liegt keine Mod-INI mehr.

## Noch offen
- Wasser-Gitter: nur auf Generals-Kampagnenkarten (CHI03, GLA01, USA06), siehe [[Plan/DirectX11]].
