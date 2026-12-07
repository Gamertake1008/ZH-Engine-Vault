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

## Freie Aufgaben, die den DX11-Umbau nicht stören
Der DX11-Umbau (Weg Schritt 4, [[Plan/Effekte]]) ändert gerade laufend: `W3DShaderManager.*`, `Backend/DX8Effects.cpp`, `Backend/DX8Backend.cpp`, `Renderer.h`, `rendereffect.h`, `TerrainTex.*`, `W3DScorch.cpp`, `HeightMap.cpp`, `FlatHeightMap.cpp`, `W3DDisplay.cpp`, als Nächstes `getChipset` (4e) und `W3DScene`. **Diese Dateien nicht anfassen.** Die Aufgaben unten brauchen sie nicht.

Erledigt (2026-12-06/07): Prüflücken-Replays aufgenommen (`Replays/Liste.md`), Wasser-Gitter-Karte gefunden (CHI03, GLA01, USA06), `scripts/renderer/all-maps.py` (Zweig `kollege/alle-karten`, Beschreibung in [[Plan/DirectX11]], „Werkzeuge“).

Offen, in dieser Reihenfolge:
1. **Die Prüflücken-Replays prüfbar machen** (kein Code, am wichtigsten). Jedes Replay aus `Replays/` mit `-captureFrames` durchlaufen lassen (etwa alle 300 Frames ein Bild) und die Frames aussuchen, auf denen das Gesuchte wirklich im Bild ist (Schneefall, Fluss, Nacht, viele Einheiten). Dann jedes Replay **zweimal mit derselben exe** mit diesen Frames aufnehmen und mit `imagediff.exe` vergleichen: Nur Frames, die gleich herauskommen, taugen für den Bildvergleich (beim allerersten Start einer neuen exe können Rauchpartikel abweichen, dann noch einmal aufnehmen). Die gewählten Frames je Replay in `Replays/Liste.md` eintragen, dazu je ein kleines Beispielbild in `Replays/`. Reicht ein Replay nicht (zu kurz, nichts zu sehen), neu und länger aufnehmen.
2. **`all-maps.py` einmal ganz durchlaufen lassen**: alle 62 Karten zweimal mit derselben exe aufnehmen und notieren, welche Karten nicht bitgleich wiederholbar sind und warum (Zufall, Uhrzeit, Partikel). Ergebnis in [[Plan/DirectX11]] bei der Beschreibung von `all-maps.py`. Das braucht später der Vergleich DX8-exe gegen DX11-exe auf allen Karten (Weg Schritt 7).
3. **Prüflücke „Texture-Mapper“** (suchen, kein Engine-Code): herausfinden, welche Modelle bzw. Einheiten die seltenen Mapper benutzen (Grid, Rotate, Sine/Step/ZigZag, Random, Classic-/WS-/Grid-Environment, Edge, Screen, BumpEnv, Matrix, Composite; Liste in [[Plan/DirectX11]], „Bekannte Prüflücken“). Die Mapper stehen in den W3D-Modellen (Material-Argumente) bzw. in den INI-Dateien der Spieldaten. Ein Suchskript kommt als neue Datei unter `scripts/renderer/` auf einen eigenen Zweig. Danach ein Replay mit solchen Einheiten aufnehmen (wie Aufgabe 1) und in `Replays/Liste.md` eintragen.
4. **Bildschirmfilter im echten Spiel finden** (suchen): Welche Karten oder Kampagnen-Skripte lösen Schwarz-Weiß, Überblenden oder Zoom-Unschärfe aus (Skript-Aktionen `CAMERA_MOTION_BLUR`, `CAMERA_MOTION_BLUR_JUMP`, `CAMERA_MOTION_BLUR_FOLLOW`, die Schwarz-Weiß-Aktion in `ScriptActions.cpp`)? Bisher werden die Filter nur mit einem erzwungenen Testpatch geprüft. Ergebnis in [[Plan/DirectX11]] bei den Prüflücken; gibt es ein Gefecht damit, ein Replay aufnehmen. Wichtig: Mit Kantenglättung (`AntiAliasing` > 0 in der Options.ini) sind die Filter still aus ([[Technik-Fallen]]).

Danach, wenn 1–4 fertig sind:

5. **Kartenerkennung auf NVIDIA prüfen** (klein, nur mit NVIDIA-Karte). Das Spiel ordnet die Grafikkarte über eine Tabelle von 2002 ein (`W3DShaderManager::getChipset`): jede heutige NVIDIA-Karte gilt als „GeForce 4“ (Zahl 11), AMD und Intel über die Fähigkeiten als „Pixel-Shader 1.4“ (Zahl 12). Auf dem Haupt-PC (AMD) ist nur die 12 geprüft. Mit einer exe vom Zweig `dx11` + `filter-test.patch` (Kopie im Vault: `Werkzeuge/filter-test.patch`; im Engine-Repo mit `git apply` anwenden, nach dem Bauen mit `git apply -R` wieder entfernen, **nie einchecken**; `AntiAliasing = 0` ist dafür nicht nötig) ein Replay mit `-captureFrames` aufnehmen; in `capture_info.txt` muss `chip=11` stehen. Ergebnis in [[Plan/Effekte]] bei 4e.
6. **`W3DScene` und Schatten lesen und beschreiben** (nur lesen, kein Code). Das ist der übernächste große Umbau-Teil. Die Dateien ganz lesen (`GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DScene.cpp`, die Schatten im Ordner `…/W3DDevice/GameClient/Shadow/` daneben: `W3DShadow.cpp`, `W3DVolumetricShadow.cpp`, `W3DProjectedShadow.cpp`, `W3DBufferManager.cpp`, samt Headern und Aufrufern) und in einer neuen Notiz `Plan/Szene-und-Schatten.md` beschreiben, was sie **inhaltlich** tun: welche Durchgänge die Szene zeichnet und in welcher Reihenfolge (`SCENE_PASS_*`, `setCustomPassMode`), wie Schattenvolumen (Stencil) und Schatten-Aufkleber funktionieren, welche D3D8-Sonderwege es gibt (`DX8Wrapper::Set_DX8_*`, eigene Shader, Render-Ziele). Muster: [[Plan/Effekte]]. Nichts umbauen.
7. **Vorarbeit 64 Bit: Ton und Videos** (suchen und recherchieren, kein Code). Für 64 Bit müssen Miles (Ton) und Bink (Videos) ersetzt werden ([[Plan/64-Bit]]). Alle Stellen im Code auflisten, die Miles bzw. Bink benutzen (Dateien, Funktionen, was sie damit tun: 2D-/3D-Ton, Streams, Musik, Sprache, Videos im Menü/Ladebildschirm). Freie Ersatz-Bibliotheken vergleichen (z. B. OpenAL Soft, miniaudio, FFmpeg): Lizenz, Aufwand, was ginge verloren (Formate, Effekte wie Hall). Alles in [[Plan/64-Bit]] eintragen.
8. **Mismatch-Fälle sammeln** (ohne Code, läuft nebenher). Bei euren LAN-Runden jeden Mismatch notieren: Datum, Karte, Spielerzahl, nach wie vielen Minuten, wer betroffen war, welche exe; die Replays aller Spieler aufheben (Ordner `Replays/Mismatch/` im Vault, eine Zeile je Fall in `Replays/Mismatch/Liste.md`). Das braucht später die Logik-Etappe ([[Offene-Fragen]], Frage 2).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
