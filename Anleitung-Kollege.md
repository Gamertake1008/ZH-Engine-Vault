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
Der DX11-Umbau (Weg Schritt 4, [[Plan/Effekte]]) ändert gerade laufend: `W3DShaderManager.cpp`, `Backend/DX8Effects.cpp`, `Renderer.h`, `rendereffect.h`, `TerrainTex.*`, `W3DScorch.cpp`, `HeightMap.cpp`, `FlatHeightMap.cpp`, `W3DDisplay.cpp`, als Nächstes die Bildschirmfilter und `W3DScene`. **Diese Dateien nicht anfassen.** Die Aufgaben unten brauchen sie nicht.

1. **Replays für die Prüflücken aufnehmen** (kein Code, am wichtigsten). Die beiden Mess-Replays zeigen vieles nie ([[Plan/DirectX11]], „Bekannte Prüflücken“). Gebraucht werden kurze Gefechte (5–10 Minuten, gegen KI reicht), aufgenommen mit der **selbst gebauten** `generalszh.exe` vom Zweig `dx11` (nicht mit dem Original von Steam, sonst laufen sie bei uns nicht gleich ab):
   - eine Karte mit **Schneefall**,
   - eine Karte mit **Fluss** (z. B. „Winding River“, „Tournament City“),
   - eine **Nachtkarte** (Nebel),
   - ein, zwei Partien mit **vielen Einheiten, Explosionen, allen Fraktionen** (für seltene Modell-Effekte und Texture-Mapper).
   Danach prüfen, dass jedes Replay mit derselben exe bis zum Ende abläuft (`generalszh.exe -replay <name>.rep`, keine Meldung über Abweichung). Die `.rep`-Dateien kommen in den Vault-Ordner `Replays/`, je eine Zeile in `Replays/Liste.md`: Dateiname, Karte, Länge in Frames, was zu sehen ist (Schnee ab Minute 2 …).
2. **Die Karte mit dem Wasser-Gitter finden** (reine Suche). Das Gitter erscheint nur, wenn ein Karten-Skript `enableWaterGrid` aufruft (Wegpunkt `WaveGuide1`). Die Karten des Spiels danach durchsuchen und das Ergebnis in [[Plan/DirectX11]] bei den Prüflücken eintragen.
3. **Vorarbeit „alle Karten automatisch prüfen“** (Weg Schritt 7, Programmieraufgabe). Ein Skript (neue Datei unter `scripts/renderer/`), das jede Karte ohne Mausklick lädt und an festen Stellen Bilder aufnimmt (`-captureFrames`), damit später DX8- und DX11-exe für alle Karten verglichen werden können. Erst herausfinden, wie eine Karte per Befehlszeile startet. Falls dafür Engine-Code nötig ist: nur in Dateien außerhalb der Liste oben, auf eigenem Zweig `kollege/alle-karten`, vorher in [[Plan/Roadmap]] eintragen.

Für Aufgabe 1 und 2 läuft das Spiel auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
