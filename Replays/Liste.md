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
   - Auf NVIDIA ist im Bild kein Textur-Schatten zu sehen (Punkt 7). Die Bilder nimmt der Haupt-PC auf seiner AMD-Karte auf.
   - Im Testordner des zweiten PCs liegt die Mod-INI danach nicht mehr.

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

**Welche Einstellungen die Filterung ändern:** nur zwei Zeilen in der Options-Datei, `TextureFilter` und `AnisotropyLevel`. Gelesen werden sie in `GlobalData.cpp`, angewendet in `W3DDisplay.cpp` (`TextureFilterClass::_Init_Filters`). Erlaubt sind `None`, `Point`, `Bilinear` (Standard, wenn die Zeile fehlt), `Trilinear` und `Anisotropic`. `AnisotropyLevel` gilt nur bei `Anisotropic` und wird auf 2–16 begrenzt.
- Nicht geprüft und für Prüfbilder ohne Wirkung: Detailstufe und `TextureReduction`. `-captureFrames` erzwingt die Detailstufe „Very High“ (`GameLOD.cpp`), und `TextureReduction` wirkt nur bei der Detailstufe „Custom“.
- **Achtung, welche Datei:** Ein Replay-Lauf ist die zweite Instanz des Spiels und liest `Options_Instance02.ini`, nicht `Options.ini` (`OptionPreferences.cpp`). Die Zeilen müssen also dort stehen.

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
3. Replay mit `-win -xres 1280 -yres 720 -noaudio -nomusic -noFPSLimit -replay pruefluecken\<name>.rep -captureFrames <liste> -captureDir <ordner>` aufnehmen, zweimal, dann vergleichen.
4. Danach die gesicherte Datei zurückkopieren und den Hash vergleichen. Auf dem zweiten PC sind `Options_Instance02.ini` und `Options.ini` danach wieder gleich der Sicherung (Hash geprüft).
- `messung1.rep` liegt im Vault unter `Messungen/`. Für den Lauf muss es nach `Replays\pruefluecken\` kopiert werden.

## Noch offen
- Wasser-Gitter: nur auf Generals-Kampagnenkarten (CHI03, GLA01, USA06), siehe [[Plan/DirectX11]].
