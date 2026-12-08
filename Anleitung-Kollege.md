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

## Was der Kollege NICHT machen soll (gilt seit 2026-12-08, bis es hier gelöscht wird)
Der Haupt-PC macht DirectX 11 (Weg Schritt 5 in [[Plan/DirectX11]] ist bis auf Bezier fertig, die Textur-Schatten sind repariert, Weg Schritt 6 läuft). **Achtung beim Zusammenführen von `kollege/x64` (seit 2026-12-08, `dx11` `f7ab5c44f`):** Der DX8-Teil ist die eigene Bibliothek `z_ww3d2_dx8`. `d3d8lib` hängt nicht mehr an `core_wwcommon` und `corei_gameengine_public`, Tastatur und Maus nehmen `deps_dinput`. Wer eine neue exe oder ein Werkzeug baut, muss `z_ww3d2_dx8` dazu verlinken. Seit `ef7aeacaa` gibt es die zweite exe `generalszh-dx11.exe` (Ziel `z_generals_dx11`, Renderer `z_ww3d2_d3d11`); beide Spiel-exe entstehen aus der Funktion `add_game_executable` in `GeneralsMD/Code/Main/CMakeLists.txt`. Die Schalter heißen jetzt `Render_Is_Windowed`/`Render_Preserve_FPU` (`ww3d.h`). Prüfung danach: `python scripts/renderer/d3d8-readers.py`. Der Kollege macht seit 2026-12-08 die **64-Bit-Vorarbeit** (Nutzer, [[Entscheidungen]]). Damit nichts kollidiert:
- **Nicht auf den Zweig `dx11` pushen** und nichts in `dx11` zusammenführen. Eigene Arbeit nur auf `kollege/<thema>`, die 64-Bit-Vorarbeit auf `kollege/x64`. Ist ein Teil fertig und geprüft, im Vault in [[Plan/64-Bit]] eintragen; der Haupt-PC sieht den Diff durch und führt ihn in `dx11` zusammen.
- **Engine-Code nur auf `kollege/x64` und nur für die 64-Bit-Vorarbeit.** Ohne Absprache nicht anfassen:
  - alles Grafische: `Core/Libraries/Source/WWVegas/WW3D2/` (samt `Renderer.h`, `Backend/`, `dx8*`), `W3DDevice/`, `GeneralsMD/Code/Libraries/Source/WWVegas/WW3D2/`;
  - die Spiellogik und den logik-nahen Ton: `GameLogic/`, `Core/GameEngine/Source/Common/Audio/GameAudio.cpp`, `AudioEventRTS.cpp` (dort wird der Logik-Zufall gezogen, [[Technik-Fallen]]).
  - Braucht eine 64-Bit-Korrektur eine dieser Stellen: aufschreiben (Datei, Zeile, was und warum), der Haupt-PC macht sie.
- Für Messaufgaben gilt weiter: Test-Patches nur lokal (`git apply`, nach dem Bauen `git apply -R`), nie einchecken.
- **Nicht abschreiben:** Weder von TheSuperHackers (nach 2026-12-04) noch von GeneralsX oder anderen Forks Code übernehmen. Lesen, um zu verstehen, wie andere ein Problem gelöst haben, ist in Ordnung; gebaut wird selbst ([[CLAUDE]]).
- **Im Vault diese Notizen nicht bearbeiten:** [[Plan/Szene-und-Schatten]], [[Plan/Effekte]], [[Entscheidungen]], [[Start]]. In [[Plan/DirectX11]] nur in den Abschnitten zu den eigenen Aufgaben schreiben (Werkzeuge, Prüflücken). [[Plan/64-Bit]] gehört jetzt dem Kollegen. Vor jedem Schreiben `git pull`, danach sofort pushen.

## Freie Aufgaben, die den DX11-Umbau nicht stören

Erledigt (2026-12-06/07, Einzelheiten in [[Plan/DirectX11]] bei Werkzeuge und Prüflücken und in [[Replays/Liste]]): Prüflücken-Replays wiederholbar gemacht, `all-maps.py` über alle 62 Karten bitgleich, Texture-Mapper gesucht (`emp-patriot.rep`), Bildschirmfilter im echten Spiel gesucht, Kartenerkennung auf NVIDIA (`chip=11`) geprüft. Die drei Skripte (`all-maps.py`, `texture-mappers.py`, `screen-filter-scripts.py`) sind seit 2026-12-07 in `dx11` übernommen; die Zweige `kollege/alle-karten`, `kollege/texture-mapper`, `kollege/bildschirmfilter` werden nicht mehr gebraucht.

Erledigt (2026-12-07): Umrisse hinter Gebäuden in allen Replays und zwei 8-Spieler-Gefechten gezählt (höchstens 6 Farben; **der Fall „8 oder mehr Farben“ wird nicht weiter gesucht**, er ist über `ZH_TEST_OCCLUSION8` geprüft, Entscheidung des Haupt-PCs). Blitze als `blitze.rep`. Textur-Schatten als Mod: Die INI wird geladen, auf NVIDIA aber nichts gezeichnet (siehe Aufgabe 1 unten). Einzelheiten in [[Replays/Liste]].

Erledigt (2026-12-07 nachmittags): Ursache der unsichtbaren Textur-Schatten auf NVIDIA (Viewport 0×0 und zwei Fehler beim Auftragen; daraufhin entschieden: **Textur-Schatten werden repariert**, das macht der Haupt-PC vor Weg 6, siehe [[Entscheidungen]]), Prüf-Frames für Weg Schritt 5 (Tabelle in [[Replays/Liste]], `effects-test.patch`), `textur-schatten.rep` mit Rezept. Die Dozer-Diagnose-INI entfällt damit.

Erledigt (2026-12-07 abends): `wellen.rep` (Bombardment Beach, Wellen in Frames 80/140/150), Gegenprobe Weg 5 auf NVIDIA (56/56 gleich), `all-maps.py --campaign` (Zweig `kollege/kampagnen`, 85 Karten). Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]] (Werkzeuge).

Erledigt (2026-12-07 nachts): Kampagnen-Abweichung erklärt (Ladebildschirm nach Wanduhr verschiebt nur den Client-Zufall, Logik gleich), graue Knöpfe mit Prüf-Frames (vom Haupt-PC gegen `render2d` geprüft), Texturfilter-Prüfbilder (9 Einstellungen), Gegenprobe NVIDIA Teil 2 (23/23). Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

Erledigt (2026-12-08 früh): 35 Shader-Kombinationen gezählt (15 nicht in messung1, 11 mit Prüfstelle), Abziehbilder kommen nicht vor, Kantenglättung auf NVIDIA, 16-Bit-Texturen und Textur-Formate. Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

Erledigt (2026-12-08 tags): messung-wasser gezählt (in beiden Haupt-Replays fehlen noch 10 Shader-Kombinationen), dynamische Detailstufe und Logik (EA hat die Logik-Werte stillgelegt, eine Mod-INI lässt Partien auseinanderlaufen), Sortier-Renderer (5 von 10 Aufrufern mit Prüfstelle) und Modelle (Ausblenden, Ketten, skaliert nie). Einzelheiten in [[Technik-Fallen]] und [[Replays/Liste]].

Erledigt (2026-12-08 nachmittags): NVIDIA mit den neuen Aufnahme-Regeln 78/78 gleich, Kampagne unter Last 847/850 (Rest: Maus-Tooltip nach 800 ms echter Zeit), Flackern auf NVIDIA 0 von 480 Läufen (hängt am Haupt-PC), statische Detailstufe bei Gefechten sicher, Kamerafahrten nur im Einzelspieler. Einzelheiten in [[Plan/DirectX11]], [[Offene-Fragen]] und [[Technik-Fallen]]. Der Tooltip-Fix ist drin (`f02617ddd`), die Flacker-Messung mit deiner Patch-exe macht der Haupt-PC.

Erledigt (2026-12-08 abends): Farbmaske im Gelände gezählt (Prüfstelle messung-wasser 2400/3600/4800), Drahtgitter nur über die Debug-Taste, die 52 `W3DDisplay`-Aufrufe sind toter `EXTENDED_STATS`-Code (der Haupt-PC löscht ihn), Kampagnen werden nie als Replay aufgenommen. Einzelheiten in [[Replays/Liste]], [[Plan/DirectX11]] und [[Technik-Fallen]].

### Neue Aufgaben (2026-12-08 spät), in dieser Reihenfolge
**Was sich geändert hat** (Haupt-PC, `dx11`): `f02617ddd` beim Aufnehmen kein Maus-Tooltip mehr, neuer Schalter `-mute`; `ab21da023` mit `-mute` laufen Videos ohne Tonspur. `e66a8a4bd` dabei bleibt der Bink-Tonkanal belegt (sonst zeichnete das Menü bei jedem Start anders). Stumm startest du nur noch mit `-mute` (alle Lautstärken 0, Ton bleibt an); die Skripte machen das schon. **Nie `-noaudio`:** Das überspringt Kartenskript-Sounds, die den Logik-Zufall ziehen, und das Replay meldet einen Mismatch ([[Technik-Fallen]]). `Werkzeuge/capture.patch` ist neu, die Basis-exe also neu bauen (`0e728c77d` + `capture.patch` + `sky.patch`), sonst kennt sie `-mute` nicht und spielt mit Ton.

Immer vorher `git pull` (Engine und Vault), neueste `dx11` bauen, Bilder nur streng vergleichen (`imagediff --tolerance 0 --max-bad-percent 0`), Test-Patches nur lokal. Optionsdateien vorher sichern und danach per Hash prüfen. **Instanz-Falle:** Parallele Spiele lesen `Options_Instance02.ini`, `03` … ([[Technik-Fallen]]); keine übrigen Spiele laufen lassen.

1. ✅ **Gegenprobe auf NVIDIA: Tooltip und `-mute`.** Erledigt 2026-12-08 spät: Stille ohne Mismatch, 78/78, Kampagne 839/850 (nur ein nicht wiederholbarer Lauf weicht ab, kein Tooltip), siehe [[Plan/DirectX11]], Werkzeuge.
   - Stille: `Werkzeuge\mute-test.ps1 -GameDir D:\ZH-Engine-Test -Exe <exe>` (braucht `peak.cs` daneben), einmal mit der Port-exe, einmal mit der Basis-exe. Erwartet: alle 9 Replays „lautester Wert 0“, „kein Mismatch“, keine Zeitüberschreitung; die Kontrolle ohne `-mute` über 0. Achtung: Die Kontrolle ist am Anfang 15 Sekunden zu hören.
   - Streng: alle 11 Prüf-Replays mit `multi-check.ps1 -MaxParallel 12` wie bei deiner Gegenprobe heute Nachmittag ([[Plan/DirectX11]], Werkzeuge). Erwartet 78 von 78 gleich.
   - Kampagne unter Last noch einmal wie Lauf b von heute Nachmittag (24 Rechenprozesse und ein Build nebenbei). Vorher 847 von 850, die 3 Reste waren der Tooltip. Erwartet jetzt 850 von 850. Wenn nicht: Rechteck und Ursache wie beim Tooltip beschreiben.
2. ~~Welche Dateien binden `dx8wrapper.h` ohne Bedarf ein?~~ **Entfällt (2026-12-08 abends):** Der Haupt-PC hat die Einbindungen selbst entfernt, nur Bezier bindet noch D3DX ein.
3. ✅ **Textur-Schatten: Prüfstellen für die Reparatur.** Erledigt 2026-12-08 spät, [[Replays/Liste]] Punkt 8. Vor Schritt 6 repariert der Haupt-PC die Textur-Schatten (Umriss in richtiger Größe, mit eigener Kopie projizieren, Farbe festlegen, [[Entscheidungen]]). Dafür braucht er Bilder, an denen man jeden Teil sieht. Mit `projection-test.patch` (`ZH_TEST_PROJECTION=1`, nur lokal) die 9 Prüf-Replays an vielen Frames aufnehmen und die Zähler (`projshadows`, `terrain`, `objects`, `toolarge`) je Frame mitschreiben. Gesucht, je mit Replay, Frame, Zählerwerten und was dort steht:
   - a) Schatten auf Gelände nah an der Kamera, b) Schatten auf Modellen (`objects` > 0, z. B. Einheit neben Gebäude), c) große Fläche (`toolarge` > 0, sonst mit `proj-kachelzwang.patch`), d) Nacht (`lights-out`), e) Schatten am Rand von Nebel oder Schwarz.
   - Je Stelle zwei Läufe: Sind die Zähler gleich? Auf NVIDIA sieht man den Schatten heute nicht (Punkt 7 im Abschnitt Textur-Schatten); die Bilder nimmt danach der Haupt-PC auf. Ergebnis in [[Replays/Liste]], Abschnitt Textur-Schatten.

Aufgaben 1–3: nur messen und beschreiben, kein Engine-Code. Ergebnisse kurz auch in [[Plan/Roadmap]]. (Die Kantenglättung hattest du heute früh schon geklärt; die Wiederholung auf AMD mit `Options_Instance02.ini` macht der Haupt-PC.)

### 64-Bit-Vorarbeit (Zweig `kollege/x64`, nach den Aufgaben 1–3)
Ziel: Alles, was 64 Bit außer der Grafik braucht, so vorbereiten, dass nach DirectX 11 nur noch zusammengesteckt werden muss. Plan und Hintergrund: [[Plan/64-Bit]]. Die 64-Bit-exe selbst kann erst laufen, wenn DirectX 11 fertig ist (Windows hat kein 64-Bit-D3D8). Bis dahin wird alles in der normalen 32-Bit-exe gebaut und geprüft.

Zweig anlegen: `git fetch`, `git checkout -b kollege/x64 origin/dx11`, `git push -u origin kollege/x64`. Regelmäßig `git merge origin/dx11`, damit der Zweig nicht wegläuft.

**Determinismus ist heilig, gerade beim Ton.** Kartenskript-Sounds ziehen den Logik-Zufall, und mehrere Logik-Module fragen ab, ob ihr Sound noch läuft ([[Technik-Fallen]], [[Plan/64-Bit]]). Jede Änderung: alle Prüf-Replays bis zum Ende ohne Mismatch (`Werkzeuge\mute-test.ps1` meldet Mismatch und Zeitüberschreitung), streng gegen die `dx11`-exe (`multi-check.ps1`, 78/78), `-mute` muss weiter ganz stumm sein.

1. ✅ **Bestandsaufnahme** (nur lesen, Ergebnis in [[Plan/64-Bit]]; erledigt 2026-12-08 spät, Zweig `kollege/x64` angelegt):
   - **Ton:** Welche Funktionen von `AudioManager` setzt `MilesAudioManager` um (Tabelle: Funktion, wofür)? Welche Miles-Eigenheiten bestimmen, was zu hören ist und was die Logik über `isCurrentlyPlaying` sieht: Zahl der 2D- und 3D-Kanäle (`AudioSettings`), wer bei vollen Kanälen verdrängt wird (Priorität), Streams für Musik und Sprache, der für Videos reservierte Kanal (`getHandleForBink`), die Lautstärke-Kette und `-mute`, das Abbrechen leiser 3D-Sounds. Welche Dateiformate liefert das Spiel (WAV, MP3, ADPCM …)?
   - **Video:** Was braucht der FFmpeg-Spieler (`VideoDevice/FFmpeg`) vom fehlenden `OpenALAudioDevice`? Welche Videos spielt das Spiel wo (Intro, Menü, Kampagne, Radar)?
   - **64-Bit-Hindernisse** mit Anzahl und Fundstellen: Zeiger in `int`/`long`/`DWORD`/`UnsignedInt`, `__asm`, x87 und FPU-Steuerwort (`_controlfp` …), `GetWindowLong`/`SetWindowLong`, Strukturen mit Zeigern in Dateiformaten (Spielstände, Replays, Karten, `.w3d`), Bibliotheken nur in 32 Bit (Miles, Bink, d3d8, d3dx8 und alle weiteren DLLs und `.lib`), was CMake für x64 fehlt (es gibt nur `win32`-Presets, `cmake/mingw.cmake` bricht bei 64 Bit ab). Fundstellen in Grafik-Dateien nur auflisten.
2. ✅ **Vorschlag Tonbibliothek** (2026-12-08 spät in [[Plan/64-Bit]]: Empfehlung OpenAL Soft mit `dr_wav`/`dr_mp3`; **entschieden vom Nutzer 2026-12-08 spät: OpenAL Soft**): OpenAL Soft gegen miniaudio (oder eine dritte, wenn besser): 32 und 64 Bit, Lizenz, DLL nötig oder nicht, 3D-Ton, Streams, Lautstärke, die Formate aus Punkt 1, Aufwand. Mit Empfehlung in [[Plan/64-Bit]]. **Die Entscheidung trifft der Nutzer**, erst danach geht es weiter.
3. Danach: ✅ **neues Tongerät** neben `MilesAudioManager` mit Build-Schalter (OpenAL, `kollege/x64` `53743447b5` + `40b6ba8d20`, auf `dx11` `f7ab5c44f`, 2026-12-08 spät, geprüft, siehe [[Plan/64-Bit]]). Es fehlen noch: Probehören durch den Nutzer, FFmpeg-Videos darüber, dann der x64-Build für alles außer der Grafik.

Weg Schritt 5 und alles an DirectX 11 macht der Haupt-PC; die 64-Bit-Vorarbeit (Ton, Videos, Code, x64-Build) macht seit 2026-12-08 der Kollege (Nutzer, [[Entscheidungen]]). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
