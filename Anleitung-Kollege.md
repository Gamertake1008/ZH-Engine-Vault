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

### Neue Aufgaben (2026-12-08 nachts), in dieser Reihenfolge
Es gelten alle Regeln oben (nicht auf `dx11` pushen, Grafik und Logik nur aufschreiben, Test-Patches nur lokal, nur `-mute`, nie `-noaudio`). Jede Engine-Änderung: alle 11 Prüf-Replays ohne Mismatch (`mute-test.ps1`), streng 78/78 (`multi-check.ps1`). Ergebnisse in [[Plan/64-Bit]] (Teil A) bzw. in [[Plan/DirectX11]] unter Werkzeuge/Prüflücken (Teil B), kurz auch in [[Plan/Roadmap]].

**Teil A: 64-Bit-Vorarbeit (Zweig `kollege/x64`)**
1. ✅ (2026-12-09, [[Plan/64-Bit]], FFmpeg-Videos) **FFmpeg-Videos** (vom Nutzer freigegeben): über vcpkg, nur Bink-Decoder, `swscale` und `swresample` bauen, keine Encoder, kein Netzwerk, hinter einem Build-Schalter wie OpenAL; Ton über das OpenAL-Gerät. Alle Videos durchgehen (Intro, Menü, Kampagnen-Videos, Generals-Herausforderung, Radar-Videos): Bild und Ton synchron, Länge gleich wie mit Bink, `-mute` ganz stumm.
2. ✅ (2026-12-09, [[Plan/64-Bit]]; Generals-Herausforderung im Spiel noch ansehen) **Hauptmenü mit FFmpeg wiederholbar:** 10 Starts, das Menü zeichnet jedes Mal gleich (vgl. `e66a8a4bd`, Bink-Kanal bleibt belegt). Vergleich mit der Bink-exe beschreiben.
3. ⚠️ (2026-12-09, [[Plan/64-Bit]]: kein Mismatch, Aufrufe gleich, aber Antworten von `isCurrentlyPlaying` bei OpenAL anders als bei Miles; Ursache und volle-Kanäle-Schlacht offen) **OpenAL mit hörbarem Ton:** alle 11 Prüf-Replays mit Ton an (nicht `-mute`), einmal Miles-exe, einmal OpenAL-exe. Kein Mismatch; mit lokalem Zähl-Patch die Antworten von `isCurrentlyPlaying` je Frame mitschreiben, beide gleich. Dazu eine große 8-Spieler-Schlacht (volle Kanäle, Verdrängung nach Priorität).
4. ⏸ (2026-12-09, [[Plan/64-Bit]]: 13-Minuten-Gefecht mit 8 Spielern klingt wie Miles, Schlacht mit vollen Kanälen ohne Mismatch; offen Alt+Tab, Gerätewechsel, 1 Stunde) **OpenAL im Alltag:** Lautstärkeregler, links/rechts (3D-Position), Musikwechsel, Sprache, Alt+Tab, Audiogerät wechseln (Kopfhörer ab/an), langes Spiel (1 Stunde). Liste, was anders klingt als mit Miles.
5. ✅ (2026-12-09, [[Plan/64-Bit]]: Abweichung allein durch `Inv_Sqrt_Legacy`, bitgleicher Nachbau gibt 11 Replays ohne Mismatch; offen nur die x64-C-Laufzeit) **FPU-Studie (wichtigste Messung für 64 Bit, nur messen):** Unter x64 rechnet der Compiler mit SSE2, `_MCW_PC` wirkt dort nicht ([[Plan/64-Bit]]). Lokal eine 32-Bit-exe mit SSE2-Gleitkomma (`/arch:SSE2`) bauen und alle 11 Prüf-Replays laufen lassen: Mismatch ja/nein, ab welchem Frame. Bei Mismatch mit einem lokalen Patch (Logik-Prüfsumme je Frame) die erste abweichende Rechnung eingrenzen. Das Ergebnis entscheidet, ob die Logik für x64 eigene Mathe braucht.
6. ✅ (2026-12-09, [[Plan/64-Bit]]) **x64-Preset:** `win64`-Presets neben `win32` anlegen (an `win32` nichts ändern). Alles außer der Grafik bauen, Fehlerliste nach Ordnern in [[Plan/64-Bit]].
7. ✅ (2026-12-09, [[Plan/64-Bit]]) **Drittbibliotheken für x64:** jede 32-Bit-Bibliothek aus der Bestandsaufnahme: x64-Quelle (vcpkg oder selbst gebaut), Lizenz, DLL nötig oder nicht. Miles, Bink und d3d8 entfallen (OpenAL, FFmpeg, DX11).
8. ✅ (2026-12-09, [[Plan/64-Bit]], `kollege/x64` `ab4fe73a9b`…`a2949f59ea`) **Zeiger in `int`/`long`/`DWORD`** außerhalb von Grafik und Logik auf `intptr_t`/`uintptr_t` umstellen, je Ordner ein Commit; Fundstellen in Grafik und Logik nur aufschreiben.
9. ✅ (2026-12-09, [[Plan/64-Bit]]) **`GetWindowLong`/`SetWindowLong`** auf die `…Ptr`-Fassungen umstellen, Rückruf-Typen (`WNDPROC`, `DLGPROC`, `LRESULT`, `LPARAM`) prüfen; Grafik-Stellen nur aufschreiben.
10. ✅ (2026-12-09, [[Plan/64-Bit]]) **`__asm` außerhalb von Grafik und Logik** durch C++ oder Intrinsics ersetzen. Jede Stelle mit einem Testprogramm prüfen: 10 Millionen Zufallswerte, alt gegen neu bitgleich. Logik-Stellen (z. B. `fast_float_floor`) nur aufschreiben.
11. ✅ (2026-12-09, [[Plan/64-Bit]]; Laden aus Replay-Spielständen geht nicht, Rundweg braucht einen echten Spielstand) **Dateiformate:** alle Strukturen, die roh in Spielstände, Replays, Karten, `.w3d`, `.big` geschrieben oder daraus gelesen werden und Zeiger, `long` oder `size_t` enthalten: Tabelle „Größe unter 32 / 64 Bit“ mit Vorschlag für `static_assert`. Dazu ein Spielstand-Test: speichern und laden vor und nach jeder Änderung.

**Teil B: Messen für DirectX 11 (Zweig `dx11` nur lesen, kein Engine-Code)**
12. ✅ (2026-12-09, [[Plan/DirectX11]] Prüflücken) **D3D8-Antworten auf NVIDIA** messen, wie der Haupt-PC in Weg Schritt 6d auf AMD ([[Plan/DirectX11]], 6d): Texturformate (`CheckDeviceFormat`), Render-Target- und Tiefenformate, MSAA 2/4/8, größte Textur, Volumen, Seitenverhältnis, Pixel-Shader-Version, Texturen je Durchgang, Geräteliste und Bildschirmgrößen. Kleines eigenes Messprogramm (nicht im Spiel, nicht in AppData bauen). Tabelle AMD gegen NVIDIA: Das DX11-Backend antwortet mit den AMD-Werten, wir müssen wissen, ob das Spiel auf NVIDIA mit D3D8 anders entschieden hätte.
13. ✅ (2026-12-09, [[Plan/DirectX11]] Prüflücken: kein Absturz, nur 6g-`missing:`, Menü ohne Kulisse gleich DX8; mit Kulisse fehlt in DX11 das Menü) **Erster Start der DX11-exe auf NVIDIA**, sobald Weg Schritt 6e auf `dx11` ist (bis dahin stürzt sie absichtlich ab): `generalszh-dx11.exe -win -xres 1280 -yres 720 -mute` mit `ZH_D3D11_LOG=<Datei>`. Protokoll und alle `missing:`-Zeilen melden; bei Absturz den Aufrufstapel.
14. ✅ (2026-12-09, [[Plan/DirectX11]] Werkzeuge, `kollege/werkzeuge` `e08f887833`) **Vergleichs-Werkzeug DX8 gegen DX11** (Zweig `kollege/werkzeuge`): ein Skript, das beide exe mit demselben Replay an denselben Frames aufnimmt und streng vergleicht, mit Tabelle (Replay, Frame, Pixel anders). Wird ab Weg Schritt 6f gebraucht.
15. ✅ (2026-12-09, [[Plan/DirectX11]] Prüflücken; BumpEnv offen) **Test-Patches für Prüflücken** (nur in den Vault `Werkzeuge/`): Abziehbilder erzwingen; die seltenen Texture-Mapper (Rotate, Sine, Step, ZigZag, Random, Screen, BumpEnv) an einem Modell erzwingen. Mit der DX8-exe zeigen, dass die Wirkung im Bild ist (Pixel anders als ohne Patch, zwei Läufe gleich).
16. ✅ (2026-12-09, [[Plan/DirectX11]] Prüflücken) **Kampagnen-Ausreißer** (Lauf a, Karten mit Objekt-Schleife über 500 ms, [[Plan/DirectX11]] Kampagnenkarten): im Code suchen, was beim Laden echte Zeit benutzt (`timeGetTime`, `GetTickCount`, `QueryPerformanceCounter` …), mit lokalem Test-Patch belegen. Die Korrektur nur beschreiben (Logik macht der Haupt-PC). Das ist eine Determinismus-Frage.
17. ✅ (2026-12-09, [[Plan/DirectX11]] Werkzeuge) **Zeit-Messung für später (Etappe 5):** die größten 8-Spieler-Replays mit einem Profiler: Zeit je Logik-Tick und Anteile (Wegfindung, KI, Partikel, Ton). Nur Zahlen als Ausgangswert („erst messen, dann optimieren“).

### Neue Aufgaben (2026-12-09 abends), in dieser Reihenfolge
Es gelten alle Regeln oben (nicht auf `dx11` pushen, Grafik und Logik nur aufschreiben, Test-Patches nur lokal, nur `-mute`, nie `-noaudio`, streng vergleichen). **Stand Haupt-PC:** Weg Schritt 6g läuft, 9 Teilschritte ([[Plan/Roadmap]]): 6g1 Gelände und 6g2 Straßen/Brandflecken sind fertig, aber noch nicht auf `origin/dx11` (der Nutzer gibt den Push frei). 6g3 Nebel-Durchgang und Schichten läuft. Danach 6g4 Bäume, 6g5 Wasser, 6g6 Stencil und Schatten, 6g7 Schnee/Smudges/Graustufen/Blenden/Partikel, 6g8 Bildschirmfilter/Szenen-Durchgänge/Drahtgitter, 6g9 flaches Gelände.

**Teil B: Prüfstellen für die Effekte von 6g (Zweig `dx11` nur lesen)**
18. **Welche Effekte zeigen die Prüf-Replays wirklich?** Lokaler Zähl-Einbau in der DX8-exe (wie bei den Shader-Kombinationen): jede Effekt-Funktion des DX8-Backends aus der Liste in [[Werkzeuge/effekte_aus.py]] (`Draw_Water`, `Begin_Shroud_Pass`, `Set_Shroud_Layer`, `Set_Cloud_Layer`, `Begin_Mask_Pass`, `Begin_Trees`, `Begin_Shadow_Volumes`, `Begin_Projected_Shadow`, `Begin_Point_Sprites`, `Begin_Smudges`, `Draw_Grayscale_2D`, `Draw_Screen_Fade`, `Begin_Scene_Pass`, `Draw_Monochrome` …) zählt ihre Aufrufe, und die Zahl der Zeichnungen bis zu ihrem Ende. Bei `-captureFrames` je aufgenommenem Bild eine Zeile ins Protokoll. Für alle 11 Prüf-Replays an ihren Prüf-Frames.
   - Ergebnis: Tabelle Effekt × Replay × Frames (mit Zahl der Zeichnungen) in [[Replays/Liste]], neuer Abschnitt „Effekte je Prüf-Replay (6g)“. Darunter die Liste der Effekte, die in **keinem** Prüf-Frame vorkommen.
   - Bei Wasser getrennt zählen: Fluss, Fläche, Gitter; mit und ohne Nebel des Krieges (Stufe 3). Beim Nebel-Durchgang getrennt: auf Gelände, auf Objekten (`W3DShroudMaterialPassClass`), auf Brücken.
   - Zwei Läufe je Replay: Die Zählungen müssen gleich sein.
19. **Fehlende Prüfstellen aufnehmen.** Für jeden Effekt, der nach 18 in keinem Prüf-Frame vorkommt und im echten Spiel erreichbar ist (Mehrspieler oder Gefecht, Kampagne zeichnet keine Replays auf): ein kurzes Replay gegen KI aufnehmen, in dem er gut sichtbar ist, mit Frames. Besonders: Brücke mit Wolkenschatten (Wolken an in den Optionen), Uferwellen mit Nebel des Krieges, Bäume am Rand des Nebels, Wasser-Gitter, Volumen-Schatten bei Tag. Jedes Replay zweimal aufnehmen, streng gleich, in `Replays/` und [[Replays/Liste]] wie die anderen. Nicht erreichbare Effekte (nur Debug-Taste, nur Kampagne) nur auflisten, mit Begründung.
20. **Trilinear auf NVIDIA** (sobald 6g1 auf `origin/dx11` ist, der Haupt-PC sagt Bescheid): `materialtest --scene mipfilter` mit `--api d3d8` und `--api w3d` auf der RTX 3060. Fragen: Mischt D3D8 dort auch linear (Mess-Kacheln wie in [[Wissen/D3D8-Verhalten]], Abschnitt Texturfilter)? Bleibt auch dort ein Rest bei 16-Bit-Formaten (R5G6B5, A1R5G5B5), wie groß, heller oder dunkler? Zum Vergleich einmal ohne den Shader-Ausgleich mit der Hardware (`--api d3d11`). Ergebnis in [[Plan/DirectX11]], Prüflücken.
21. **Menü mit Kulisse** (nach B13): sobald die DX11-exe auf `origin/dx11` Gelände, Straßen und Wasser zeichnet (nach 6g5), noch einmal ohne `-noShellMap` starten: Erscheinen Rahmen und Knöpfe? Wenn nicht, im Protokoll und im Code (`ShellMap`, Skripte der Kulisse) nachsehen, worauf das Menü wartet, nur aufschreiben.

**Teil A: 64-Bit (Zweig `kollege/x64`), weiter wo offen**
22. **A3 weiter:** Warum antwortet `isCurrentlyPlaying` bei OpenAL anders als bei Miles? Ursache finden und beschreiben (welche Klänge, wann, Zeitpunkt des Endes eines Klangs). Nur beschreiben, ob und wie man es angleicht; der Logik-nahe Teil (`GameAudio.cpp`, `AudioEventRTS.cpp`) bleibt beim Haupt-PC.
23. **A4 Rest:** Alt+Tab während Ton läuft, Wechsel des Ausgabegeräts (Kopfhörer an/ab) während des Spiels, ein Gefecht von einer Stunde: hörbar, kein Absturz, kein Mismatch.

Weg Schritt 5 und alles an DirectX 11 macht der Haupt-PC; die 64-Bit-Vorarbeit (Ton, Videos, Code, x64-Build) macht seit 2026-12-08 der Kollege (Nutzer, [[Entscheidungen]]). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
