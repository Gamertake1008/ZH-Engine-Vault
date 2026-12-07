# Anleitung: Mitarbeiten auf einem zweiten PC

## Was liegt wo
| Was | Wo | Wie kommt es zum Kollegen |
|---|---|---|
| **Wissen, Pläne, Messungen** (dieser Vault) | GitHub `Gamertake1008/ZH-Engine-Vault` | Obsidian-Git synchronisiert automatisch (alle 5 Min + beim Start) |
| **Engine-Quellcode** (alle Code-Änderungen) | GitHub `Gamertake1008/ZH-Engine` | `git pull` — Änderungen landen dort, sobald sie committet und gepusht sind (nicht automatisch beim Speichern) |
| **Spieldateien** (`.big`, Texturen, Modelle, Musik von EA) | **nur lokal**, eigene Steam-Installation | **Werden nie hochgeladen** (Urheberrecht EA). Jeder braucht Zero Hour selbst auf Steam |
| Fertige exe (`generalszh.exe`) | wird aus dem Code gebaut | jeder baut selbst |

Wir haben **keine Spieldateien verändert** — alle Änderungen stecken im Code (z. B. die Steam-Fixes für Installationspfad und Sprache). Deshalb reicht Code + eigene Steam-Version.

## Einrichten (einmalig)
1. Auf GitHub als **Mitarbeiter eingeladen** werden (Besitzer: Repo → Settings → Collaborators → Add people) — für **beide** Repos, sie sind privat.
2. Installieren: **Git**, **Visual Studio 2022 Community** mit „Desktopentwicklung mit C++“ **und** der Komponente „C++ MFC für neueste Buildtools (x86 und x64)“.
3. **Command & Conquer Generals Zero Hour** über Steam installieren (Sprache egal, unsere exe erkennt sie).
4. Code holen:
   ```
   git clone https://github.com/Gamertake1008/ZH-Engine.git
   cd ZH-Engine
   git checkout dx11
   ```
5. Bauen (in der „x86 Native Tools Command Prompt for VS 2022“):
   ```
   cmake --preset win32
   cmake --build build/win32 --config Release
   ```
   Ergebnis: `build\win32\GeneralsMD\Release\generalszh.exe`, Testprogramme in `build\win32\Core\Release\`.
6. **Testordner anlegen, nicht in den Steam-Ordner kopieren** (dort stürzt die exe mit GenTool ab): eigener Ordner mit Verknüpfungen auf die Spieldateien, siehe [[Technik-Fallen]] und [[Ist-Stand/Installation]].
7. Vault: dieses Repo klonen oder in Obsidian öffnen, Obsidian-Git-Plugin ist dabei.

## Zusammenarbeit mit zwei Claudes
- Claude liest zuerst [[CLAUDE]] und [[Start]] — dort stehen die Regeln (Deutsch, Determinismus, eigene Engine ohne Übernahmen).
- **Nicht beide gleichzeitig an denselben Dateien.** Jeder arbeitet auf einem **eigenen Zweig** (z. B. `kollege/<thema>`) und führt erst zusammen, wenn es fertig und getestet ist. `dx11` ist der Hauptzweig für den DirectX-11-Umbau.
- Vor dem Arbeiten immer `git pull`, danach committen und pushen, sonst sieht der andere nichts.
- Im Vault kurz in [[Plan/Roadmap]] eintragen, wer gerade woran arbeitet.
- Keine Spieldateien, keine exe, keine Replays mit fremden Namen ins Code-Repo.

## Was der Kollege NICHT machen soll (gilt seit 2026-12-07 nachmittags, bis es hier gelöscht wird)
Szene und Schatten (Weg 4f–4j) sind fertig. Der Haupt-PC macht jetzt Weg Schritt 5 ([[Plan/DirectX11]]): die restlichen Dateien mit D3D8-Begriffen (`W3DStatusCircle`, `W3DSnow`, `W3DSmudge`, `W3DTreeBuffer`, `W3DWaterTracks`, `W3DTerrainParticles`, `render2d`, `ww3d`, `W3DProfilerFrameCapture`, danach `shader.cpp`, `texturefilter.cpp`, `formconv.cpp`, `dx8renderer.cpp`, `sortingrenderer.cpp`). Damit nichts kollidiert:
- **Nicht auf den Zweig `dx11` pushen** und nichts in `dx11` zusammenführen. Eigene Arbeit nur auf `kollege/<thema>`.
- **Keinen Engine-Code ändern**, auch nicht auf dem eigenen Zweig: nichts unter `Core/`, `GeneralsMD/Code/` außer neuen Skripten in `scripts/`. Test-Patches zum Messen nur lokal anwenden (`git apply`, nach dem Bauen `git apply -R`), nie einchecken.
- **Keine Aufgaben aus dem Umbau übernehmen:** Weg Schritt 5 und die 64-Bit-Vorarbeit für Ton und Videos (Miles/Bink) macht der Haupt-PC.
- **Im Vault diese Notizen nicht bearbeiten:** [[Plan/Szene-und-Schatten]], [[Plan/Effekte]], [[Plan/64-Bit]], [[Entscheidungen]], [[Start]]. In [[Plan/DirectX11]] nur in den Abschnitten zu den eigenen Aufgaben schreiben (Werkzeuge, Prüflücken). Vor jedem Schreiben `git pull`, danach sofort pushen.

## Freie Aufgaben, die den DX11-Umbau nicht stören

Erledigt (2026-12-06/07, Einzelheiten in [[Plan/DirectX11]] bei Werkzeuge und Prüflücken und in [[Replays/Liste]]): Prüflücken-Replays wiederholbar gemacht, `all-maps.py` über alle 62 Karten bitgleich, Texture-Mapper gesucht (`emp-patriot.rep`), Bildschirmfilter im echten Spiel gesucht, Kartenerkennung auf NVIDIA (`chip=11`) geprüft. Die drei Skripte (`all-maps.py`, `texture-mappers.py`, `screen-filter-scripts.py`) sind seit 2026-12-07 in `dx11` übernommen; die Zweige `kollege/alle-karten`, `kollege/texture-mapper`, `kollege/bildschirmfilter` werden nicht mehr gebraucht.

Erledigt (2026-12-07): Umrisse hinter Gebäuden in allen Replays und zwei 8-Spieler-Gefechten gezählt (höchstens 6 Farben; **der Fall „8 oder mehr Farben“ wird nicht weiter gesucht**, er ist über `ZH_TEST_OCCLUSION8` geprüft, Entscheidung des Haupt-PCs). Blitze als `blitze.rep`. Textur-Schatten als Mod: Die INI wird geladen, auf NVIDIA aber nichts gezeichnet (siehe Aufgabe 1 unten). Einzelheiten in [[Replays/Liste]].

Erledigt (2026-12-07 nachmittags): Ursache der unsichtbaren Textur-Schatten auf NVIDIA (Viewport 0×0 und zwei Fehler beim Auftragen; daraufhin entschieden: **Textur-Schatten werden repariert**, das macht der Haupt-PC vor Weg 6, siehe [[Entscheidungen]]), Prüf-Frames für Weg Schritt 5 (Tabelle in [[Replays/Liste]], `effects-test.patch`), `textur-schatten.rep` mit Rezept. Die Dozer-Diagnose-INI entfällt damit.

Erledigt (2026-12-07 abends): `wellen.rep` (Bombardment Beach, Wellen in Frames 80/140/150), Gegenprobe Weg 5 auf NVIDIA (56/56 gleich), `all-maps.py --campaign` (Zweig `kollege/kampagnen`, 85 Karten). Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]] (Werkzeuge).

Erledigt (2026-12-07 nachts): Kampagnen-Abweichung erklärt (Ladebildschirm nach Wanduhr verschiebt nur den Client-Zufall, Logik gleich), graue Knöpfe mit Prüf-Frames (vom Haupt-PC gegen `render2d` geprüft), Texturfilter-Prüfbilder (9 Einstellungen), Gegenprobe NVIDIA Teil 2 (23/23). Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

### Neue Aufgaben (2026-12-08), in dieser Reihenfolge
Die kleinen Dateien von Weg Schritt 5 sind fertig. Als Nächstes baut der Haupt-PC die großen um: `shader.cpp` (wie jede Zeichnung gemischt, getestet und gefärbt wird), `texturefilter.cpp`, `formconv.cpp` (Textur-Formate), `dx8renderer.cpp` (Modelle, Abziehbilder), `sortingrenderer.cpp` (durchsichtige Dinge, nach Abstand sortiert). Dafür braucht er Prüfstellen. Immer die neueste exe von `dx11` bauen (vorher `git pull`), Bilder streng vergleichen: `imagediff --tolerance 0 --max-bad-percent 0`. Zählungen nur mit lokalem Test-Patch, nie einchecken.

1. ✅ teilweise (2026-12-08: 35 Kombinationen in 159 Läufen, 15 fehlen in messung1, 11 davon mit Prüfstelle, 4 gezeichnet, aber nicht im Bild; **offen:** `messung-wasser.rep` liegt auf dem zweiten PC nicht vor; siehe [[Replays/Liste]]) **Welche Shader-Einstellungen kommen im Spiel vor?** `ShaderClass` hat viele Schalter (Tiefentest, Tiefe schreiben, Mischen Quelle/Ziel, Alpha-Test, Nebel, Farbverlauf, Textur, Cull, Detail-Farbe/-Alpha …). Zähle mit einem lokalen Patch in `ShaderClass::Apply` jede vorkommende Kombination (die Bits von `ShaderBits`), getrennt nach: `messung1`, `messung-wasser`, allen Prüf-Replays, `all-maps.py` (alle Mehrspieler- und Kampagnenkarten) und dem Hauptmenü. Ergebnis: Tabelle „Kombination – wie oft – wo zuerst (Replay und Frame)“, und welche Kombinationen **nicht** in messung1/messung-wasser vorkommen. Für diese je eine wiederholbare Prüfstelle (Replay + Frame, zwei Läufe gleich). Ergebnis in [[Replays/Liste]] (eigener Abschnitt „Shader-Kombinationen“).
2. ✅ (2026-12-08: kommen nicht vor, kein `DecalSystemClass` im Spiel, 0 in 159 Läufen; siehe [[Replays/Liste]]) **Abziehbilder (`DecalMeshClass`, `dx8renderer.cpp` `Render_Decal_Meshes`, gezeichnet mit Z-Verschiebung 8):** Kommen sie in Zero Hour überhaupt vor? Wenn ja: wo (Replay + Frames, Pixelzahl wenn man sie mit einem lokalen Schalter weglässt), zwei Läufe gleich. Wenn nein: wodurch könnten sie entstehen (Modelle, INI, Mods)? Ergebnis in [[Replays/Liste]] (Tabelle Weg 5).
3. ✅ (2026-12-08: wirkt auf NVIDIA, wenn sie in `Options_Instance02.ini` steht; Stufe wird angenommen, Bild 1,6–3,5 % anders, zwei Läufe aber nicht pixelgleich; siehe [[Plan/DirectX11]]) **Kantenglättung (Prüflücke in [[Plan/DirectX11]]):** Auf dem Haupt-PC (AMD) sind die Aufnahmen bei `AntiAliasing = 0, 2, 4, 8` bitgleich. Prüfe auf NVIDIA: Ändert die Stufe das aufgenommene Bild? Welche Stufe meldet das Spiel nach dem Start zurück (`WW3D::Get_MSAA_Mode`, lokaler Log-Patch)? Lehnt das Gerät im Fenster ab (`CheckDeviceMultiSampleType`)? Wie bekommt man ein geglättetes Bild in die Aufnahme? Nur messen, kein Engine-Code. Ergebnis unter „Bekannte Prüflücken“ in [[Plan/DirectX11]] beim Punkt Kantenglättung.
4. ✅ (2026-12-08: kein Schalter, nur Notfall/16-Bit-Desktop; Prüfbilder mit lokalem Schalter, 19,3 % anders; NVIDIA lädt DXT1 als DXT2; siehe [[Replays/Liste]]) **16-Bit-Texturen und Textur-Formate (`formconv.cpp`):** Kann das Spiel Texturen in 16 Bit laden (Bit-Tiefe in `Options.ini`, Befehlszeile, Detailstufe)? Wenn ja: Prüfbilder in messung1 mit 16 Bit (Original-`Options.ini` vorher sichern, danach zurück), zwei Läufe gleich, Pixelzahl gegen 32 Bit. Dazu zählen (lokaler Patch beim Laden), welche Textur-Formate im Spiel vorkommen (DXT1/3/5, A8R8G8B8, R5G6B5, A4R4G4B4, L8 …). Ergebnis in [[Replays/Liste]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
