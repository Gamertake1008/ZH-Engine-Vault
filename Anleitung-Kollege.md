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
> **Seit 2026-12-09 spät teilweise aufgehoben: Übergabe gilt jetzt** (Nutzungslimit aufgebraucht, siehe „Stand beim Übergeben“). Früher hieß es: wird aufgehoben, sobald das Nutzungslimit des Nutzers aufgebraucht ist (der Haupt-PC trägt das unten unter „Stand beim Übergeben“ ein, der Nutzer sagt Bescheid). Dann macht der Kollege DirectX 11 weiter, siehe „Übergabe DirectX 11 an den Kollegen“ weiter unten. **Bis dahin arbeitet der Haupt-PC an DirectX 11**, und dieser Abschnitt gilt unverändert.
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
11. ✅ (2026-12-09, [[Plan/64-Bit]]; Laden aus Replay-Spielständen geht seit `bdae26a83`; Rundweg mit `Werkzeuge/spielstand/rundweg.ps1`) **Dateiformate:** alle Strukturen, die roh in Spielstände, Replays, Karten, `.w3d`, `.big` geschrieben oder daraus gelesen werden und Zeiger, `long` oder `size_t` enthalten: Tabelle „Größe unter 32 / 64 Bit“ mit Vorschlag für `static_assert`. Dazu ein Spielstand-Test: speichern und laden vor und nach jeder Änderung.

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
18. ✅ (2026-12-09, [[Replays/Liste]], „Effekte je Prüf-Replay (6g)“) **Welche Effekte zeigen die Prüf-Replays wirklich?** Lokaler Zähl-Einbau in der DX8-exe (wie bei den Shader-Kombinationen): jede Effekt-Funktion des DX8-Backends aus der Liste in [[Werkzeuge/effekte_aus.py]] (`Draw_Water`, `Begin_Shroud_Pass`, `Set_Shroud_Layer`, `Set_Cloud_Layer`, `Begin_Mask_Pass`, `Begin_Trees`, `Begin_Shadow_Volumes`, `Begin_Projected_Shadow`, `Begin_Point_Sprites`, `Begin_Smudges`, `Draw_Grayscale_2D`, `Draw_Screen_Fade`, `Begin_Scene_Pass`, `Draw_Monochrome` …) zählt ihre Aufrufe, und die Zahl der Zeichnungen bis zu ihrem Ende. Bei `-captureFrames` je aufgenommenem Bild eine Zeile ins Protokoll. Für alle 11 Prüf-Replays an ihren Prüf-Frames.
   - Ergebnis: Tabelle Effekt × Replay × Frames (mit Zahl der Zeichnungen) in [[Replays/Liste]], neuer Abschnitt „Effekte je Prüf-Replay (6g)“. Darunter die Liste der Effekte, die in **keinem** Prüf-Frame vorkommen.
   - Bei Wasser getrennt zählen: Fluss, Fläche, Gitter; mit und ohne Nebel des Krieges (Stufe 3). Beim Nebel-Durchgang getrennt: auf Gelände, auf Objekten (`W3DShroudMaterialPassClass`), auf Brücken.
   - Zwei Läufe je Replay: Die Zählungen müssen gleich sein.
19. ✅ (2026-12-09, [[Replays/Liste]]: die genannten Fälle sind schon in Prüf-Frames, alle übrigen nur mit Debug, Kampagne oder Mod erreichbar; kein neues Replay) **Fehlende Prüfstellen aufnehmen.** Für jeden Effekt, der nach 18 in keinem Prüf-Frame vorkommt und im echten Spiel erreichbar ist (Mehrspieler oder Gefecht, Kampagne zeichnet keine Replays auf): ein kurzes Replay gegen KI aufnehmen, in dem er gut sichtbar ist, mit Frames. Besonders: Brücke mit Wolkenschatten (Wolken an in den Optionen), Uferwellen mit Nebel des Krieges, Bäume am Rand des Nebels, Wasser-Gitter, Volumen-Schatten bei Tag. Jedes Replay zweimal aufnehmen, streng gleich, in `Replays/` und [[Replays/Liste]] wie die anderen. Nicht erreichbare Effekte (nur Debug-Taste, nur Kampagne) nur auflisten, mit Begründung.
20. ✅ (2026-12-09, [[Plan/DirectX11]], Prüflücken: auf NVIDIA mischt D3D11 wie D3D8, der Shader-Ausgleich weicht um ±1 ab, Entscheidung beim Nutzer) **Trilinear auf NVIDIA** (geht jetzt, 6g1–6g3 sind seit 2026-12-09 abends auf `origin/dx11`): `materialtest --scene mipfilter` mit `--api d3d8` und `--api w3d` auf der RTX 3060. Fragen: Mischt D3D8 dort auch linear (Mess-Kacheln wie in [[Wissen/D3D8-Verhalten]], Abschnitt Texturfilter)? Bleibt auch dort ein Rest bei 16-Bit-Formaten (R5G6B5, A1R5G5B5), wie groß, heller oder dunkler? Zum Vergleich einmal ohne den Shader-Ausgleich mit der Hardware (`--api d3d11`). Ergebnis in [[Plan/DirectX11]], Prüflücken.
21. **Menü mit Kulisse** (nach B13): sobald die DX11-exe auf `origin/dx11` Gelände, Straßen und Wasser zeichnet (nach 6g5), noch einmal ohne `-noShellMap` starten: Erscheinen Rahmen und Knöpfe? Wenn nicht, im Protokoll und im Code (`ShellMap`, Skripte der Kulisse) nachsehen, worauf das Menü wartet, nur aufschreiben.

**Teil A: 64-Bit (Zweig `kollege/x64`), weiter wo offen**
22. ✅ (2026-12-09, [[Plan/64-Bit]], A3 „Ursache“: nicht OpenAL, sondern 11 gleichzeitige Spiele; einzeln Miles = OpenAL bis aufs Echtzeit-Rauschen) **A3 weiter:** Warum antwortet `isCurrentlyPlaying` bei OpenAL anders als bei Miles? Ursache finden und beschreiben (welche Klänge, wann, Zeitpunkt des Endes eines Klangs). Nur beschreiben, ob und wie man es angleicht; der Logik-nahe Teil (`GameAudio.cpp`, `AudioEventRTS.cpp`) bleibt beim Haupt-PC.
23. ✅ (2026-12-09, [[Plan/64-Bit]],  Alt+Tab während Ton läuft, Wechsel des Ausgabegeräts (Kopfhörer an/ab) während des Spiels, ein Gefecht von einer Stunde: hörbar, kein Absturz, kein Mismatch.

## Übergabe DirectX 11 an den Kollegen (Nutzer, 2026-12-09 abends)
**Übergabe gilt jetzt** (2026-12-09 spät, Nutzungslimit des Nutzers aufgebraucht; der Haupt-PC pausiert, bis er sich zurückmeldet). Bis dahin arbeitet der Haupt-PC an DirectX 11 und schreibt vor dem Aufhören hier unter „Stand beim Übergeben“ den letzten Stand (Engine-Hash, was fertig ist, was halb) und „Übergabe gilt jetzt“. Vorher bitte nichts an der Grafik anfangen; bis dahin die Aufgaben 18–23. **Erst danach, bis der Haupt-PC sich zurückmeldet, macht der Kollege DirectX 11 weiter: Weg Schritt 6g4–6g9 und Schritt 7** ([[Plan/DirectX11]], [[Plan/Roadmap]]). Dafür gilt ab jetzt anders als oben im Abschnitt „Was der Kollege NICHT machen soll“:
- Der Kollege **darf Grafik-Code ändern** (`WW3D2/Backend/D3D11Backend.cpp`, `Core/Libraries/Source/Render/` mit `Shaders/`, `W3DEffects`, CMake) **und auf `dx11` pushen**. Nur er, solange der Haupt-PC pausiert. Kommt der Haupt-PC zurück, liest er zuerst diesen Abschnitt und die Einträge in [[Plan/DirectX11]], dann wird abgesprochen, wer weitermacht.
- Weiter **nicht** anfassen: das DX8-Backend (`Backend/DX8*.cpp`, außer lokalen Test-Patches), den Spielcode außerhalb des Renderers, die Logik. Braucht ein Effekt dort eine Änderung: aufschreiben, nicht machen. Ausnahme: toter Code, auf den die Regel unten zeigt.
- Die 64-Bit-Arbeit bleibt auf `kollege/x64`, nicht mit `dx11` vermischen.
- Nicht ohne den Nutzer: Weg Schritt 8 (WorldBuilder), 9 (Retail-Schalter), 10 (D3D8 löschen), Etappe 3b.
- Kein Übersetzer, nirgends: Jeder Effekt bekommt eigene HLSL-Shader, kein Nachbau von D3D8-Aufrufen ([[Entscheidungen]]). Keine Abkürzungen, Determinismus ist heilig, nie `-noaudio`.

### Stand beim Übergeben
**Übergabe gilt jetzt.** Stand 2026-12-09 spät:
- `dx11` = Engine `4513dc8ac` (2026-12-10 spät, Weg Schritt 7: NaN-Texturkoordinaten wie D3D8), davor `3d491661e` (Hochlade-Speicher begrenzt, Absturz tournament-city), davor `1301af770` (2026-12-10 abends; darauf Lade-Reparaturen in Logik und Darstellung, keine Datei in `WW3D2/`, `Render/` oder `D3D11Backend`; siehe [[Plan/64-Bit]]), davor `8f502e53b` (`xferUser` mit Typprüfung), davor `5237ce110`: 6g5 Wasser vom Kollegen, darauf vom Haupt-PC die 64-Bit-Vorbereitung in Logik und Mathe ([[Plan/64-Bit]], „Umgesetzt vom Haupt-PC“; keine Grafik-Datei geändert). **Vor dem nächsten Push auf `dx11` erst `git pull`.** Bitte `acht-farben-2` mit `sync-pruef.ps1` gegenprüfen (die anderen 10 Replays: 0 Mismatch). Fertig: 6a–6f, 6g1–6g7 und der Alpha-Test je Grafikkarte (`d7fb67962`).
- ✅ **Nachtrag Kollege 2026-12-10: 6g8 fertig und auf `dx11` (`f103398c0`)**, Ergebnisse in [[Plan/DirectX11]] beim 6g8-Eintrag. Der Rest dieses Punkts ist damit erledigt.
- **6g8 halb fertig auf dem Zweig `haupt/6g8`** (Engine `cd6b3a3f0`, gepusht). Basis ist `d7fb67962`, also **vor** 6g5: zuerst auf `dx11` rebasen. Konflikte sind in `D3D11Backend.cpp`, `W3DEffects.h/.cpp` und `Render/CMakeLists.txt` zu erwarten; jeweils die Vereinigung beider Seiten nehmen. Gebaut:
  - **Bildschirmfilter:**
    - `Draw_Monochrome` mit eigenem `Shaders/Monochrome.hlsl` (monochrome.nvp Zeile für Zeile).
    - `Draw_Cross_Fade`: Maske auf Stufe 1, Detail SCALE.
    - `Draw_Motion_Blur`: Stufe 0 nimmt das Alpha aus der Vertexfarbe (`Smudge.hlsl` mit `SCREEN`).
    - `Fill_Screen_Alpha` über den gemeinsamen Bildschirm-Quad.
    - `Draw_From_Memory` wählt den Pixel-Shader nach `ActiveEffect`: `Material` 0x800, `VertexAlpha` 0x900, `Monochrome` 0xA00. `DrawEffect::Smudges` heißt jetzt `VertexAlpha`.
  - **Profiler-Bilder:** `Copy_Back_Buffer_Scaled` über das neue `Render/ScaledCopy` (+ `Shaders/ScaledCopy.hlsl`). Es zeichnet bilinear in ein R8G8B8A8-Ziel. Dadurch liegen die Bytes als R,G,B,A im Speicher, wie es in DX8 der Rot-Blau-Tausch-Shader erreicht hat.
  - **Szenen-Durchgänge und Drahtgitter:**
    - `Begin/End_Scene_Pass`: nur Alpha + Z-Bias 0, Drahtgitter-Füllung.
    - `Begin/End_Wireframe_Terrain`: Texturfaktor 0xff808080, danach 0xff008000.
    - **Einfärben** (`WW3D::Enable_Coloring`), neu im Material-Shader: `DrawDevice.coloring` wird wie in `DX8Wrapper::Apply_Shader` nur übernommen, wenn die Stufe 0 gesetzt wird. Dann ist Stufe 0 = Texturfaktor für Farbe und Alpha.
    - `DrawDevice.textureFactor` ist Gerätezustand: 0 bei neuem Gerät, die Graustufen setzen 0x80A5CA8E. `W3DPixelConstants` hat dafür `coloring` und `textureFactor` am Ende.
- **Geprüft.** Aufbau:
  - AntiAliasing 0.
  - DX8 mit `effekte_aus.py --keep`: die 6g7-Liste plus `Draw_Monochrome,Draw_Cross_Fade,Draw_Motion_Blur,Fill_Screen_Alpha,Begin_Scene_Pass,End_Scene_Pass,Begin_Wireframe_Terrain,End_Wireframe_Terrain`.
  - Filter per `filter-test.patch`.
  - Replays: messung1 900/3600 + messung-wasser 3000.

  Ergebnisse:
  - Material-Test 6/6.
  - Überblenden 3/4 und 3/5: **pixelgleich**.
  - Schwarz-Weiß 1/1 und 1/2: In 0,08 % der Pixel ist der Grauwert genau **+1** (DX11 heller). Ursache offen.
  - Bewegungsunschärfe 2/6: 65 % der Pixel ±1–2, Ausreißer bis 37 Stufen, zur Bildmitte hin stärker (aufsummiert über bis zu 30 Schichten).
  - Bewegungsunschärfe 2/7: messung1 gleich; im Wasser-Replay 78 Pixel über 8 Stufen.
  - Bewegungsunschärfe 2/12: höchstens 1 Stufe (0,2 % der Pixel). 2/14: messung1 höchstens 1 Stufe; im Wasser-Replay 69 Pixel über 8 Stufen (max 11). Die Ausreißer im Wasser-Replay bei 2/7 und 2/14 liegen vermutlich an den weichen Wasserrändern (Wasser kam erst mit 6g5): nach dem Rebase erneut prüfen.
- **Offen in 6g8, in dieser Reihenfolge** (Skripte und exe in `C:\Users\tanki\ZH-Engine-Test`, auf dem Haupt-PC):
  1. **Bewegungsunschärfe:** den Filterzustand der Stufe 0 beim Zeichnen der Schichten in beiden Backends vergleichen. Vorbereitet sind:
     - das Lauf-Skript `run-6g8-diag.ps1` (Filter 2/6, messung1 900; erwartet die exe `generalszh-d-dx8.exe`/`-d-dx11.exe`, neu zu bauen: Test-exe werden nach Gebrauch gelöscht);
     - die Diagnose-Ausgabe selbst (Skript `mbdiag.py`, im Scratchpad des Haupt-PCs, leicht nachzubauen). Sie schreibt einmal Min/Mag/Mip-Filter, Adressen, Stufen-Operationen und die Schicht-UVs nach `mbstate-dx8.txt` / `mbstate-dx11.txt`.

     Liegen die Filter gleich, liegt es an der bilinearen Abtastung der Treiber. Dann wie bei Trilinear vorgehen: messen, nicht raten.
  2. **Schwarz-Weiß +1:** ein Quellbild ohne Filter aufnehmen (`run-6g8-rest.ps1` macht das als `mc-nofilter`). Dann offline gegen mögliche Rechenwege prüfen: Gewichte, `lrp` als `t0 + c2·(r1−t0)`, Rundung.
  3. **`run-6g8-rest.ps1` laufen lassen:** Drahtgitter (`wireframe-test.patch`; im Vault erneuert, die alte Fassung passte nicht mehr) über alle 9 Prüf-Replays, dazu die normale 9-Replay-Prüfung (der Material-Shader hat sich geändert!). Die exe dafür (`-t-`, `-w-`, `-n-`) sind gelöscht und nach dem Rebase auf 6g5 neu zu bauen (Muster wie bisher: Patch anwenden, DX11 bauen, `effekte_aus.py --keep`, DX8 bauen, zurücksetzen).
  4. **Profiler-Bilder:** Profil-Build (`win32-profile`, neu konfigurieren), DX8 gegen DX11 mit `profimg-test.patch`.
  5. **Abschluss:** `haupt/6g8` nach `dx11`, Eintrag 6g8 in [[Plan/DirectX11]], Roadmap abhaken. Danach 6g9 (flaches Gelände, Aufgabe 34) und Schritt 7.
- Was sonst noch fehlt, meldet die DX11-exe im Protokoll (`ZH_D3D11_LOG=<Datei>`) als `missing: …`.

### Zusammenfassung für den, der weitermacht (Kollege, 2026-12-10)
**Stand:** `dx11` = Engine `ccb733dfe`. Darin sind 6a–6f und 6g1–6g9 fertig und geprüft, **Schritt 6 ist damit fertig**. (Nachtrag 2026-12-10: 6g9 flaches Gelände mit eigenem `FlatTerrain.hlsl`, Shader-Kennung 0xC00, geprüft über den Test-Patch [[Werkzeuge/flat-test.py]]; Einzelheiten in [[Plan/DirectX11]] beim 6g9-Eintrag.) Der Zweig `kollege/6g8` ist ganz in `dx11` aufgegangen; `haupt/6g8` wird nicht mehr gebraucht.

**Seit der Übergabe erledigt** (Einzelheiten in [[Plan/DirectX11]]):
- **6g8** (Eintrag 6g8): Bewegungsunschärfe und Schwarz-Weiß hatten eine gemeinsame Ursache. Nach der Bildschirmkopie fehlte der Zustand der Stufe 0 (Clamp, linear, ohne Mip). Profiler-Bilder: drei Fehler behoben, jetzt byte-gleich, wo die Eingänge gleich sind. Drahtgitter: 51 von 62 Bildern gleich, im Rest Linienpixel um eins verschoben (Prüflücke). **Shader-Kennungen:** 0x900 Wasser, 0xA00 `VertexAlpha`, 0xB00 `Monochrome`, 0xC00 flaches Gelände (6g9).
- **Aufgabe 32** (Prüflücke „6g4 Bäume nicht immer wiederholbar“): Nur DX11 wackelt, die Eingaben je Bild sind gleich, die Ursache ist offen. `-MaxParallel 12` bleibt.
- **`acht-farben-2`:** 0 Mismatch bis Frame 14023 (DX8 und DX11).

**Als Nächstes, in dieser Reihenfolge:**
1. ✅ **6g9 flaches Gelände** (Aufgabe 34, erledigt, `ccb733dfe`). Der Rest dieses Punkts gilt nicht mehr. Kommt in keinem Prüf-Replay vor. Zuerst ein Test-Patch, der `Begin_Flat_Terrain` erzwingt, und mit der DX8-exe zeigen, dass es im Bild ist. Dann eigener HLSL-Shader und Prüfung wie 6g4. Das Muster ist [[Werkzeuge/baue-test-paar.sh]] (DX8-Keep-Liste um die Flat-Terrain-Funktionen erweitern), dann `6g-pruef.ps1` und [[Werkzeuge/lauf-gleich.py]] gegen den Lauf davor. **Der Pipeline-Schlüssel ist voll**: neuen Zustand nur aufschreiben, nicht selbst erweitern.
2. ✅ **Aufgabe 33** (erledigt 2026-12-10: C-Laufzeit `kollege/x64` `827ae72d3`, in `dx11` übernommen als `ddf189767`, bis auf `atan2` bitgleich; `atan2` entschieden: jetzt so lassen, später GameMath für alles, GameMath vorab geprüft; Werkzeug auf `dx11` `3776434f1`, siehe [[Plan/64-Bit]] „x64-C-Laufzeit“ und [[Plan/DirectX11]]): Rest von 28 (x64-C-Laufzeit: `powf`-Ausreißer ansehen, die `(float)f(double)`-Wege) und von 29 (`dx8-dx11-compare.ps1` von `kollege/werkzeuge` erstmals mit der DX11-exe laufen lassen und nach `dx11` bringen). Das ist das Werkzeug für Schritt 7.
3. **Weg Schritt 7:** alle Karten DX8 gegen DX11 auf NVIDIA, weiter als Aufgabe 37 unten. Den Haken setzt erst der Haupt-PC nach dem AMD-Lauf.
4. ✅ **Aufgabe 21** (erledigt 2026-12-11: kein `missing:`, Menü erscheint mit Kulisse in DX8 und DX11 erst nach Mausbewegung, Knöpfe gleich; [[Plan/DirectX11]] Prüflücken): Menü mit Kulisse (DX11 ohne `-noShellMap`); im Protokoll darf kein `missing:` mehr stehen.

**Nur auf AMD möglich (Haupt-PC):** Schritt 7 auf AMD; das Wackeln der Bäume auf AMD nachmessen; die Profiler-Bilder auf AMD (dort ist ungeklärt, ob das neue DX8-Ziel auch den Speicher des vorigen bekommt).

**Fallen:**
- `baue-test-paar.sh` setzt den Arbeitsbaum am Ende zurück: vorher committen.
- Test-Patches nie einchecken.
- Vor jedem Push auf `dx11` erst `git pull`; neue Arbeit auf `bdae26a83` kam diesmal vom Nutzer dazu.
- Bilder mit dem Hinweis „Port nicht wiederholbar“ und höchstens 10 Pixeln Unterschied sind das bekannte Wackeln, kein Fehler des Teilschritts.
- **Nicht ohne den Nutzer:** Weg Schritt 8, 9, 10 und Etappe 3b.

### Neue Aufgaben (Haupt-PC, 2026-12-11), in dieser Reihenfolge
Stand: `dx11` = Engine `6137b73c0`, seit Aufgabe 40 `39e6b5bc4`. Neu darin: **ZBIAS wie D3D8 gemessen** (Steigungsanteil 0,25 + ZBIAS/8 statt 0,15 × ZBIAS, [[Wissen/D3D8-Verhalten]]), neue `materialtest`-Szene `zbias`. Neue Werkzeuge im Vault: [[Werkzeuge/s7-stabil.py]] (fester Unterschied oder Zeitrauschen: braucht zwei Läufe je exe, ein Pixel zählt nur, wenn er in allen vier Paarungen über 8 liegt), [[Werkzeuge/s7-kanten.py]] (sind die festen Pixel Kantenpixel?), [[Werkzeuge/nomip-test.py]] (Test-Patch: `ZH_TEST_NOMIP=1` schaltet die Mip-Stufen in beiden Backends ab). Ergebnisse vom AMD-Lauf in [[Plan/DirectX11]], Weg Schritt 7, „Stand“.
35. ✅ (Kollege 2026-12-11, Ergebnis in [[Plan/DirectX11]]) **ZBIAS auf NVIDIA nachmessen** (zuerst, ist schnell): `materialtest --api d3d8 --scene zbias` und `--api d3d11 --scene zbias` (dazu `drawstates`), Bilder streng vergleichen. Auf AMD beide 0 Pixel. Die Kacheln sind so gebaut, dass die Schnittkante bei richtiger Formel in der Mitte liegt; jede Pixelzeile liegt 1/Höhe Spalte weiter hinten, die mittlere sichtbare Breite je Kachel gibt die Verschiebung also in Bruchteilen einer Spalte. Weicht NVIDIA ab: Formel für NVIDIA messen (Faktoren abtasten wie in [[Wissen/D3D8-Verhalten]] beschrieben), aufschreiben, **nicht** umbauen (dann hätten wir zwei Regeln; Entscheidung mit dem Nutzer, wie beim Alpha-Test).
36. ✅ (Kollege 2026-12-11, Ergebnis in [[Plan/DirectX11]]) **Drahtgitter neu prüfen** (`wireframe-test.patch`, alle Prüf-Replays, Bau wie bisher): Das Drahtgitter zeichnet mit ZBIAS 7. Die Prüflücke „Linienpixel um eins verschoben“ (11 von 62 Bildern) war vermutlich die falsche ZBIAS-Steigung und nicht die Linien-Rasterung. Sind die Paare weg: Prüflücke in [[Plan/DirectX11]] schließen. Sonst Pixel-Verlauf an einem der Paare (`pixel-verlauf-test.py`, `pixel-verlauf-dx8-test.py`).
37. ✅ (Kollege 2026-12-11, Ergebnis in [[Plan/DirectX11]]) **Weg Schritt 7 auf NVIDIA fertig machen** mit `6137b73c0` (DX8-exe mit DXT1-Test-Patch, **nur mit `ZH_TEST_NO_NV_DXT1=1`**):
   - 62 Mehrspielerkarten und 85 Kampagnenkarten (`s7-parallel.py`, `--campaign`), **je exe zwei Läufe** (`dx8`, `dx8-2`, `dx11`, `dx11-2`).
   - Auswerten mit `s7-stabil.py <ordner> dx8 dx8-2 dx11 dx11-2 8 --ohne <Schneekarten>` und danach `s7-kanten.py`. Schneefall/Regen (`SnowEnabled = yes`): Mehrspieler bitter-winter, eastern-everglades, floodedplains, lights-out, rocky-rampage, winding-river; Kampagne gc_chinaboss, gc_lasergeneral, md_chi05, md_usa03, md_usa03_end, md_usa03_end1.
   - Deine offenen Ausreißer (tournament-lake 140, dark-mountain 160, lights-out 180, seaside-mutiny 110) damit einordnen: Rauschen, Kante, Schnee, Glitzer auf Wasser (Gegenprobe mit `nomip-test.py`) oder echt. Was echt bleibt: Pixel-Verlauf beider exe. Zahlen und Einordnung in [[Plan/DirectX11]], Weg Schritt 7, Abschnitt NVIDIA.
38. ✅ (Kollege 2026-12-11, Ergebnis in [[Plan/DirectX11]]) **Woher kommt das Zeitrauschen in gla08 Bild 60?** (nur messen, keine Änderung): Auf AMD zeichnen DX8 **und** DX11 bei vielen Spielen gleichzeitig zwei Bäume manchmal anders (bis 96 Stufen; DX8 1 von 12 Läufen, DX11 4 von 12; allein nie). Logik-Protokoll und Client-Zufall (`ladezeit-zufall-test.patch`) sind dabei Zeile für Zeile gleich, und mit Zurücklesen nach jeder Zeichnung (Pixel-Verlauf) tritt es nicht auf. Also eine Wanduhr- oder Ablaufabhängigkeit, die weder Logik noch Zufall ist. Vorgehen: `gla08` mit 12 gleichzeitigen Läufen wiederholen ([[Werkzeuge/s7-mehrfach.sh]], Pfade anpassen), dann eingrenzen (Baum-Wiegen `W3DTreeBuffer` `m_curSwayOffset`, Umfallen/Wegdrücken, `TheFramePacer` vor dem ersten `update`, Zeichnungen vor Frame 0). Das betrifft jeden Bildvergleich unter Last, auch die Basis.
40. **Gegenprobe der Regeln je Grafikkarte** (zuerst, vor 37; Engine `39e6b5bc4`, ohne Test-Patch): ZBIAS und das Alpha einer fehlenden Textur rechnet DX11 jetzt je Karte wie D3D8 (auf NVIDIA genau deine Formel aus 35 und Alpha 1). Im Log der DX11-exe muss `zbias: NVIDIA, missing texture alpha: 1` stehen. `materialtest --scene zbias` und `--scene drawstates` D3D8 gegen D3D11: erwartet `zbias` 0 Pixel, in `drawstates` nur noch Alpha-Test 14/15 (Kacheln 41/42 und 49–57 jetzt gleich). Dann die 10 Prüf-Replays mit der alten DX11-exe (`6137b73c0`) gegen die neue: Wo sie sich unterscheiden, gegen DX8 prüfen, ob die neue näher an DX8 liegt. 37 danach mit `39e6b5bc4`.
39. ✅ (Kollege 2026-12-11, Ergebnis in [[Plan/DirectX11]]) **Glitzerpunkte auf Wasser** (niedrig): Einzelpixel bis ~60 Stufen auf Wasserflächen (`Water_PS_Area`, `twwater01.tga`, Mip-Filter POINT) verschwinden auf AMD mit `nomip-test.py`; es sind Gleichstände bei der Wahl der Mip-Stufe. Die Szenen `mippoint`/`resources` sind gleich, weil sie keine Gleichstände treffen. Eine `materialtest`-Szene bauen, die LOD knapp um x,5 abtastet (wie `mipfilter`, aber POINT), und messen, wie D3D8 und D3D11 runden. Nur messen und aufschreiben.

### Zuerst lesen
1. [[Plan/DirectX11]], Weg Schritt 6: **6f** (Gerätezustand `DrawDevice`), **6g** (Aufbau der Effekte, projizierte Schichten), **6g1–6g3** (Funde).
2. [[Wissen/D3D8-Verhalten]] (Texturfilter, Festfunktion, Shader ps.1.x), [[Plan/Effekte]] (was jeder Effekt in D3D8 tut), [[Plan/Szene-und-Schatten]] (Stencil, Schatten), [[Technik-Fallen]].
3. Im Code: `Backend/DX8Effects.cpp` (die Vorlage, Funktion für Funktion) und `Backend/D3D11Backend.cpp` ab „Terrain (Shaders/Terrain.hlsl)“ und „Layers on W3D materials“ (so sehen fertige Effekte aus).

### So geht ein Teilschritt (so lief 6g1–6g3)
1. **Lesen:** die Funktionen des Teilschritts in `DX8Effects.cpp` ganz, dazu jeden Gerätezustand, den sie setzen (`SetRenderState`, `SetTextureStageState`, Texturen, Shader). Aufschreiben, was danach **stehen bleibt** (D3D8 setzt oft nichts zurück, z. B. die Brandflecken).
2. **Bauen in `D3D11Backend.cpp`:** `DrawDevice` genau dort ändern, wo D3D8 das Gerät ändert (gleiche Reihenfolge, gleiche Bedingungen). Ein Effekt merkt sich in `ActiveEffect`, welche Shader die Zeichnungen nehmen; `Draw_Shaders` wählt sie. Neue Shader nach `Core/Libraries/Source/Render/Shaders/<Effekt>.hlsl`, Varianten (Alpha-Test …) über Defines in `Render/CMakeLists.txt`, Bytecode-Arrays in `Render/Include/Render/W3DEffects.h` / `Render/Source/W3DEffects.cpp`. Eigene Konstanten in b2, Vertex-Teil wenn möglich aus `W3DVertex.hlsli` oder `Layers.hlsli`. Neuer Zustand, der die Pipeline ändert (Stencil …), gehört in den Pipeline-Schlüssel.
   - Oft reicht der Material-Shader (6g3 brauchte keinen neuen Shader): erst prüfen, ob die Kombination schon geht.
   - Rechnet D3D8 etwas auf der CPU (Matrizen), dieselben Schritte in derselben Reihenfolge, damit die Bits gleich sind (`Projected_Layer_Matrix`).
   - Toter Code (nie erreicht) wird nicht nachgebaut und beim Umbau der Datei gelöscht, z. B. `W3DShaderManager::setShroudTex` (keine Aufrufer) in 6g4.
3. **Bauen:** beide Ziele, `z_generals` (DX8) und `z_generals_dx11`, Preset `win32`, Release.
4. **Prüfen:** 
   - Test-DX8-exe: `python Werkzeuge/effekte_aus.py <engine> --keep <alle Effekte, die DX11 schon kann>,<die neuen>`, DX8 bauen, exe als `generalszh-6g-dx8.exe` in den Testordner, dann `git checkout` von `Backend/DX8Effects.cpp` und `Backend/DX8Backend.cpp`. Die `--keep`-Liste von 6g3 steht in [[Plan/DirectX11]], 6g3.
   - DX11-exe als `generalszh-6g-dx11.exe` daneben.
   - `ZH_TEST_NO_EFFECTS=1`, dann `multi-check.ps1 -BaseExe generalszh-6g-dx8.exe -PortExe generalszh-6g-dx11.exe` mit den 9 Prüf-Replays und Frames wie in 6g1 (70 Bilder; dazu die neuen Prüfstellen aus Aufgabe 19).
   - **Erwartet:** gleich bis auf den bekannten Rest der trilinearen Mischung (auf AMD 0,1–0,3 % der Pixel um 1 Stufe, verstreut übers Gelände, messung-wasser 4200 zwei Einzelpixel). Alles andere ist ein Fehler: Unterschied ausschneiden, eingrenzen (Testeinbauten wie [[Werkzeuge/gelaende_teil_test.py]]), Ursache finden. Nicht als „Rundung“ abtun, ohne es gemessen zu haben.
   - Vor dem Urteil im Bild ansehen, ob der Effekt in den Prüf-Frames überhaupt vorkommt (Zählung aus Aufgabe 18).
5. **DX8 unverändert:** DX8-exe sauber neu bauen (ohne Test-Patch), `python scripts/renderer/d3d8-readers.py` OK, `count-d3d-terms.py` Ziel 22, DX8-exe gegen die vorige DX8-exe messung1 gleich.
6. **Festhalten:** Commit je Teilschritt (`[DX11] Step 6gN: …`, Englisch wie die bisherigen), `git pull --rebase`, push auf `dx11`. Im Vault: Abschnitt 6gN in [[Plan/DirectX11]] (was gebaut, Funde, wie geprüft, Ergebnis mit Zahlen), Haken in [[Plan/Roadmap]]. Vault ist CRLF.
7. Test-exe und Bilder danach löschen.

### NVIDIA: drei Dinge, die auf AMD gemessen sind
- **Trilinear (Aufgabe 20 zuerst!):** Die Mischung der Mip-Stufen im Shader (`sampleStage`) ist nach D3D8 auf AMD gebaut. Mischt D3D8 auf NVIDIA anders, weicht dort das ganze Gelände ab, und kein 6g-Vergleich auf NVIDIA ist aussagekräftig. Darum Aufgabe 20 vor 6g4. Weicht NVIDIA ab: aufschreiben, mit Messwerten, **nicht** den Shader auf NVIDIA umbauen (dann hätten wir zwei Regeln); Entscheidung mit dem Nutzer.
- **DXT1 als DXT2 (B12):** Die DX8-exe lädt auf NVIDIA DXT1-Texturen als DXT2, DX11 nicht. Für die Vergleiche die Test-DX8-exe zusätzlich mit dem lokalen Test-Patch `nvhack-test-apply.py` bauen und mit `ZH_TEST_NO_NV_DXT1=1` laufen lassen ([[Plan/DirectX11]], Prüflücken), sonst sind die Unterschiede nicht zu trennen.
- **Kantenglättung:** Die gammakorrekte Auflösung ist der AMD-Treiber unter D3D8. Vergleiche ohne Kantenglättung; mit Kantenglättung nur messen und aufschreiben.

### Zuerst: Aufgabe 24, der 16-Bit-Rest (vor 6g4)
24. ✅ (2026-12-09, NVIDIA vom Kollegen, AMD vom Haupt-PC gemessen: nativ ist auf beiden gleich D3D8, der Nebel-Rest kommt nicht vom Format, [[Plan/DirectX11]] Prüflücken; [[Plan/DirectX11]], Prüflücken: auf NVIDIA kein Rest; `expand` rundet statt Bit-Wiederholung, Test-Patch liegt bereit; AMD-Messung beim Haupt-PC) **Warum weichen 16-Bit-Texturen um 1 Stufe ab?** Fund beim Prüfen von 6g3 ([[Plan/DirectX11]], 6g3, „Neuer Fund“): Seit der Nebel-Durchgang (Textur R5G6B5) gezeichnet wird, haben auch bitter-winter, wellen, lights-out 0,1–0,27 % Pixel um 1. Vermutung: D3D8 macht aus einem 16-Bit-Texel erst 8 Bit je Kanal (`(v<<3)|(v>>2)`, 6 Bit: `(v<<2)|(v>>4)`) und filtert/mischt dann, D3D11 rechnet mit `v/31` genau.
   - **Prüfen mit `materialtest`** (AMD-Ergebnis bisher: Szene `mipfilter` 202 Pixel Rest, nur R5G6B5/A1R5G5B5): eine Szene, die eine 16-Bit-Textur **mit etwas multipliziert** (Vertexfarbe 0,5 oder Mischung mit dem Bild) und bilinear zwischen zwei Texeln liest, alle 32 bzw. 64 Stufen. D3D8 gegen D3D11 nativ und gegen D3D11 mit Textur als B8G8R8A8 (Texel per Bit-Wiederholung umgewandelt).
   - **Wenn die Vermutung stimmt:** In `Render/Source/TextureFormat.cpp` gibt es schon `TextureConversion` (für fehlende Formate wird umgewandelt). R5G6B5, A1R5G5B5, X1R5G5B5 und A4R4G4B4 dann immer als B8G8R8A8 mit Bit-Wiederholung speichern (Sperren/Schreiben der Textur muss weiter im 16-Bit-Format für das Spiel gehen, das macht die Umwandlung schon für den Ersatzfall; nachsehen). Danach `materialtest` alle Szenen, die 9 Prüf-Replays: Erwartet **0 Pixel** bei bitter-winter, wellen, lights-out und deutlich weniger bei den anderen. Messen auf NVIDIA allein reicht nicht für die Entscheidung (DX8 auf NVIDIA kann anders umwandeln): Ergebnis aufschreiben, der Haupt-PC prüft auf AMD nach. Wenn auf beiden gleich: committen.
   - Stimmt die Vermutung nicht: Messwerte aufschreiben, weiter mit 6g4; der Rest bleibt offen.

### Hinweise zu den einzelnen Teilschritten
- **6g4 Bäume:** `Create_Tree_Shader`, `Begin_Trees`/`Draw_Trees`/`End_Trees`, dazu `Set_Shroud_Colour_Layer` (nur im Baum-Weg, `DX8Effects.cpp` bei den Bäumen). Der Baum-Vertex-Shader ist in D3D8 vs.1.1-Bytecode (`treesShader` in `DX8Effects.cpp`): seine Befehle Zeile für Zeile als HLSL nachbauen, Konstanten (ab c4 die Matrix) genau wie `Begin_Trees` sie setzt. `setShroudTex` löschen.
- **6g5 Wasser:** `Draw_Water`, `Draw_Water_Grid`, `Begin/End_Water_Edge_Alpha`. Fluss mit dem alten Pixel-Shader (ps.1.x, Befehle in [[Plan/Effekte]] und [[Wissen/D3D8-Verhalten]]), Fläche, Gitter. ps.1.x rechnet mit eigener Genauigkeit (Sättigung je Befehl): genau nachbauen. Prüfstellen messung-wasser, winding-river, wellen, Gitter aus Aufgabe 19.
- ✅ **6g6 Stencil und Schatten** (erledigt, Haupt-PC): Stencil in den Pipeline-Schlüssel, Referenzwert als Gerätezustand. Umrisse hinter Gebäuden (`Set_Stencil`, `Draw_Occluded_Colour`), Volumen-Schatten (`Begin_Shadow_Volumes` …, `Draw_Shadow_Fill`), Textur-Schatten (`Begin/End_Projected_Shadow`, Render-Ziel aus 6e). Was dazu in [[Plan/Szene-und-Schatten]] steht, gilt.
- **6g7:** Punkt-Sprites (Schnee: DX11 hat keine, also ein Viereck je Punkt im Vertex- oder Geometrie-Teil; Größe genau wie D3D8 `POINTSIZE`/`POINTSCALE`), Smudges (`Begin_Smudges` bekommt die Bildschirmkopie, Alpha nur aus den Vertices), Graustufen, Blenden, Gelände-Partikel.
- **6g8:** Bildschirmfilter (Schwarz-Weiß, Zoom-Unschärfe, Überblenden; nur Zwischensequenzen und Debug, Prüfung über Test-Patches `grayscale-test.patch`, `fade-test.patch`), Szenen-Durchgänge, Drahtgitter (`wireframe-test.patch`), dazu `Copy_Back_Buffer_Scaled` (offen seit 6e).
- **6g9 flaches Gelände** (`Begin_Flat_Terrain`).
- Nach 6g: Menü mit Kulisse (Aufgabe 21), das Protokoll darf kein `missing:` mehr haben (außer Teil-Löschen, kommt nicht vor).

### Weg Schritt 7: DX8 gegen DX11, alle Karten
- Werkzeuge: `scripts/renderer/all-maps.py` (62 Mehrspielerkarten, `--campaign` 85 Kampagnenkarten) und das Vergleichs-Werkzeug aus B14 (`kollege/werkzeuge`), dazu alle Replays aus `Replays/`.
- Auf NVIDIA mit dem DXT1-Test-Patch (oben). Jede Abweichung über dem Trilinear-Rest: Karte, Frame, Ausschnitt, Ursache in [[Plan/DirectX11]], Schritt 7.
- **Fertig erst, wenn** auch auf AMD gelaufen; das macht der Haupt-PC, wenn er zurück ist. Den Haken in der Roadmap setzt erst er.

### Offen vom Haupt-PC (nicht vergessen, nicht nötig für 6g)
- Ursache des 16-Bit-Rests (Aufgabe 24, [[Wissen/D3D8-Verhalten]], Texturfilter).
- `Set_Texture_LOD` ist in den Prüf-Replays immer 0, also ungeprüft.
- Menü mit Kulisse fehlt in DX11 (B13).


### Neue Aufgaben (2026-12-09 spät), in dieser Reihenfolge
Danke für 18–24, besonders 20 und 24. Ergebnis AMD zu 24: Natives 16-Bit ist auch auf AMD gleich D3D8, nur rechnet D3D8 dort genau (`v/31`), auf NVIDIA mit Bit-Wiederholung; jedes D3D11 macht es wie sein D3D8. Der ±1-Rest kommt auch nicht vom Nebel, sondern ist der bekannte AMD-Trilinear-Rest im Gelände ([[Plan/DirectX11]], 6g3, „Fund geklärt“); auf NVIDIA gibt es ihn nach dem Trilinear-Schalter nicht. **Trilinear entschieden (Nutzer, 2026-12-09):** Shader-Mischung nur auf AMD, sonst mischt die Grafikkarte. Baut gerade der Haupt-PC (`render::mixLevelsInShader`).

**Ab jetzt echte Arbeit, nicht nur messen (Nutzer, 2026-12-09):** Du darfst für die Aufgaben unten Engine-Code ändern, auch Grafik, und committen, **aber auf eigenen Zweigen, nicht auf `dx11`**. **6g6 ist fertig** (Haupt-PC, Engine `2fd582680` auf `dx11`): Stencil, Culling und Alpha-Test sind jetzt Gerätezustand in `DrawDevice` (`stencil…`, `cull`, `alphaTest`), Rechtecke über die Ansicht zeichnet `Shaders/Screen.hlsl`. Für 6g4/6g5 deinen Zweig auf `dx11` neu aufsetzen (rebase); Wasser stellt Culling selbst um: dafür `DrawDevice.cull` setzen (CW = `CullMode::Back`, aus = `None`), nicht die Shader-Bits. **Jetzt baut der Haupt-PC 6g7** (Punkt-Sprites/Schnee, Smudges, `Draw_User_Primitives`, Graustufen, Blenden, `Fill_Screen_Alpha`, Gelände-Partikel): diese Funktionen in `D3D11Backend.cpp` nicht anfassen. Fass diese Funktionen nicht an (`Set_Stencil`, `Disable_Stencil`, `Draw_Occluded_Colour`, `Begin/End_Shadow_Volumes`, `Set_Shadow_Volume_Back_Faces`, `Draw_Shadow_Fill`, `Begin/End_Projected_Shadow`, Pipeline-Schlüssel); Trilinear-Schalter und Nebel sind fertig (`6af2512be`). Alles andere in der Datei ist frei; bei Konflikten im Pipeline-Schlüssel nach `git rebase` nachziehen. Wer zuerst fertig ist, pusht auf `dx11`; der andere holt mit `git rebase origin/dx11` nach. Gilt die Übergabe (Limit des Nutzers aufgebraucht), pushst du direkt auf `dx11`. Der Arbeitsweg für Effekte steht oben in „Übergabe DirectX 11 an den Kollegen“, Abschnitt „So geht ein Teilschritt“; der gilt schon jetzt.

25. **6g4 Bäume bauen** (Zweig `kollege/6g4` von `origin/dx11`): `Create_Tree_Shader`, `Begin_Trees`/`Draw_Trees`/`End_Trees`, `Set_Shroud_Colour_Layer` im DX11-Backend, Baum-Vertex-Shader als HLSL (Vorlage: vs.1.1-Bytecode `treesShader` in `DX8Effects.cpp`, Befehl für Befehl), toten `W3DShaderManager::setShroudTex` löschen. Prüfen wie in der Übergabe (DX8-Test-exe mit `effekte_aus.py --keep <Liste 6g3>,Create_Tree_Shader,Begin_Trees,Draw_Trees,End_Trees,Set_Shroud_Colour_Layer` plus DXT1-Test-Patch, 9 Prüf-Replays). Erwartet auf NVIDIA nach dem Trilinear-Schalter: gleich bis auf den Nebel-Rest. Fertig: Commit `[DX11] Step 6g4: trees …`, Eintrag 6g4 in [[Plan/DirectX11]], Haken in [[Plan/Roadmap]], dann auf `dx11` (nach `git rebase origin/dx11`, neu bauen, kurz nachprüfen).
26. **Danach 6g5 Wasser** genauso (Zweig `kollege/6g5`). Hinweise in der Übergabe.
27. **`materialtest`-Szene `sixteenbit` einchecken** (dein Patch, zusammen mit 25 auf `kollege/6g4`), dazu `ctest`-Eintrag D3D8 gegen W3D wie bei `mipfilter`. Die Szene bleibt als Dauerprüfung für 16-Bit-Texturen.
28. **A5-Rest, x64-C-Laufzeit** (Zweig `kollege/x64`): Welche Mathe-Funktionen der C-Laufzeit benutzt die Logik (Liste mit Fundstellen)? Prüfprogramm: je Funktion 10 Millionen Zufallswerte und die im Spiel vorkommenden Werte, 32 gegen 64 Bit, bitgleich? Weicht etwas ab: eigene, bitgleiche Fassung vorschlagen (wie bei `Inv_Sqrt_Legacy`), auf `kollege/x64` bauen und mit allen Prüf-Replays ohne Mismatch prüfen. Logik-Dateien selbst ändert weiter der Haupt-PC; schreib genau auf, wo eingesetzt werden muss.
29. **Werkzeug für Schritt 7** (Zweig `kollege/werkzeuge`, danach auf `dx11` als `scripts/renderer/…`): `dx8-dx11-compare.ps1` baut die DX8-Test-exe selbst (`effekte_aus.py --keep <Liste>`, auf NVIDIA den DXT1-Test-Patch, bauen, Patch raus, Engine-Ordner danach sauber), lässt `all-maps.py` mit beiden exe laufen und schreibt eine Tabelle Karte × Frame × Pixel × größte Abweichung, mit Ausschnitt um die größte Häufung. An 5 Karten ausprobieren.

### Neue Aufgaben (2026-12-09 nachts), in dieser Reihenfolge
Danke für 6g4 und `sixteenbit` (25, 27 erledigt, auf `dx11`). **Haupt-PC baut weiter 6g7** (die Liste oben gilt), danach **6g8** (Bildschirmfilter, Szenen-Durchgänge, Drahtgitter, `Copy_Back_Buffer_Scaled`): beides nicht anfassen. **Pipeline-Schlüssel:** 6g7 belegt die Bits 60–63 (`blendOp`, Punkt-Sprites), der 64-Bit-Schlüssel ist damit voll. Braucht Wasser weiteren Zustand im Schlüssel: nicht selbst umbauen, aufschreiben, der Haupt-PC erweitert ihn (zweites Wort). Deine Alpha-Test-Rundung (8 Bit) übernimmt der Haupt-PC beim Rebase auch in seine neuen Shader `Smudge.hlsl`/`Grayscale.hlsl`.
30. **Zuerst 26, 6g5 Wasser** (Zweig `kollege/6g5` von `origin/dx11`), wie in 26 und den Hinweisen der Übergabe.
31. **Alpha-Test auf NVIDIA nachmessen** (geändert 2026-12-09 nachts): Der Nutzer hat entschieden, den Alpha-Test wie Trilinear je Grafikkarte zu teilen (Engine `d7fb67962` auf `dx11`): `render::alphaTestIn8Bits`, auf NVIDIA 8 Bit, auf AMD float, alle Shader über `alphaTestDrops` (`W3DPixel.hlsli`); Gelände, Straßen und Brandflecken sind damit schon umgestellt. Auf AMD gemessen: wieder 0 Pixel über 8 Stufen. **Deine Aufgabe:** auf NVIDIA die 9 Prüf-Replays vorher (`8df245fa9`) und nachher (`d7fb67962`) vergleichen, besonders Gelände, Straßen und Brandflecken, die mit 8 Bit auf NVIDIA noch nicht gemessen sind. Ergebnis in [[Plan/DirectX11]], Prüflücken. Deine Zweige vorher auf `origin/dx11` neu aufsetzen.
32. **Wiederholbarkeit unter Last** (dein Fund aus 6g4, nur messen): Warum zeichnet dieselbe DX11-exe Baumpixel bei 12 gleichzeitigen Spielen manchmal um 1 anders? Das betrifft jeden Vergleich mit `-MaxParallel 12`. Eingrenzen: tritt es nur bei Bäumen auf oder auch bei Modellen/Gelände; mit 1, 4, 8, 12 Spielen; mit und ohne Trilinear-Schalter; Shader-Konstanten und Draw-Reihenfolge je Lauf protokollieren (lokaler Patch). Ergebnis und Empfehlung (z. B. höchstes sicheres `-MaxParallel`) in [[Plan/DirectX11]], Prüflücken.
33. **28 und 29 weiter** (x64-C-Laufzeit, Werkzeug für Schritt 7), wo offen.
34. **Danach 6g9 flaches Gelände** (`Begin_Flat_Terrain`, Zweig `kollege/6g9`): kommt in keinem Prüf-Replay vor ([[Plan/DirectX11]], Prüflücken). Erst einen Test-Patch bauen, der es erzwingt (wie `smudge-test.patch`), mit der DX8-exe zeigen, dass es im Bild ist, dann bauen und prüfen wie 6g4.

Weg Schritt 5 und alles an DirectX 11 macht der Haupt-PC; die 64-Bit-Vorarbeit (Ton, Videos, Code, x64-Build) macht seit 2026-12-08 der Kollege (Nutzer, [[Entscheidungen]]). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
