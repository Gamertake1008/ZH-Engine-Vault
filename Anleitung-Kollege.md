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

### Neue Aufgaben (2026-12-07 nachts), in dieser Reihenfolge
Immer die neueste exe von `dx11` bauen (vorher `git pull`). Bilder streng vergleichen: `imagediff --tolerance 0 --max-bad-percent 0`.

1. ✅ (2026-12-07 nachts: Logik gleich; Ladebildschirm zeichnet alle 500 ms Wanduhr, `GameLogic.cpp:1962`, verschiebt den Client-Zufall; siehe [[Plan/DirectX11]]) **Kampagnenkarten: Warum weicht der erste Lauf ab?** Lauf a hatte auf CHI01, CHI05, CHI06 andere Bilder (Zivilisten stehen woanders, Markise flattert anders), b, c, d waren gleich. Das ist **Spiellogik**, und Determinismus ist heilig: Bitte die Ursache finden. Fragen: Lässt es sich wiederholen (z. B. erster Start nach dem Bauen, erster Start nach dem PC-Neustart, leerer Zwischenspeicher/`*.ini`-Cache, andere Reihenfolge der Karten)? Hängt es an Zeit (Uhr, `timeGetTime`, Bildrate) oder an Dateien, die beim ersten Lauf erst angelegt werden? Nur messen und beschreiben, **keinen Engine-Code ändern**; Mess-Einbauten nur als lokaler Test-Patch. Ergebnis bei den Kampagnenkarten in [[Plan/DirectX11]] (Werkzeuge).
2. ✅ (2026-12-07 nachts: nur in der Leiste unten, nie in Menüs; Prüf-Frames tournament-city `3650,5850`, textur-schatten `1550,6900,7800`, blitze `6340,7000,8000`, zwei Läufe gleich; siehe [[Replays/Liste]]) **Graue Knöpfe finden** (`render2d`, die nächste Datei des Haupt-PCs). Gesperrte Knöpfe werden grau gezeichnet (`W3DPushButton` → `DRAW_IMAGE_GRAYSCALE` → `Render2DClass::Enable_Grayscale`). Wo kommen sie vor: im Hauptmenü und seinen Untermenüs (z. B. Gefecht einrichten, Optionen), in der Befehlsleiste beim Abspielen eines Replays? Gesucht: Stellen, die sich ohne Mausklick wiederholbar aufnehmen lassen (Replay-Frames oder ein Menü, das `-nologo` + Skript erreicht), mit Bildnummern, und je Stelle die Pixelzahl, wenn man die Graustufen abschaltet (eigener Schalter im lokalen `effects-test.patch`, z. B. `ZH_TEST_EFFECTS_OFF=grayscale` zeichnet die Knöpfe normal). Zwei Läufe pixelgleich. Eintrag in die Tabelle in [[Replays/Liste]].
3. ✅ (2026-12-07 nachts: nur `TextureFilter` und `AnisotropyLevel` in `Options_Instance02.ini`; 9 Einstellungen × 9 Bilder, je zwei Läufe gleich; Rezept in [[Replays/Liste]]) **Texturfilter-Einstellungen** (Vorarbeit für `texturefilter.cpp` und `shader.cpp`). Welche Einstellungen des Spiels ändern, wie Texturen gefiltert werden (bilinear, trilinear, anisotrop, Mip-Stufen, Texturqualität/`TextureReduction`, Detailstufe niedrig/mittel/hoch in `Options.ini` und `GameLOD.ini`)? Für jede Einstellung, die das Bild ändert: ein Satz Prüf-Frames in `messung1` und `tournament-city`, aufgenommen mit der jeweiligen `Options.ini` (Original-`Options.ini` vorher sichern und danach zurück), zwei Läufe pixelgleich, Pixelzahl gegen die Standard-Einstellung. Ergebnis als Tabelle in [[Replays/Liste]] mit dem Rezept (welche Zeile in `Options.ini`).
4. ✅ (2026-12-07 nachts: `017524e9` gegen `6542bb6c7`, 23 von 23 gleich; siehe [[Replays/Liste]]) **Gegenprobe auf NVIDIA, Teil 2:** Sobald in [[Plan/DirectX11]] bei Weg 5 `W3DWaterTracks` abgehakt ist: Bäume (`lights-out` 3840–4020, `blitze` 5480–5640), Gelände-Partikel (`tournament-city` mit Test-INI, `Werkzeuge/conforming_ini.py`) und Wellen (`wellen` 80/140/150) mit der neuesten `dx11`-exe gegen deine exe von `6542bb6c7`. Ergebnis unter der Tabelle in [[Replays/Liste]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
