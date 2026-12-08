# Roadmap (Stand 2026-12-05)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]], [[Plan/Hauptziele]].
**Reihenfolge laut Nutzer: erst Engine-Umbau (DirectX 11 + 64 Bit), danach Pathfinding.**

## Wer arbeitet gerade woran
- **Kollege** (zweiter PC, seit 2026-12-06):
  - **Erledigt (2026-12-07 abends):** Aufgaben 1–3 aus [[Anleitung-Kollege]]: `wellen.rep`, Gegenprobe Weg 5 auf NVIDIA (56/56 gleich, Bäume offen bis W3DTreeBuffer abgehakt), `all-maps.py --campaign` (Zweig `kollege/kampagnen`).
  - **Erledigt (2026-12-07 nachts):** neue Aufgaben 1–4 aus [[Anleitung-Kollege]]: Kampagnen-Abweichung kommt vom Ladebildschirm (Wanduhr, Client-Zufall), graue Knöpfe mit Prüf-Frames, Texturfilter-Prüfbilder (9 Einstellungen, Rezept in [[Replays/Liste]]), Gegenprobe NVIDIA Teil 2 (23/23 gleich).
  - **Erledigt (2026-12-08):** Aufgaben 1–4 aus [[Anleitung-Kollege]]: 35 Shader-Kombinationen (15 nicht in messung1, 11 mit Prüfstelle; messung-wasser fehlt hier), Abziehbilder kommen nicht vor, Kantenglättung wirkt nur über `Options_Instance02.ini` (auf NVIDIA nicht pixelgleich wiederholbar), 16 Bit nur per Test-Schalter, NVIDIA lädt DXT1 als DXT2.
  - **Erledigt (2026-12-08 tags):** Aufgaben 1–4 aus [[Anleitung-Kollege]]:
    - messung-wasser gezählt; in beiden Haupt-Replays fehlen noch 10 Shader-Kombinationen.
    - Dynamische Detailstufe: Eine Mod mit `SlowDeathScale` < 1 lässt Partien je nach Bildrate auseinanderlaufen. EAs Werte sind harmlos. Die Stufe schaltet auch in Aufnahme-Läufen. Siehe [[Technik-Fallen]].
    - Sortier-Renderer und Modelle mit Prüfstellen, siehe [[Replays/Liste]].
  - **Erledigt (2026-12-08 nachmittags):** Aufgaben 1–5 aus [[Anleitung-Kollege]]:
    - NVIDIA mit neuen Aufnahme-Regeln: Basis gegen `dx11` und `dx11` gegen sich selbst, 12 gleichzeitig, alle 78 Bilder 0 Pixel.
    - Kampagne unter Last 847/850 gleich; Rest ist der Maus-Tooltip nach 800 ms echter Zeit (Vorschlag in [[Plan/DirectX11]]).
    - Flackern: auf NVIDIA 0 von 480 Läufen, hängt am Haupt-PC ([[Offene-Fragen]]).
    - Statische Detailstufe: Gefechts-Replays sicher (werden als Mehrspieler behandelt), nur Kampagne offen. Kamerafahrten nur in Einzelspielerkarten ([[Technik-Fallen]]).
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
- [x] Zähler `count-d3d-terms.py` (Stand: **997 Zeilen** mit D3D-Begriffen im Spielcode, Ziel 0; aktuelle Zahl in [[Plan/DirectX11]])
- [x] Gelesen und beschrieben: Wasser, Shader-Manager, `TerrainTex` ([[Plan/Effekte]]); Entwurf Material-Shader ([[Plan/Material-Shader]])
- [x] Material-Shader `W3DMaterial.hlsl` in `core_render` gebaut, mit `materialtest` gegen echtes D3D8 geprüft
- [x] Grundbegriffe in `Renderer` angelegt und im DX8-Backend umgesetzt, soweit sie nicht an Effekten hängen (Sperr-Flags, Vertex-Material, Lichter, Mapper, Farben, D3DX-Mathe, Vertex-Formate; [[Plan/DirectX11]], Weg Schritt 2)
- [x] Erster Effekt: Wasser (`Renderer::Draw_Water`, `DX8Effects.cpp`, pixelgleich; [[Plan/Effekte]])
- [x] Shader-Manager (Gelände, Straßen, Bildschirmfilter), `TerrainTex`, `W3DScene`, Schatten. Teile 4a–4e in [[Plan/Effekte]]; ✅ 4a alte Grafikkarten-Fassungen gelöscht, ✅ 4b projizierte Schichten auf Materialien, ✅ 4c1 Gelände, ✅ 4c2 Straßen, ✅ 4c3 flaches Gelände, ✅ 4c4 `TerrainTex`, ✅ 4d Bildschirmfilter, ✅ 4e Kartenerkennung (Mindestanforderung Feature-Level 11_0); `W3DScene` und Schatten gelesen, Umbau 4f–4j in [[Plan/Szene-und-Schatten]], ✅ 4f Totes gelöscht, ✅ 4g Szenen-Durchgänge, ✅ 4h Umrisse hinter Gebäuden, ✅ 4i Volumen-Schatten, ✅ 4j Textur-Schatten (danach Absturz-Reparatur großer Textur-Schatten)
- [ ] **Jetzt (Weg Schritt 5):** Spielcode Datei für Datei umstellen, bis der Zähler „Ziel“ auf 0 steht, jeweils Replay-pixelgleich
- [ ] Natives `D3D11Backend.cpp`
- [ ] DX8-exe gegen DX11-exe pixelgleich (alle Karten, Multiplayer)
- [ ] WorldBuilder (Zero Hour) auf DX11 (nach dem Spiel)
- [ ] Checkpunkt: Prüflücken schließen (Referenzbilder mit DX8-exe), Retail-Schalter umlegen ([[Plan/DirectX11]], Weg Schritt 9)
- [ ] D3D8/D3DX8 komplett löschen (auch Caps/Modi → DXGI)

## Etappe 4 — 64 Bit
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
- [ ] **Grafik-Optionsmenü wie in AAA-Spielen** (Nutzerwunsch 2026-12-04, nur das Menü). Umsetzung nach DirectX 11.
  - Eigenes `.wnd`-Layout mit Reitern (Anzeige / Grafik / Effekte) und Schiebereglern.
  - Neue Einstellungen: Kantenglättung in Stufen, anisotrope Filterung, Schattenqualität, VSync, freies FPS-Limit, Render-Skalierung, Wasserspiegelung, Sichtweite, Partikelqualität.
  - Die bestehenden Einzelschalter (Schatten 2D/3D, Wolken, Lichtkarte, weiches Wasser, Hitze, Verdeckung, Bäume, Partikel, Texturen) werden übernommen.
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)
- [ ] Balance / neue Inhalte nach Wunsch der Community
