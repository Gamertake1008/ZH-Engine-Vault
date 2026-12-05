# Roadmap (Stand 2026-12-05, DX11 umgeplant)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst Engine-Umbau (DirectX 11 + 64 Bit), danach Pathfinding.**

## Etappe 1 â€” Fundament âœ…
- [x] TheSuperHackers-Code geklont â†’ `Desktop\ZH-Engine`, privat auf GitHub `Gamertake1008/ZH-Engine`
- [x] exe bauen (Preset `win32`, VS 2022). Brauchte VS-Komponente **MFC**.
- [x] LÃ¤uft im Testordner `C:\Users\tanki\ZH-Engine-Test` (ohne GenTool), Spiel auf Englisch. Start: Desktop-VerknÃ¼pfung â€žZH-Engine startenâ€œ.
- [x] Profil-Build (`win32-profile`, Tracy) + Tracy v0.13.1 in `C:\Users\tanki\Tools\Tracy`
- [x] Mess-Replay `messung1` aufgenommen

## Etappe 2 â€” Messen âœ…
- [x] Logik aufgeschlÃ¼sselt â†’ **Pathfinding 69 %** ([[Ist-Stand/Messungen]])

## Etappe 3 â€” Grafik: DirectX 11 (lÃ¤uft, Zweig `dx11`)
Plan: [[Plan/DirectX11]]. **Nativer** D3D11-Renderer (eigene RHI + HLSL), D3D8 fliegt am Ende komplett raus. Bis zur Abnahme bleibt `main` (D3D8) spielbar.
> **PRIO 1:** keine AbkÃ¼rzungen, Zeit lassen ([[CLAUDE]]). Der D3D8-Dolmetscher (D3D8on11) war ein Irrweg und ist Ã¼berholt (2026-12-05).
- [x] RHI + D3D11-GerÃ¤t, Bildvergleichs-Werkzeuge
- [x] Materialsystem in HLSL (pixelgleich), Licht, Texturkoordinaten, alle Vertex- und Texturformate
- [x] Textur-/Puffer-Klassen, DeviceResources, SurfaceOps; HLSL-Fassungen der Spiel-Shader
- [x] Direkte D3D8-Aufrufe im Spielcode auf `DX8Wrapper`/`Renderer` umgestellt (Replay-geprÃ¼ft)
- [ ] **Jetzt:** Entwurf der neutralen Grafik-Begriffe prÃ¼fen (Effekte, `RenderStateDesc`, Transform, Licht, Farben); dafÃ¼r `W3DShaderManager`, `TerrainTex` und `W3DWater` ganz verstehen
- [ ] Begriffe in `Renderer` anlegen und im DX8-Backend umsetzen
- [ ] Spielcode Datei fÃ¼r Datei umstellen, bis 0 D3D8-Typen auÃŸerhalb des Backends (heute 2.637 Zeilen in 49 Dateien), jeweils Replay-pixelgleich
- [ ] Natives `D3D11Backend.cpp`
- [ ] DX8-exe gegen DX11-exe pixelgleich (alle Karten, Multiplayer)
- [ ] D3D8/D3DX8 komplett lÃ¶schen (auch Caps/Modi â†’ DXGI)

## Etappe 4 â€” 64 Bit
Plan: [[Plan/64-Bit]]. Braucht Etappe 3 fertig + Ersatz fÃ¼r Miles (Audio) und Bink (Video).

## Etappe 5 â€” Logik
- [ ] Pathfinding beschleunigen (zuerst TSH-Fixes per Retail-KompatibilitÃ¤t AUS, dann eigene Algorithmen)
- [ ] Mehrkern (deterministisch)
- [ ] Logik/Render-Entkopplung â†’ FPS-Limit weg
- [ ] Mismatch-Ursachen fixen

## Etappe 6 â€” Launcher & Netzwerk
- [ ] Eigener Launcher: Installation, Updates, PrÃ¼fsummen, Spielstart
- [ ] Netzcode fÃ¼r Radmin/Hamachi optimieren
- [ ] Online-Lobby, wenn kostenlos machbar
- [ ] **Mehr als 8 Spieler** (Nutzerwunsch 2026-12-04). DafÃ¼r muss erweitert werden:
  - `MAX_SLOTS` = 8 im Netzcode (Verbindungen, Frame-Daten, Lobby-Format)
  - die festen SpielerplÃ¤tze (`MAX_PLAYER_COUNT` = 16, davon Neutral/Zivil fest vergeben)
  - Lobby- und MenÃ¼-Slots
  - Replay- und Spielstand-Format
  - Karten mit mehr als 8 Startpositionen
  KompatibilitÃ¤t mit dem Original ist egal: Alle spielen Ã¼ber unseren Launcher mit unseren Dateien. Wegen der Einheitenzahl erst nach 64 Bit und der Logik-Etappe.

## Etappe 7 â€” Inhalt
- [ ] **Grafik-OptionsmenÃ¼ wie in AAA-Spielen** (Nutzerwunsch 2026-12-04, nur das MenÃ¼). Umsetzung nach DirectX 11.
  - Eigenes `.wnd`-Layout mit Reitern (Anzeige / Grafik / Effekte) und Schiebereglern.
  - Neue Einstellungen: KantenglÃ¤ttung in Stufen, anisotrope Filterung, SchattenqualitÃ¤t, VSync, freies FPS-Limit, Render-Skalierung, Wasserspiegelung, Sichtweite, PartikelqualitÃ¤t.
  - Die bestehenden Einzelschalter (Schatten 2D/3D, Wolken, Lichtkarte, weiches Wasser, Hitze, Verdeckung, BÃ¤ume, Partikel, Texturen) werden Ã¼bernommen.
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)
- [ ] Balance / neue Inhalte nach Wunsch der Community
