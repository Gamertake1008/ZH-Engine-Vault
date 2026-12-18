# C1 — Dynamisches Licht pro Pixel (Haupt-PC, ab 2026-12-17)

Teil von [[Plan/Grafik-Gesamtplan]] (Teil C, C1; danach B6 Explosionslicht, E2 Kanonenlicht) und [[Plan/Grafik-3b]] Schritt 4.
Nutzer 2026-12-17: „mach einfach weiter nicht fragen … arbeite danach weiter an der grafik oder such dir aufgaben“ → selbst gewählt,
weil es im Plan als Nächstes steht und B6/E2 daran hängen. Zweig `haupt/licht` (von `dx11` `4a8143afe`).

## Heute (Code gelesen 2026-12-17)
- **Quelle:** `LightPulse` in FXLists (`FXList.cpp`, 65× in den Daten) → `TheDisplay->createLightPulse` → `W3DDynamicLight` in
  `RTS3DScene::m_dynamicLightList` (wiederverwendet über `getADynamicLight`). Punktlicht mit Farbe, `Get_Far_Attenuation_Range`
  (innen, außen), Intensität; dazu Polizeiwagen-Licht. Reine Grafik: Erzeugung im Client, kein Logik-Zustand.
- **Boden** (`HeightMapRenderObjClass::On_Frame_Update` → `updateVBForLight` → `doTheDynamicLight`): höchstens 20 Lichter
  (`MAX_ENABLED_DYNAMIC_LIGHTS`) werden **auf der CPU in die Eckenfarben** des Bodengitters gerechnet (ein Punkt alle 10 Einheiten,
  `MAP_XY_FACTOR`), jedes Bild neu in die Vertexpuffer geschrieben, danach aus einer Spiegelkopie zurückgesetzt. Formel je Ecke:
  `f = clamp(1 − (d − innen)/(außen − innen))`, `shade = clamp(dot(N, L))·f`, `farbe += shade·diffuse + f·ambient`, auf 1 begrenzt.
  Folge: eckige Lichtflecken (Dreiecke 10×10), Licht kleiner als ~20 Einheiten fällt durchs Gitter, CPU-Last bei vielen Lichtern.
  Straßen (`W3DRoadBuffer::drawRoads`) und flacher Boden (`FlatHeightMap`) haben eigene Wege mit derselben Idee.
- **Einheiten/Gebäude** (`RTS3DScene::Customized_Render`): `LightEnvironmentClass` mit **höchstens 4 Lichtern**, davon meist 3 die
  festen Szenenlichter (Sonne + 2) → oft nur **ein** Explosionslicht, die übrigen fallen weg. Punktlicht pro **Ecke** im
  Material-Shader (`W3DVertex.hlsli lightVertex`, Abfall `1/(1 + 0,1/innen·d + 8/außen²·d²)`, nicht dieselbe Kurve wie am Boden).

## Ziel
Jede Explosion, jedes Feuer, jeder Strahl beleuchtet Boden, Straßen, Einheiten und Gebäude **pro Pixel**: runde, weiche
Lichtflecken, viele Lichter gleichzeitig, Einheiten neben einer Explosion leuchten auf der zugewandten Seite. Grundlage für B6
(mehr und kräftigere Explosionslichter) und E2 (Kanone färbt die Umgebung blau).

## Weg (Entscheidung 2026-12-17)
**Vorwärts mit einer Lichtliste je Bild** (kein Deferred-Umbau: der Material-Shader zeichnet in einem Durchgang, Deferred hieße
das ganze Zeichnen umbauen; bei ≤ 64 Lichtern ist eine Liste mit Grobauswahl schnell genug — erst messen, dann entscheiden, ob
Kacheln/Cluster nötig sind).
1. **Lichtliste:** einmal je Bild alle eingeschalteten `W3DDynamicLight` (Punkt) sammeln, in einen Konstantenpuffer
   (Weltkoordinaten, Farbe·Intensität für diffus und ambient, innen/außen). Obergrenze 64, bei mehr die hellsten/nächsten zur
   Kamera. Liegt im DX11-Backend, wird von Boden- und Material-Shader gelesen (eigener Slot).
2. **Boden pro Pixel** (`Terrain.hlsl`, `FlatTerrain.hlsl`, `Road.hlsl`): dieselbe Formel wie `doTheDynamicLight`, aber je Pixel,
   mit glatter Normale. Normale: **Normalen-Textur aus der Höhenkarte** (ein Texel je Höhenpunkt, gleiche Rechnung wie die CPU
   für `normalAtTexel`, beim Laden und bei Höhenänderung neu), bilinear gelesen → glatt wie heute, nicht facettiert.
   Ist pro Pixel an, schreibt die CPU **keine** Lichter mehr in die Ecken (`updateVBForLight` aus) — sonst doppelt.
3. **Einheiten/Gebäude pro Pixel** (`W3DMaterial.hlsl`): Position und Normale an den Pixel-Shader, die Lichtliste dazu (nur
   Lichter, deren Kugel das Objekt schneidet, als Bitmaske/Indexliste je Zeichenaufruf). Die dynamischen Lichter fallen dann aus
   der `LightEnvironment` heraus (die 4 Plätze bleiben den Szenenlichtern). Nur für Materialien mit Licht an.
4. **Schalter:** Options.ini `PixelLights`, `-pixelLights` / `-noPixelLights`. **Aus = pixelgleich mit `dx11`.**

## Regeln / Prüfung
- Nur Darstellung. Prüf-Replays 10/10 (exe allein).
- Aus = pixelgleich (16 Bilder wie bei E1).
- An: Bilder mit Explosionen vorher/nachher; Bildzeit gemessen am Zeichenaufruf (nicht mit `-fps 999`-Mittel, siehe
  [[Technik-Fallen]]), CPU-Zeit von `On_Frame_Update` vorher/nachher (sollte sinken).
- Helligkeit soll erst einmal **dieselbe Formel** wie heute haben (nur feiner); stärkeres Licht ist B6 und wird getrennt entschieden.

## Stufen
| Stufe | Inhalt | Stand |
|---|---|---|
| 1 | Lichtliste + Boden pro Pixel (Gelände, Straßen), CPU-Weg aus | **fertig, `93a9d1726`, in `dx11`** |
| 2 | Einheiten und Gebäude pro Pixel | **fertig, `c717d5cd0`, in `dx11`, verteilt Build 34/35** |
| 3 | B6: Explosionslichter kräftiger/mehr (Daten), Nutzer entscheidet am Bild | offen |

## Stufe 1 Stand (2026-12-17, `haupt/licht` `93a9d1726`)
- **Code:** `RTS3DScene::Render` sammelt je Bild bis 64 eingeschaltete Punktlichter → `Renderer::Set_Pixel_Lights`.
  `HeightMapRenderObjClass::updatePixelLightNormals` baut die Normalen der ganzen Karte (Rand eingeschlossen, gleiche Rechnung
  wie die CPU) beim Laden und nach `updateBlock` → `Renderer::Set_Terrain_Normals` (R32G32B32A32-Textur, im Backend auch auf der
  CPU gehalten, nach einem Reset neu gemacht). Bei eingeschaltetem Schalter überspringt `On_Frame_Update` den CPU-Weg.
  `Shaders/PixelLights.hlsli` (b5 Lichter, t6 Normalen); `Terrain.hlsl`/`Road.hlsl` haben eine Variante `PIXEL_LIGHTS` (`_Lit`),
  genommen nur, wenn es in diesem Bild Lichter gibt → ohne Lichter derselbe Shader wie vorher.
- **Farben ohne Intensität**, wie `doTheDynamicLight` (`Get_Diffuse`/`Get_Ambient` allein); die Einheiten (`LightEnvironment`)
  nehmen die Intensität dazu (bei dynamischen Lichtern immer 1, also gleich).
- **Alter Fehler nebenbei behoben:** Straßen und die Bodenkacheln mit drei Texturen (über den Straßen-Shader gezeichnet) bekamen
  im Original **nie** Explosionslicht (`W3DRoadBuffer`, Licht-Code unter `#if 0`). Im Lichtfleck standen sie als dunkle Vierecke
  heraus (Tag: emp-patriot 6740, Nacht: lights-out 1200, Fahrspuren). Jetzt werden sie mit beleuchtet.
- **Geprüft:** `-noPixelLights` 8/8 pixelgleich mit `dx11` `4a8143afe` (`pixelsatz.ps1`), an ohne Lichter 8/8 gleich,
  Prüf-Replays 10/10. Test-Patch `licht-test-apply.py` (Scratchpad, nie committen): `ZH_TEST_LIGHT=<Frame>`,
  `ZH_TEST_LIGHT_COUNT`, `ZH_TEST_LIGHT_FOLLOW=1`, `ZH_TEST_LIGHT_SIZE`.
- **Gemessen** (emp-patriot ganz, jedes Bild gezeichnet, 1280×720, Lichter folgen der Bildmitte, je 2 Läufe):
  ohne Lichter 22,9/23,0 s; **20 Lichter: CPU-Weg 81,8/81,7 s, pro Pixel 23,7/23,7 s**; 64 Lichter pro Pixel 25,6/24,8 s.
  Der CPU-Weg kostete also ~6,7 ms je Bild, pro Pixel ~0,1 ms (20) bis ~0,3 ms (64). Bei 4K mit 64 Lichtern im Bild grob ×6 —
  falls das je stört: Lichter je Bildkachel vorsortieren (erst messen).
- **Offen in Stufe 1:** flacher Boden (`FlatHeightMap`, nur bei niedriger Detailstufe) rechnet weiter auf der CPU.

## Stufe 2 Stand (2026-12-17, `haupt/licht` `c717d5cd0`)
- **Vorher:** Jedes Licht gab dem ganzen Modell seinen Umgebungsanteil, gerechnet in der Modellmitte (linear, in
  `OutputAmbient`). Nur die stärksten ein bis zwei Lichter (MAX_LIGHTS 4, davon meist 3 globale Lichter der Karte)
  leuchteten zusätzlich als Direct3D-Punktlicht auf die Ecken: Abschwächung `1/(1+0.1/innen·d+8/außen²·d²)`, N·L.
- **Jetzt:** dieselbe Formel pro Pixel und für **alle** Lichter des Bildes (bis 64): Mittelanteil (linear, ohne
  `FAR_ATTENUATION` voll) + Eckenanteil, mal Umgebungs- und Streufarbe des Materials. Fast schwarze Lichter
  (alle Farbteile < 0,05) bleiben draußen wie bei `Add_Light`. **Erst war die Boden-Formel probiert:** Modelle
  wurden dunkler als vorher (Bulldozer rot 142→132), deshalb die eigene Formel der Modelle.
- **Weg:** `renderOneObject` lässt Punktlichter aus der Licht-Umgebung und setzt `LightEnvironmentClass::Set_Pixel_Lights`
  (Kopie wandert mit dem Mesh bis `Renderer::Set_Light_Environment`). Backend: Variante `W3DMaterialLit` nur für
  Zeichnungen mit Beleuchtung; Shader-Varianten normal, Glow-Block, Glow-Emissive (je ±Alpha-Test); Glow-Premultiplied
  ohne Licht-Variante (Partikel sind unbeleuchtet). b5 Lichter, b6 Kamera→Welt aus der Sicht der Zeichnung
  (Spiegelung im Wasser stimmt so mit).
- **Geprüft:** aus 8/8 und an ohne Lichter 8/8 pixelgleich mit `dx11`, Replays 10/10; Weltposition mit Streifenmuster
  auf Boden und Modellen (läuft durch); Bulldozer neben 3 Testlichtern höchstens 10 vom alten Bild weg, Panzer etwas
  heller (Lichter, die vorher nicht hineinpassten). Zeit mit 64 Lichtern: kein Unterschied zu Stufe 1 über dem Rauschen
  (an diesem Abend schwankten ganze Läufe zwischen 19 und 30 s, nur Runden direkt nebeneinander vergleichbar).
- **Offen:** mehr als 64 Lichter im Bild → die übrigen fehlen (Auswahl nach Nähe zur Kamera, falls es je vorkommt);
  Stufe 3 (B6 Explosionslicht) gebaut auf `haupt/explosionslicht` `2b1263116`, siehe [[Plan/Grafik-Gesamtplan]] „B6 Stand“.
