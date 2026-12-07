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

## Was der Kollege NICHT machen soll (gilt seit 2026-12-07, bis es hier gelöscht wird)
Der Haupt-PC arbeitet am DX11-Umbau, Weg Schritt 4h–4j ([[Plan/Szene-und-Schatten]]). Damit nichts kollidiert:
- **Nicht auf den Zweig `dx11` pushen** und nichts in `dx11` zusammenführen. Eigene Arbeit nur auf `kollege/<thema>`.
- **Diese Engine-Dateien nicht anfassen** (auch nicht auf dem eigenen Zweig, sonst gibt es später Konflikte):
  - Szene und Schatten: `W3DScene.*`, alles in `GameClient/Shadow/` (`W3DShadow.*`, `W3DVolumetricShadow.*`, `W3DProjectedShadow.*`, `W3DBufferManager.*`), `GameClient/Shadow.h`, `DrawableInfo.h`
  - Szenen-Grundklasse: `WW3D2/scene.cpp`, `WW3D2/scene.h`
  - Renderer und Backend: `Renderer.h`, `rendereffect.h`, `Backend/DX8Backend.cpp`, `Backend/DX8Effects.cpp`, `dx8wrapper.*`, `dx8caps.*`
  - Dazu alles, was schon im Umbau steckt: `W3DShaderManager.*`, `TerrainTex.*`, `W3DScorch.cpp`, `HeightMap.cpp`, `FlatHeightMap.cpp`, `W3DWater.cpp`, `W3DView.cpp`, `W3DDisplay.cpp`
  - Prüfskripte des Haupt-PCs: `scripts/renderer/port-check.ps1`, `count-d3d-terms.py`
- **Keine Aufgaben aus dem Umbau übernehmen:** Szene/Schatten (4f–4j) und die 64-Bit-Vorarbeit für Ton und Videos (Miles/Bink) macht der Haupt-PC.
- **Im Vault diese Notizen nicht bearbeiten:** [[Plan/Szene-und-Schatten]], [[Plan/Effekte]], [[Plan/64-Bit]], [[Entscheidungen]], [[Start]]. In [[Plan/DirectX11]] nur in den Abschnitten zu den eigenen Aufgaben schreiben (Werkzeuge/`all-maps.py`, Prüflücken), nichts anderes umstellen. Vor jedem Schreiben `git pull`, danach sofort pushen.

Die freien Aufgaben unten brauchen keine dieser Dateien.

## Freie Aufgaben, die den DX11-Umbau nicht stören

Erledigt (2026-12-06/07, Einzelheiten in [[Plan/DirectX11]] bei Werkzeuge und Prüflücken und in [[Replays/Liste]]): Prüflücken-Replays wiederholbar gemacht, `all-maps.py` über alle 62 Karten bitgleich, Texture-Mapper gesucht (`emp-patriot.rep`), Bildschirmfilter im echten Spiel gesucht, Kartenerkennung auf NVIDIA (`chip=11`) geprüft. Die drei Skripte (`all-maps.py`, `texture-mappers.py`, `screen-filter-scripts.py`) sind seit 2026-12-07 in `dx11` übernommen; die Zweige `kollege/alle-karten`, `kollege/texture-mapper`, `kollege/bildschirmfilter` werden nicht mehr gebraucht.

### Neue Aufgaben (2026-12-07), in dieser Reihenfolge
Alle drei liefern Prüfungen für den Umbau des Haupt-PCs, ohne Engine-Code zu ändern. Test-Patches werden **nur lokal** angewendet (`git apply`, nach dem Bauen `git apply -R`) und **nie eingecheckt** – das gilt auch für gesperrte Dateien wie `W3DScene.cpp`: lokal patchen zum Messen ist erlaubt, ändern und einchecken nicht. Immer die neueste exe von `dx11` bauen (vorher `git pull`).

> **Stand 2026-12-07 (zweiter PC):** Aufgabe 1: alle 5 Replays und ein selbst gespieltes 8-Spieler-Gefecht (Fortress Avalanche, 7 KI) gezählt, überall `clears=0`. Ein zweites Gefecht (Whiteout, 7 KI in einem Team) kam auf höchstens 5 Farben, das erste auf 6, weil Einheiten im Nebel nicht zählen. Der 8-Farben-Fall ist noch nicht gefunden. Aufgabe 2 hängt: Die Mod-INI wird geladen, aber auf dem zweiten PC (NVIDIA RTX 3060) sind Textur-Schatten unsichtbar, auch mit `projection-test.patch` auf `45ee65fe2` (gezählt 2.546, zu sehen keiner). Vorschlag: Der Haupt-PC prüft die Diagnose-INI auf seiner AMD-Karte. **Aufgabe 3 erledigt:** `blitze.rep` (Rocky Rampage), 13 Blitz-Frames in zwei Läufen pixelgleich. Einzelheiten in [[Replays/Liste]].

1. **Umrisse hinter Gebäuden zählen** (für 4h). Mit `Werkzeuge/occlusion-test.patch` (Vault) eine exe bauen und alle Replays aus [[Replays/Liste]] abspielen, jeweils mit `-captureFrames` (Frames aus der Liste) und der Umgebungsvariable `ZH_TEST_OCCLUSION_LOG=<Pfad>\occ-<replay>.txt`. Die Datei enthält am Ende `frames=… fills=… clears=…`: `frames` = Bilder mit Einheiten hinter Gebäuden, `fills` = gezeichnete Umriss-Rechtecke, `clears` = wie oft der seltene Fall „8 oder mehr sichtbare Spielerfarben“ vorkam (ohne `ZH_TEST_OCCLUSION8` zu setzen!). Ergebnis als Tabelle in [[Replays/Liste]]. Ist `clears` überall 0: ein Gefecht auf einer 8-Spieler-Karte mit 7 KI-Gegnern aufnehmen und die Kamera dorthin stellen, wo Einheiten vieler Farben hinter Gebäuden stehen (z. B. Mitte der Karte, wenn alle angreifen), bis die Zählung `clears > 0` zeigt; dann die Frames suchen, in denen es passiert, und wie bei Aufgabe 1 der alten Liste prüfen, dass zwei Läufe pixelgleich sind.
2. **Textur-Schatten als Mod testen** (für 4j). Der Textur-Schatten `SHADOW_PROJECTION` bleibt für Mods ([[Entscheidungen]]), aber kein Originalobjekt nutzt ihn. Herausfinden, wie eine Mod ihn einschaltet: eine INI-Datei mit `Shadow = SHADOW_PROJECTION` für ein oder zwei Einheiten (z. B. Humvee, Crusader) lose in den **eigenen Testordner** legen (Ordner `Data\INI\...`, wie Mods es tun; nie in die Steam-Installation, nie ins Repo). Prüfen: Lädt das Spiel sie? Sieht man den Schatten (Bildschirmfoto)? Läuft ein damit aufgenommenes Replay wiederholbar (zwei Läufe pixelgleich)? Dann das Replay (`textur-schatten.rep`), die INI-Datei (als Text in [[Replays/Liste]] oder als Datei `Replays/textur-schatten-mod.ini`) und die Frames in [[Replays/Liste]] eintragen. Danach die INI-Datei aus dem Testordner wieder entfernen, sonst verfälscht sie alle anderen Messungen.
3. ✅ **Skript-Blenden prüfbar machen** (`W3DStatusCircle`, eigener Fund aus der alten Aufgabe 4). Ein Gefecht auf **Eastern Everglades** oder **Rocky Rampage** aufnehmen, in dem die Blitze (Skript `Rain / Lightning`, Addieren-Blende, 5 Logik-Frames lang) zu sehen sind. Frames finden, die mitten in einem Blitz liegen (Bild deutlich heller), und zwei Läufe pixelgleich prüfen. Eintrag in [[Replays/Liste]] wie bei den anderen.

`W3DScene` und die Schatten sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
