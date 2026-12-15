# Anleitung: Mitarbeiten auf einem zweiten PC

## Was liegt wo
| Was | Wo | Wie kommt es zum Kollegen |
|---|---|---|
| **Wissen, Pläne, Messungen** (dieser Vault) | GitHub `Gamertake1008/ZH-Engine-Vault` | Obsidian-Git synchronisiert automatisch (alle 5 Min + beim Start) |
| **Engine-Quellcode** (alle Code-Änderungen) | GitHub `Gamertake1008/ZH-Engine` | `git pull` — Änderungen landen dort, sobald sie committet und gepusht sind (nicht automatisch beim Speichern) |
| **Spieldateien** (`.big`, Texturen, Modelle, Musik von EA) | **nur lokal**, eigene Steam-Installation | **Werden nie hochgeladen** (Urheberrecht EA). Jeder braucht Zero Hour selbst auf Steam |
| Fertige exe (`generalszh.exe`) | wird aus dem Code gebaut | jeder baut selbst |
| **Launcher-Code und Veröffentlichen** | nur beim Haupt-PC (kein GitHub); der Kollege bekommt eine ZIP, Schlüssel nur persönlich | [[Anleitung-Veroeffentlichen]] |

Wir haben **keine Spieldateien verändert** — alle Änderungen stecken im Code (z. B. die Steam-Fixes für Installationspfad und Sprache). Deshalb reicht Code + eigene Steam-Version.

## Einrichten (einmalig)
1. Auf GitHub als **Mitarbeiter eingeladen** werden (Besitzer: Repo → Settings → Collaborators → Add people) — für **beide** Repos (der Vault ist privat; das Engine-Repo ist seit 2026-12-15 öffentlich, zum Pushen braucht es trotzdem die Einladung).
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
   Ergebnis: `build\win32\GeneralsMD\Release\generalszh.exe` (DirectX 11), Testprogramme in `build\win32\Core\Release\`. Die x64-Presets (`win64`, mit vcpkg, OpenAL, FFmpeg) gibt es erst auf `kollege/x64` und den Zweigen darauf, bis sie in `dx11` sind ([[Plan/64-Bit]]).
6. **Testordner anlegen, nicht in den Steam-Ordner kopieren** (dort stürzt die exe mit GenTool ab): eigener Ordner mit Verknüpfungen auf die Spieldateien, siehe [[Technik-Fallen]] und [[Ist-Stand/Installation]].
7. Vault: dieses Repo klonen oder in Obsidian öffnen, Obsidian-Git-Plugin ist dabei.

## Zusammenarbeit mit zwei Claudes
- Claude liest zuerst [[CLAUDE]] und [[Start]] — dort stehen die Regeln (Deutsch, Determinismus, eigene Engine ohne Übernahmen).
- **Nicht beide gleichzeitig an denselben Dateien.** Jeder arbeitet auf einem **eigenen Zweig** (z. B. `kollege/<thema>`) und führt erst zusammen, wenn es fertig und getestet ist. `dx11` ist der Hauptzweig.
- Vor dem Arbeiten immer `git pull`, danach committen und pushen, sonst sieht der andere nichts.
- Im Vault kurz in [[Plan/Roadmap]] eintragen, wer gerade woran arbeitet.
- Keine Spieldateien, keine exe, keine Replays mit fremden Namen ins Code-Repo.

## Stand der Zusammenarbeit (2026-12-15)
- **Die Übergabe vom 2026-12-11 ist beendet** (galt bis 2026-12-15, 21 Uhr). Alle Aufgaben bis 43 sind erledigt, ihre Ergebnisse stehen in [[Plan/DirectX11]], [[Plan/64-Bit]], [[Plan/Retail-Schalter]], [[Plan/Logik]] und [[Replays/Liste]]. Die alten Aufgabenlisten, Sperrlisten und Übergabe-Abschnitte sind gelöscht (stehen im Git-Verlauf des Vaults).
- **Was der Kollege seitdem gebaut hat und was davon noch nicht in `dx11` ist:** [[Plan/Roadmap]], „Wer arbeitet gerade woran“.
- **Launcher:** Es gilt nur der eigene Judgement-Launcher des Nutzers ([[Plan/Launcher]]). Am Launcher des Kollegen (`kollege/launcher`) wird nicht weitergearbeitet, und in den Kanal `releases` kommt nichts Neues, bis der Nutzer über die Updates entschieden hat.
- **Neue Aufgaben** für den Kollegen stehen hier, sobald sie mit dem Nutzer abgesprochen sind. Bis dahin: nichts nach `dx11` pushen und nichts in `dx11` zusammenführen; eigene Arbeit nur auf `kollege/<thema>`.
- Regeln wie immer ([[CLAUDE]]): erst messen, Determinismus ist heilig, Test-Patches nie einchecken (auch nicht in verteilte Builds), Spiele nur mit `-mute` (nie `-noaudio`) und nie hängen lassen, vor jedem Push `git pull`, nach jedem Schritt Vault und [[Plan/Roadmap]] nachführen.
