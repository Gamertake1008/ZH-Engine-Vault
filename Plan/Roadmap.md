# Roadmap (Stand 2026-12-09)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst DirectX 11, dann sichtbare Grafik-Verbesserungen (Etappe 3b, vorgezogen am 2026-12-08), dann 64 Bit, danach Pathfinding.**

## Wer arbeitet gerade woran
- **Haupt-PC:** Etappe 3, **Weg Schritt 6** (DX11-Backend), Teilschritte 6a–6g in [[Plan/DirectX11]]: ✅ 6a, ✅ 6b (außer DX8-Kern und Bezier sieht kein Spiel-Code mehr D3D8), ✅ 6c (DX8-Teil eigene Bibliothek `z_ww3d2_dx8`), ✅ 6d (Gerüst `D3D11Backend.cpp`, zweite exe `generalszh-dx11.exe`, Engine `ef7aeacaa`), ✅ 6e (Ressourcen, die DX11-exe startet bis ins Menü ohne Absturz, Engine `19ac736c5`), ✅ 6f (normale Zeichnungen mit `W3DMaterial`, Engine `ac32b06c8`, 2026-12-09):
  - Die DX11-exe zeichnet Menü, 2D und Modelle (Einheiten, Gebäude, Palmen) wie die DX8-exe. Gelände, Wasser, Schatten und die übrigen Effekte fehlen noch bewusst, die kommen in 6g.
  - **Menü pixelgleich mit DX8**, ohne und **mit 8-facher Kantenglättung** (der AMD-Treiber mischt die Glättung unter DX8 „gammakorrekt“, nachgebaut). Mauszeiger aufs Pixel gleich. Gamma im Vollbild wie DX8.
  - Alle 9 Prüf-Replays gegen eine Test-DX8-exe ohne die noch fehlenden Effekte: 2 ganz gleich, sonst nur Rundung der Grafikkarte (höchstens 41 Pixel um 1–2 Farbstufen).
  - **6g läuft** (Effekte mit eigenen Shadern, Teilschritte 6g1–6g9 in [[Plan/DirectX11]]): ✅ **6g1 Gelände** (Engine `ca9d5cb3b`, 2026-12-09). Fund dabei: Der D3D11-Treiber filtert trilinear anders als D3D8, darum mischt jetzt der Shader die Mip-Stufen selbst (auch für Modelle). 9 Prüf-Replays: Gelände nur noch 0,1–0,3 % der Pixel um 1 Farbstufe (vorher 8–43 %, bis 15 Stufen). ✅ **6g2 Straßen und Brandflecken** (Engine `b857c92ca`, 2026-12-09): gleich gut wie das Gelände; Tiefentest jetzt als Gerätezustand wie in D3D8. **Als Nächstes 6g3** Nebel-Durchgang und Schichten (Shroud, Wolken, Maske).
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
- [x] RHI + D3D11-Gerät, Bildvergleichs-Werkzeuge (Replay-Vergleich, `materialtest`, `surfaceopstest`, `imagediff`)
- [x] Render-Bibliothek: Vertex- und Texturformate, Textur-/Puffer-Klassen, DeviceResources, SurfaceOps (alles gegen D3D8 geprüft)
- [x] Spielcode greift nicht mehr am Wrapper vorbei aufs D3D8-Gerät zu; Puffer/Surfaces/Texturen sind neutrale `Renderer`-Handles (Replay-geprüft)
- [x] Prüf-Bibliothek `core_render_check`: alles, was D3D8 nachbaut, ist vom Laufzeit-Code getrennt
- [x] Zähler `count-d3d-terms.py` (Zeilen mit D3D-Begriffen im Spielcode; am Anfang 997, jetzt 25; aktuelle Zahl in [[Plan/DirectX11]])
- [x] Gelesen und beschrieben: Wasser, Shader-Manager, `TerrainTex` ([[Plan/Effekte]]); Entwurf Material-Shader ([[Plan/Material-Shader]])
- [x] Material-Shader `W3DMaterial.hlsl` in `core_render` gebaut, mit `materialtest` gegen echtes D3D8 geprüft
- [x] Grundbegriffe in `Renderer` angelegt und im DX8-Backend umgesetzt, soweit sie nicht an Effekten hängen (Sperr-Flags, Vertex-Material, Lichter, Mapper, Farben, D3DX-Mathe, Vertex-Formate; [[Plan/DirectX11]], Weg Schritt 2)
- [x] Erster Effekt: Wasser (`Renderer::Draw_Water`, `DX8Effects.cpp`, pixelgleich; [[Plan/Effekte]])
- [x] Shader-Manager (Gelände, Straßen, Bildschirmfilter), `TerrainTex`, `W3DScene`, Schatten. Teile 4a–4e in [[Plan/Effekte]]; ✅ 4a alte Grafikkarten-Fassungen gelöscht, ✅ 4b projizierte Schichten auf Materialien, ✅ 4c1 Gelände, ✅ 4c2 Straßen, ✅ 4c3 flaches Gelände, ✅ 4c4 `TerrainTex`, ✅ 4d Bildschirmfilter, ✅ 4e Kartenerkennung (Mindestanforderung Feature-Level 11_0); `W3DScene` und Schatten gelesen, Umbau 4f–4j in [[Plan/Szene-und-Schatten]], ✅ 4f Totes gelöscht, ✅ 4g Szenen-Durchgänge, ✅ 4h Umrisse hinter Gebäuden, ✅ 4i Volumen-Schatten, ✅ 4j Textur-Schatten (danach Absturz-Reparatur großer Textur-Schatten)
- [x] Weg Schritt 5: Spielcode Datei für Datei umstellen, jeweils Replay-pixelgleich. Zähler „Ziel“ 22 (nur noch Bezier), `DX8Wrapper`-Zeilen 0 (fertig 2026-12-08).
  - ✅ `shader.cpp`, `texturefilter`, `formconv`, `dx8renderer`, `sortingrenderer`, kleine Reste (`camera`, `render2dsentence`, `W3DScreenshot`, `rddesc.h`), Farbmaske im Gelände
  - ✅ Drahtgitter in `HeightMap` (`Renderer::Begin/End_Wireframe_Terrain`, Engine `41d17a78f`)
  - ✅ Die 52 `DX8Wrapper`-Aufrufe in `W3DDisplay` waren toter `EXTENDED_STATS`-Code, gelöscht (Engine `4a2c44471`)
  - ✅ Die übrigen 14 `DX8Wrapper`-Zeilen (neue `Renderer`-Funktionen, tote DX8-Bildstatistik gelöscht; Engine `aecb86c3a`)
  - ✅ Unnötige Einbindungen von `dx8wrapper.h`/D3D8 entfernt (38 → 2, übrig Bezier; Engine `aecb86c3a`)
  - Bezier (22 der 25 Zeilen) ist Spiellogik und bleibt bis Weg Schritt 9; Schritt 5 endet also bei 22, nicht bei 0.
- [x] Textur-Schatten reparieren (Engine `47cd3c4fd`, [[Plan/Szene-und-Schatten]]). Prüfstellen a–e geprüft, Lage überall richtig. Offene Kleinigkeiten in [[Offene-Fragen]].
- [ ] **Jetzt (Weg Schritt 6):** Natives `D3D11Backend.cpp` (✅ 6a Einbindungen, ✅ 6b vorkompilierte Kopfdatei, ✅ 6c Bau aufteilen, ✅ 6d Gerüst, ✅ 6e Ressourcen, ✅ 6f Materialien (Menü pixelgleich, Modelle bis auf Rundung gleich, Glättung, Mauszeiger, Gamma); **jetzt 6g Effekte**: ✅ 6g1 Gelände, ✅ 6g2 Straßen/Brandflecken, als Nächstes 6g3 Nebel/Schichten)
  - Die 9 Teilschritte von 6g (Einzelheiten in [[Plan/DirectX11]]):
    - ✅ 6g1 Gelände
    - ✅ 6g2 Straßen, Drei-Wege-Kacheln, Brandflecken
    - 6g3 Nebel-Durchgang und Schichten (Shroud, Uferwellen, Wolken auf Brücken, Überblend-Maske) – läuft
    - 6g4 Bäume
    - 6g5 Wasser (mit Rand-Alpha)
    - 6g6 Stencil: Umrisse, Volumen-Schatten, Schatten-Füllung, Textur-Schatten, Bildschirm-Eckpunkte
    - 6g7 Punkt-Sprites/Schnee, Smudges, Graustufen, Blenden, Gelände-Partikel
    - 6g8 Bildschirmfilter, Szenen-Durchgänge, Drahtgitter
    - 6g9 flaches Gelände
- [ ] DX8-exe gegen DX11-exe pixelgleich (alle Karten, Multiplayer)
- [ ] WorldBuilder (Zero Hour) auf DX11 (nach dem Spiel)
- [ ] Checkpunkt: Prüflücken schließen (Referenzbilder mit DX8-exe), Retail-Schalter umlegen ([[Plan/DirectX11]], Weg Schritt 9)
- [ ] D3D8/D3DX8 komplett löschen (auch Caps/Modi → DXGI)

## Etappe 3b — Sichtbare Grafik-Verbesserungen (vorgezogen)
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

## Etappe 5 — Logik
- [ ] Pathfinding beschleunigen (zuerst die schnellere Wegfindung, die schon im Code steckt, per Retail-Kompatibilität AUS, dann eigene Algorithmen)
- [ ] Mehrkern (deterministisch)
- [ ] Logik/Render-Entkopplung → FPS-Limit weg
- [ ] Mismatch-Ursachen fixen

## Etappe 6 — Launcher & Netzwerk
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
- [ ] Balance / neue Inhalte nach Wunsch der Community
