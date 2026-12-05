# Roadmap (Stand 2026-12-05, DX11 umgeplant)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst Engine-Umbau (DirectX 11 + 64 Bit), danach Pathfinding.**

## Etappe 1 — Fundament ✅
- [x] TheSuperHackers-Code geklont → `Desktop\ZH-Engine`, privat auf GitHub `Gamertake1008/ZH-Engine`
- [x] exe bauen (Preset `win32`, VS 2022). Brauchte VS-Komponente **MFC**.
- [x] Läuft im Testordner `C:\Users\tanki\ZH-Engine-Test` (ohne GenTool), Spiel auf Englisch. Start: Desktop-Verknüpfung „ZH-Engine starten“.
- [x] Profil-Build (`win32-profile`, Tracy) + Tracy v0.13.1 in `C:\Users\tanki\Tools\Tracy`
- [x] Mess-Replay `messung1` aufgenommen

## Etappe 2 — Messen ✅
- [x] Logik aufgeschlüsselt → **Pathfinding 69 %** ([[Ist-Stand/Messungen]])

## Etappe 3 — Grafik: DirectX 11 (läuft, Zweig `dx11`)
Plan: [[Plan/DirectX11]]. **Nativer** D3D11-Renderer (eigene RHI + HLSL), D3D8 fliegt am Ende komplett raus. Bis zur Abnahme bleibt `main` (D3D8) spielbar.
> **PRIO 1:** keine Abkürzungen, Zeit lassen ([[CLAUDE]]). Der D3D8-Dolmetscher (D3D8on11) war ein Irrweg und ist überholt (2026-12-05).
- [x] RHI + D3D11-Gerät, Bildvergleichs-Werkzeuge
- [x] Materialsystem in HLSL (pixelgleich), Licht, Texturkoordinaten, alle Vertex- und Texturformate — **2026-12-05 als D3D8-Nachbau erkannt, jetzt Prüfwerkzeug**; Vertex- und Texturformate bleiben
- [x] Textur-/Puffer-Klassen, DeviceResources, SurfaceOps; HLSL-Fassungen der Spiel-Shader
- [x] Direkte D3D8-Aufrufe im Spielcode auf `DX8Wrapper`/`Renderer` umgestellt (Replay-geprüft)
- [x] D3D8on11 aus dem Code entfernt (Engine `6415fb415`). **Kein Übersetzer, nirgends:** `FixedFunction` und `LegacyShader` sind nur noch Prüfwerkzeuge, Effekte bekommen handgeschriebene HLSL-Shader ([[Entscheidungen]]).
- [x] Zählwerkzeug `count-d3d-terms.py`: D3D-Begriffe außerhalb des DX8-Backends. Ausgangswert **2.103 Zeilen in 51 Dateien** (Ziel 0)
- [x] Entwurf der neutralen Grafik-Begriffe überarbeitet nach `W3DShaderManager`, `TerrainTex`, `W3DWater` ([[Plan/Effekte]], [[Plan/DirectX11]])
- [x] Prüf-Bibliothek `core_render_check`: alles, was D3D8 nachbaut (auch das bisherige Materialsystem, siehe [[Entscheidungen]]), ist vom Laufzeit-Code getrennt (Engine `5d3cebb93`)
- [ ] **Jetzt:** neuer Material-Shader in W3D-Begriffen (vorher `shader.cpp`, `vertmaterial.cpp`, `mapper.cpp`, `matrixmapper.cpp`, Licht in `dx8wrapper.cpp` ganz lesen), geprüft mit `materialtest` gegen echtes D3D8
- [ ] Offene Entscheidung: tote Teile löschen statt umbauen?
- [ ] Begriffe in `Renderer` anlegen und im DX8-Backend umsetzen
- [ ] Spielcode Datei für Datei umstellen, bis 0 D3D8-Begriffe außerhalb des Backends (Zähler `count-d3d-terms.py`, Gruppe Ziel), jeweils Replay-pixelgleich
- [ ] Natives `D3D11Backend.cpp`
- [ ] DX8-exe gegen DX11-exe pixelgleich (alle Karten, Multiplayer)
- [ ] WorldBuilder (Zero Hour) auf DX11 (Nutzer: ja, aber erst nach dem Spiel)
- [ ] D3D8/D3DX8 komplett löschen (auch Caps/Modi → DXGI)

## Etappe 4 — 64 Bit
Plan: [[Plan/64-Bit]]. Braucht Etappe 3 fertig + Ersatz für Miles (Audio) und Bink (Video).

## Etappe 5 — Logik
- [ ] Pathfinding beschleunigen (zuerst TSH-Fixes per Retail-Kompatibilität AUS, dann eigene Algorithmen)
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
- [ ] **Grafik-Optionsmenü wie in AAA-Spielen** (Nutzerwunsch 2026-12-04, nur das Menü). Umsetzung nach DirectX 11.
  - Eigenes `.wnd`-Layout mit Reitern (Anzeige / Grafik / Effekte) und Schiebereglern.
  - Neue Einstellungen: Kantenglättung in Stufen, anisotrope Filterung, Schattenqualität, VSync, freies FPS-Limit, Render-Skalierung, Wasserspiegelung, Sichtweite, Partikelqualität.
  - Die bestehenden Einzelschalter (Schatten 2D/3D, Wolken, Lichtkarte, weiches Wasser, Hitze, Verdeckung, Bäume, Partikel, Texturen) werden übernommen.
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)
- [ ] Balance / neue Inhalte nach Wunsch der Community
