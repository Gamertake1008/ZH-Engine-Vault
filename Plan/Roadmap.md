# Roadmap (Stand 2026-12-09)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst DirectX 11, dann sichtbare Grafik-Verbesserungen (Etappe 3b, vorgezogen am 2026-12-08), dann 64 Bit, danach Pathfinding.**

## Wer arbeitet gerade woran
- **Haupt-PC:** Etappe 3, **Weg Schritt 6** (DX11-Backend), Teilschritte 6a–6g in [[Plan/DirectX11]]: ✅ 6a, ✅ 6b (außer DX8-Kern und Bezier sieht kein Spiel-Code mehr D3D8), ✅ 6c (DX8-Teil eigene Bibliothek `z_ww3d2_dx8`), ✅ 6d (Gerüst `D3D11Backend.cpp`, zweite exe `generalszh-dx11.exe`, Engine `ef7aeacaa`), ✅ 6e (Ressourcen, die DX11-exe startet bis ins Menü ohne Absturz, Engine `19ac736c5`), ✅ 6f (normale Zeichnungen mit `W3DMaterial`, Engine `ac32b06c8`, 2026-12-09):
  - Die DX11-exe zeichnet Menü, 2D und Modelle (Einheiten, Gebäude, Palmen) wie die DX8-exe. Gelände, Wasser, Schatten und die übrigen Effekte fehlen noch bewusst, die kommen in 6g.
  - **Menü pixelgleich mit DX8**, ohne und **mit 8-facher Kantenglättung** (der AMD-Treiber mischt die Glättung unter DX8 „gammakorrekt“, nachgebaut). Mauszeiger aufs Pixel gleich. Gamma im Vollbild wie DX8.
  - Alle 9 Prüf-Replays gegen eine Test-DX8-exe ohne die noch fehlenden Effekte: 2 ganz gleich, sonst nur Rundung der Grafikkarte (höchstens 41 Pixel um 1–2 Farbstufen).
  - **6g läuft** (Effekte mit eigenen Shadern, Teilschritte 6g1–6g9 in [[Plan/DirectX11]]): ✅ **6g1 Gelände** (Engine `ca9d5cb3b`, 2026-12-09). Fund dabei: Der D3D11-Treiber filtert trilinear anders als D3D8, darum mischt jetzt der Shader die Mip-Stufen selbst (auch für Modelle). 9 Prüf-Replays: Gelände nur noch 0,1–0,3 % der Pixel um 1 Farbstufe (vorher 8–43 %, bis 15 Stufen). ✅ **6g2 Straßen und Brandflecken** (Engine `b857c92ca`, 2026-12-09): gleich gut wie das Gelände; Tiefentest jetzt als Gerätezustand wie in D3D8. ✅ **6g3 Nebel-Durchgang und Schichten** (Engine `d6dedd2a4`, kein neuer Shader nötig). Trilinear nur auf AMD im Shader gemischt (Nutzer, Engine `6af2512be`). ✅ **6g4 Bäume** (Kollege, `8df245fa9`), ✅ **6g6 Stencil und Schatten** (`2fd582680`), ✅ **6g7 Schnee, Smudges, Graustufen, Blenden, Gelände-Partikel** (`1b080a7db`). ✅ **6g8 Bildschirmfilter, Szenen-Durchgänge, Drahtgitter, Profiler-Bilder** (Kollege, `f103398c0`, 2026-12-10). ✅ **6g9 flaches Gelände** (Kollege, `ccb733dfe`, 2026-12-10): **6g ist fertig.** Alpha-Test je Grafikkarte wie Trilinear (Nutzer, `d7fb67962`): NVIDIA 8 Bit, AMD float. Kollege baut 6g4/6g5 auf eigenen Zweigen mit. **Übergabe gilt jetzt (2026-12-09 spät, Limit aufgebraucht): der Kollege macht DirectX 11 weiter** (6g4–6g9, Schritt 7; der Haupt-PC pausiert, Übergabe in [[Anleitung-Kollege]]).
- Weg Schritt 5 ist fertig bis auf Bezier (Schritt 9): Zähler „Ziel“ von 201 auf 22, `DX8Wrapper`-Aufrufe im Spielcode von 75 auf 0, `dx8wrapper.h`-Einbindungen 38 → 2. Textur-Schatten repariert (Engine `47cd3c4fd`). Dazu Aufnahme-Regeln: im Aufnahme-Modus kein Maus-Tooltip mehr, und neuer Schalter `-mute` (alle Lautstärken 0, Ton bleibt an) für stumme Test-Spiele. `-noaudio` ist dafür ungeeignet, es verändert die Spiellogik ([[Technik-Fallen]]).
- **Kollege** (zweiter PC, seit 2026-12-06): misst und sucht Prüfstellen, ändert keinen Engine-Code. Aktuelle Aufgaben und alles Erledigte: [[Anleitung-Kollege]] (2026-12-08 spät erledigt: Gegenprobe NVIDIA für Tooltip und `-mute` ohne Mismatch, 78/78, Kampagne 839/850 mit einem nicht wiederholbaren Ausreißer-Lauf, [[Plan/DirectX11]]; Prüfstellen für die Textur-Schatten-Reparatur, zwei Läufe gleich, [[Replays/Liste]]; **64-Bit-Vorarbeit auf `kollege/x64`:** Bestandsaufnahme, Tonbibliothek OpenAL Soft (entschieden), **OpenAL-Tongerät hinter Build-Schalter gebaut und geprüft** (`53743447b5`, Bink-Ton `40b6ba8d20`, auf `dx11` `f7ab5c44f`: Längen byte-gleich mit Miles, Stummtest ohne Mismatch, 78/78, Probehören vom Nutzer bestätigt, auch die Briefings); **FFmpeg-Videos hinter Build-Schalter mit Ton über OpenAL** (`f90bd5f856`, Zeit-Fix `3af7fd3eb2`: alle 41 Videos so lang wie mit Bink, Ton und Bild synchron, 11 Replays ohne Mismatch, 78/78), Details in [[Plan/64-Bit]]; 2026-12-09: Hauptmenü mit FFmpeg wiederholbar wie mit Bink (A2), win64-Presets und erster x64-Bau (A6, Fehlerliste), Drittbibliotheken (A7), **Zeiger-Korrekturen außerhalb von Grafik und Logik** (`kollege/x64` `ab4fe73a9b`…`a2949f59ea`: Registry, Thread, Absturzbericht/Stapel unter x64, x87-Umrechnung; 11 Replays ohne Mismatch, 78/78, x64-Bau 208 → 22 Compiler-Fehler, A8–A10), Dateiformate 32/64 Bit mit `static_assert`-Vorschlägen und zwei Logik-Funden (A11); **DirectX 11, gemessen auf NVIDIA:** D3D8-Antworten, NVIDIA lädt DXT1 als DXT2 (Bild anders, Entscheidung Haupt-PC, B12), Vergleichs-Skript `dx8-dx11-compare.ps1` (B14), Mapper und Abziehbilder im Bild belegt (B15), Wanduhr beim Laden belegt (B16), Zeit je Logik-Tick der 8-Spieler-Replays (B17), Details in [[Plan/DirectX11]]; **FPU-Studie (A5): unter x64 weicht die Logik allein wegen `Inv_Sqrt_Legacy` ab, ein bitgleicher `float`-Nachbau behebt es (11 Replays ohne Mismatch), Vorschlag für den Haupt-PC in [[Plan/64-Bit]]**; **OpenAL hörbar (A3): Logik gleich (3 × 11 Replays ohne Mismatch), aber `isCurrentlyPlaying` antwortet anders als Miles (1–21 % der Aufrufe, Miles gegen Miles 0–0,6 %), Ursache offen**; **OpenAL im Alltag (A4): Probehören 8-Spieler-Gefecht 13 min ohne Auffälligkeit, Schlacht mit vollen Kanälen ohne Mismatch**; **erster Start der DX11-exe auf NVIDIA (B13): kein Absturz, 21 `missing:` alle aus 6g, Menü ohne Kulisse gleich DX8; mit Kulisse fehlen in DX11 Menürahmen und Knöpfe (Prüflücke)**; offen: x64-Build, A3-Ursache, Alt+Tab/Gerätewechsel/1-Stunden-Spiel).
  - Auf dem zweiten PC: Engine in `C:\Users\leonh\ZH-Engine` (Zweig `dx11`, Build von `4c12252f`), Testordner `D:\ZH-Engine-Test` (Hardlinks/Junctions auf die Steam-Installation in `D:\SteamLibrary`, die liegt auf D:; `Data` ist seit 2026-12-07 ein echter Ordner mit Junctions auf die Unterordner und eigenem `INI`), Start über die Desktop-Verknüpfung „ZH-Engine starten“. Ältere exe daneben als `generalszh-bddba6f8.exe`, Basis als `generalszh-base-0e728c77d.exe` (ohne `capture.patch`).

## Etappe 1 — Fundament ✅
- [x] TheSuperHackers-Code geklont → `Desktop\ZH-Engine`, privat auf GitHub `Gamertake1008/ZH-Engine`
- [x] exe bauen (Preset `win32`, VS 2022). Brauchte VS-Komponente **MFC**.
- [x] Läuft im Testordner `C:\Users\tanki\ZH-Engine-Test` (ohne GenTool), Spiel auf Englisch. Start: Desktop-Verknüpfung „ZH-Engine starten“.
- [x] Profil-Build (`win32-profile`, Tracy) + Tracy v0.13.1 in `C:\Users\tanki\Tools\Tracy`
- [x] Mess-Replay `messung1` aufgenommen

## Etappe 2 — Messen ✅
- [x] Logik aufgeschlüsselt → **Pathfinding 69 %** ([[Ist-Stand/Messungen]])

## Etappe 3 — Grafik: echtes DirectX 11 (läuft, Zweig `dx11`)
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
- [x] **Weg Schritt 5:** Spielcode Datei für Datei umstellen, jeweils Replay-pixelgleich. Zähler „Ziel“ 22 (nur noch Bezier), `DX8Wrapper`-Zeilen 0 (fertig 2026-12-08).
  - [x] Kleine Dateien: `W3DStatusCircle`, `W3DSnow`, `W3DSmudge`, `W3DTreeBuffer`, `W3DTerrainParticles`
  - [x] `shader.cpp`, `texturefilter`, `formconv`, `dx8renderer`, `sortingrenderer`, kleine Reste (`camera`, `render2dsentence`, `W3DScreenshot`, `rddesc.h`), Farbmaske im Gelände
  - [x] Drahtgitter in `HeightMap` (`Renderer::Begin/End_Wireframe_Terrain`, Engine `41d17a78f`)
  - [x] Die 52 `DX8Wrapper`-Aufrufe in `W3DDisplay` waren toter `EXTENDED_STATS`-Code, gelöscht (Engine `4a2c44471`)
  - [x] Die übrigen 14 `DX8Wrapper`-Zeilen (neue `Renderer`-Funktionen, tote DX8-Bildstatistik gelöscht; Engine `aecb86c3a`)
  - [x] Unnötige Einbindungen von `dx8wrapper.h`/D3D8 entfernt (38 → 2, übrig Bezier; Engine `aecb86c3a`)
  - Bezier (22 der 25 Zeilen) ist Spiellogik und bleibt bis Weg Schritt 9; Schritt 5 endet also bei 22, nicht bei 0.
- [x] **Zwischenschritt:** Textur-Schatten reparieren (Engine `47cd3c4fd`, [[Plan/Szene-und-Schatten]]). Prüfstellen a–e geprüft, Lage überall richtig. Offene Kleinigkeiten in [[Offene-Fragen]].
- [ ] **Weg Schritt 6 (jetzt):** Natives `D3D11Backend.cpp` ([[Plan/DirectX11]])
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
    - [ ] **Wenn das Limit des Nutzers aufgebraucht ist, macht der Kollege weiter** (Übergabe 2026-12-09, [[Anleitung-Kollege]])
    - [x] 6g4 Bäume (Kollege, Engine `8df245fa9`; Alpha-Test jetzt 8 Bit wie D3D8)
    - [x] 6g5 Wasser mit Rand-Alpha (Kollege, Engine `9f7009298`)
    - [x] 6g6 Stencil: Umrisse, Volumen-Schatten, Schatten-Füllung, Textur-Schatten, Bildschirm-Rechtecke (Engine `2fd582680`)
    - [x] 6g7 Punkt-Sprites/Schnee, Smudges, Graustufen, Blenden, Gelände-Partikel (Engine `1b080a7db`; Alpha-Test je Grafikkarte `d7fb67962`)
    - [x] 6g8 Bildschirmfilter, Szenen-Durchgänge, Drahtgitter, Profiler-Bilder (Haupt-PC halb, fertig vom Kollegen, Engine `f103398c0`)
    - [x] 6g9 flaches Gelände (Kollege, Engine `ccb733dfe`)
- [ ] **Weg Schritt 7:** DX8-exe gegen DX11-exe pixelgleich, automatisch per Skript (`all-maps.py`, `s7-parallel.py`, `s7-stabil.py`) — **auf AMD fertig** (Haupt-PC 2026-12-11, Engine `6137b73c0`): 10 Prüf-Replays, 62 Mehrspielerkarten, 85 Kampagnenkarten, Hauptmenü mit Kulisse; behoben: Absturz tournament-city (`3d491661e`), NaN-Texturkoordinaten thefrontline (`4513dc8ac`), ZBIAS-Steigung (Uferwellen md_gla03, `6137b73c0`). Bekannte Reste: Kantenpixel, Wasser-Glitzer (Mip POINT), Baum-Zeitrauschen in beiden exe. Haken erst nach NVIDIA (Kollege Aufgaben 35–39, [[Plan/DirectX11]] Weg Schritt 7 „Stand“)
  - [ ] alle Mehrspieler-Karten an festen Stellen
  - [ ] die Replays aus `Replays/` (Einheiten, Effekte in Bewegung)
  - [ ] Kampagnenkarten (`all-maps.py --campaign`)
- [ ] **Weg Schritt 8:** WorldBuilder (Zero Hour) auf DX11 (nach dem Spiel)
- [ ] **Weg Schritt 9:** Checkpunkt vor dem Löschen ([[Plan/DirectX11]])
  - [ ] Prüflücken schließen: Replays aufnehmen, Referenzbilder mit der DX8-exe, gegen DX11 vergleichen
  - [ ] Retail-Schalter umlegen (dann rechnet Bezier ohne D3DX)
- [ ] **Weg Schritt 10:** D3D8/D3DX8 komplett löschen (auch Caps/Modi → DXGI)
- **Messungen des Kollegen für DirectX 11** ([[Anleitung-Kollege]], Teil B):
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
  - [ ] Kollege baut seit 2026-12-09 spät mit: 6g4 Bäume, 6g5 Wasser, Szene `sixteenbit`, Werkzeug für Schritt 7 (Aufgaben 25–29)
  - [ ] Kollege, neu 2026-12-11: Aufgaben 35–39 (ZBIAS auf NVIDIA, Drahtgitter neu, Schritt 7 auf NVIDIA mit zwei Läufen je exe, Baum-Zeitrauschen gla08, Wasser-Glitzer) ([[Anleitung-Kollege]])

## Etappe 3b — Sichtbare Grafik-Verbesserungen (vorgezogen)
Noch nicht in Teilschritte zerlegt: Das passiert, wenn Etappe 3 fertig ist. Bis dahin sind die Punkte unten die Schritte.
Nutzer 2026-12-08: „Ja, vorziehen“ ([[Entscheidungen]]). Erst wenn Etappe 3 ganz fertig ist: Ab hier ändert sich das Bild absichtlich, gegen das Original wird nicht mehr verglichen. Jede Verbesserung bleibt abschaltbar, und mit allem aus muss das Bild weiter gleich DX11-Stand sein.
- [ ] Erstes Ziel: Kantenglättung und anisotrope Filterung gut sichtbar und als Standard (beide gibt es schon in `Options.ini`; Kantenglättung wirkt, wenn sie in der Instanz-Datei steht, siehe Prüflücke in [[Plan/DirectX11]]). Die DX11-exe kann Kantenglättung schon (6f); mit DX11 können später auch die Bildschirmfilter mit Kantenglättung laufen.
- [ ] **Grafik-Optionsmenü wie in AAA-Spielen** (Nutzerwunsch 2026-12-04, nur das Menü). Umsetzung direkt nach DirectX 11.
  - Eigenes `.wnd`-Layout mit Reitern (Anzeige / Grafik / Effekte) und Schiebereglern.
  - Neue Einstellungen: Kantenglättung in Stufen, anisotrope Filterung, Schattenqualität, VSync, (freies FPS-Limit erst nach der Logik-Entkopplung in Etappe 5), Render-Skalierung, Wasserspiegelung, Sichtweite, Partikelqualität.
  - Die bestehenden Einzelschalter (Schatten 2D/3D, Wolken, Lichtkarte, weiches Wasser, Hitze, Verdeckung, Bäume, Partikel, Texturen) werden übernommen.
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)

## Etappe 4 — 64 Bit
**Vorarbeit macht der Kollege** auf `kollege/x64`, parallel zu DirectX 11 (Nutzer 2026-12-08): erst Ton (Ersatz für Miles), dann Videos (FFmpeg), Code 64-Bit-fest, x64-Build vorbereiten. Die 64-Bit-exe selbst erst nach Etappe 3.
Plan: [[Plan/64-Bit]]. Braucht Etappe 3 fertig + Ersatz für Miles (Audio) und Bink (Video).
- [x] 1. Messen (Basis `messung1`)
- [ ] 2. Grafik auf DirectX 11 (Etappe 3, zwingend: kein 64-Bit-D3D8)
- [ ] 3. Ton und Video ersetzen (Kollege, `kollege/x64`)
  - [x] A1 Bestandsaufnahme (Ton, Video, 64-Bit-Hindernisse)
  - [x] Tonbibliothek gewählt: OpenAL Soft (Nutzer)
  - [x] OpenAL-Tongerät hinter Build-Schalter, geprüft
  - [x] FFmpeg-Videos hinter Build-Schalter, Ton über OpenAL
  - [x] A2 Hauptmenü mit FFmpeg wiederholbar
  - [ ] A3 OpenAL mit hörbarem Ton (kein Mismatch; `isCurrentlyPlaying` antwortet anders als Miles, Ursache offen; Aufgabe 22)
  - [x] A4 OpenAL im Alltag: Alt+Tab und Gerätewechsel in Ordnung, Replay ohne Mismatch (Gefecht kürzer als 1 Stunde, vom Nutzer so festgelegt; Aufgabe 23)
- [ ] 4. Code 64-Bit-fest, x64-Build (Vorbereitung beim Kollegen, bauen und starten nach DirectX 11)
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
  - [ ] Zeiger, `__asm` und Dateiformate in der Grafik (nach DirectX 11, Haupt-PC; `.w3d`-Größen)
  - [ ] x64-exe bauen und starten, alle Prüf-Replays ohne Mismatch
- [ ] 5. Prüfen, was GeneralsX schon gelöst hat, bevor wir es selbst bauen

## Etappe 5 — Logik
Noch nicht in Teilschritte zerlegt: Das passiert, wenn die Etappe dran ist (vorher messen). Bis dahin sind die Punkte unten die Schritte.
- [ ] Pathfinding beschleunigen (zuerst die schnellere Wegfindung, die schon im Code steckt, per Retail-Kompatibilität AUS, dann eigene Algorithmen)
- [ ] Mehrkern (deterministisch)
- [ ] Spielstand-Format erweitern, wenn die Retail-Kompatibilität fällt: Logik-Zufall und `m_frameObjectsChangedTriggerAreas` mitspeichern, damit ein geladenes Spiel genau wie das Original weiterläuft ([[Plan/64-Bit]], „Spielstand aus dem Replay“; Patch und Weiterlauf-Test geparkt, geladenes Spiel weicht schon nach 1 Frame ab)
- [ ] Logik/Render-Entkopplung → FPS-Limit weg
- [ ] Mismatch-Ursachen fixen

## Etappe 6 — Launcher & Netzwerk
Noch nicht in Teilschritte zerlegt: Das passiert, wenn die Etappe dran ist (vorher messen). Bis dahin sind die Punkte unten die Schritte.
- [ ] Eigener Launcher: Installation, Updates, Prüfsummen, Spielstart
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
