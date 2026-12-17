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
| 1 | Lichtliste + Boden pro Pixel (Gelände, flach, Straßen), CPU-Weg aus | offen |
| 2 | Einheiten und Gebäude pro Pixel | offen |
| 3 | B6: Explosionslichter kräftiger/mehr (Daten), Nutzer entscheidet am Bild | offen |
