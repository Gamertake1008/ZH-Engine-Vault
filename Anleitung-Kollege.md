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
Szene und Schatten (Weg 4f–4j) sind fertig. Der Haupt-PC macht jetzt Weg Schritt 5 ([[Plan/DirectX11]]): die restlichen Dateien mit D3D8-Begriffen. Bis `sortingrenderer.cpp` ist alles fertig (`07b336ff3`); die kleinen Reste sind fertig (`ff3bb441a`); jetzt kommen `FlatHeightMap`/`HeightMap`/`BaseHeightMap` (Farbmaske und Rest) und die `DX8Wrapper`-Aufrufe in `W3DDisplay`. Damit nichts kollidiert:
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

Erledigt (2026-12-08 früh): 35 Shader-Kombinationen gezählt (15 nicht in messung1, 11 mit Prüfstelle), Abziehbilder kommen nicht vor, Kantenglättung auf NVIDIA, 16-Bit-Texturen und Textur-Formate. Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

Erledigt (2026-12-08 tags): messung-wasser gezählt (in beiden Haupt-Replays fehlen noch 10 Shader-Kombinationen), dynamische Detailstufe und Logik (EA hat die Logik-Werte stillgelegt, eine Mod-INI lässt Partien auseinanderlaufen), Sortier-Renderer (5 von 10 Aufrufern mit Prüfstelle) und Modelle (Ausblenden, Ketten, skaliert nie). Einzelheiten in [[Technik-Fallen]] und [[Replays/Liste]].

Erledigt (2026-12-08 nachmittags): NVIDIA mit den neuen Aufnahme-Regeln 78/78 gleich, Kampagne unter Last 847/850 (Rest: Maus-Tooltip nach 800 ms echter Zeit), Flackern auf NVIDIA 0 von 480 Läufen (hängt am Haupt-PC), statische Detailstufe bei Gefechten sicher, Kamerafahrten nur im Einzelspieler. Einzelheiten in [[Plan/DirectX11]], [[Offene-Fragen]] und [[Technik-Fallen]]. Der Tooltip-Fix ist drin (`f02617ddd`), die Flacker-Messung mit deiner Patch-exe macht der Haupt-PC.

Erledigt (2026-12-08 abends): Farbmaske im Gelände gezählt (Prüfstelle messung-wasser 2400/3600/4800), Drahtgitter nur über die Debug-Taste, die 52 `W3DDisplay`-Aufrufe sind toter `EXTENDED_STATS`-Code (der Haupt-PC löscht ihn), Kampagnen werden nie als Replay aufgenommen. Einzelheiten in [[Replays/Liste]], [[Plan/DirectX11]] und [[Technik-Fallen]].

### Neue Aufgaben (2026-12-08 spät), in dieser Reihenfolge
**Was sich geändert hat** (Haupt-PC, `dx11`): `f02617ddd` beim Aufnehmen kein Maus-Tooltip mehr, neuer Schalter `-mute`; `ab21da023` mit `-mute` laufen Videos ohne Tonspur. Stumm startest du nur noch mit `-mute` (alle Lautstärken 0, Ton bleibt an); die Skripte machen das schon. **Nie `-noaudio`:** Das überspringt Kartenskript-Sounds, die den Logik-Zufall ziehen, und das Replay meldet einen Mismatch ([[Technik-Fallen]]). `Werkzeuge/capture.patch` ist neu, die Basis-exe also neu bauen (`0e728c77d` + `capture.patch` + `sky.patch`), sonst kennt sie `-mute` nicht und spielt mit Ton.

Immer vorher `git pull` (Engine und Vault), neueste `dx11` bauen, Bilder nur streng vergleichen (`imagediff --tolerance 0 --max-bad-percent 0`), Test-Patches nur lokal. Optionsdateien vorher sichern und danach per Hash prüfen. **Instanz-Falle:** Parallele Spiele lesen `Options_Instance02.ini`, `03` … ([[Technik-Fallen]]); keine übrigen Spiele laufen lassen.

1. **Gegenprobe auf NVIDIA: Tooltip und `-mute`.**
   - Stille: `Werkzeuge\mute-test.ps1 -GameDir D:\ZH-Engine-Test -Exe <exe>` (braucht `peak.cs` daneben), einmal mit der Port-exe, einmal mit der Basis-exe. Erwartet: alle 9 Replays „lautester Wert 0“, „kein Mismatch“, keine Zeitüberschreitung; die Kontrolle ohne `-mute` über 0. Achtung: Die Kontrolle ist am Anfang 15 Sekunden zu hören.
   - Streng: alle 11 Prüf-Replays mit `multi-check.ps1 -MaxParallel 12` wie bei deiner Gegenprobe heute Nachmittag ([[Plan/DirectX11]], Werkzeuge). Erwartet 78 von 78 gleich.
   - Kampagne unter Last noch einmal wie Lauf b von heute Nachmittag (24 Rechenprozesse und ein Build nebenbei). Vorher 847 von 850, die 3 Reste waren der Tooltip. Erwartet jetzt 850 von 850. Wenn nicht: Rechteck und Ursache wie beim Tooltip beschreiben.
2. **Welche Dateien binden `dx8wrapper.h` ohne Bedarf ein?** `python scripts/renderer/count-d3d-terms.py --files --group Ziel` listet die 38 Dateien, die `D3D8`/`dx8wrapper.h` einbinden. Je Datei lesen, was sie daraus wirklich benutzt: `DX8Wrapper::`-Aufrufe, D3D-Typen, Makros, oder Klassen, die nur über `dx8wrapper.h` mitkommen (Vertex- und Index-Puffer, `TextureClass`, `ShaderClass` …). Lokal ausprobieren: Einbindung entfernen, bauen, notieren, was fehlt (nicht einchecken). Ergebnis als Tabelle in [[Replays/Liste]] (neuer Abschnitt): Datei | benutzt daraus | Vorschlag (Einbindung weg, oder stattdessen `Renderer.h` bzw. welcher Kopf). Nichts umbauen.
3. **Textur-Schatten: Prüfstellen für die Reparatur.** Vor Schritt 6 repariert der Haupt-PC die Textur-Schatten (Umriss in richtiger Größe, mit eigener Kopie projizieren, Farbe festlegen, [[Entscheidungen]]). Dafür braucht er Bilder, an denen man jeden Teil sieht. Mit `projection-test.patch` (`ZH_TEST_PROJECTION=1`, nur lokal) die 9 Prüf-Replays an vielen Frames aufnehmen und die Zähler (`projshadows`, `terrain`, `objects`, `toolarge`) je Frame mitschreiben. Gesucht, je mit Replay, Frame, Zählerwerten und was dort steht:
   - a) Schatten auf Gelände nah an der Kamera, b) Schatten auf Modellen (`objects` > 0, z. B. Einheit neben Gebäude), c) große Fläche (`toolarge` > 0, sonst mit `proj-kachelzwang.patch`), d) Nacht (`lights-out`), e) Schatten am Rand von Nebel oder Schwarz.
   - Je Stelle zwei Läufe: Sind die Zähler gleich? Auf NVIDIA sieht man den Schatten heute nicht (Punkt 7 im Abschnitt Textur-Schatten); die Bilder nimmt danach der Haupt-PC auf. Ergebnis in [[Replays/Liste]], Abschnitt Textur-Schatten.
4. **Kantenglättung (offene Prüflücke in [[Plan/DirectX11]]).** messung1 Frame 300 und 1800 mit `AntiAliasing = 0, 2, 4, 8` (in allen Instanz-Dateien). Lokaler Log-Patch: Welche Stufe fordert das Spiel beim Start an, was antwortet `CheckDeviceMultiSampleType`, mit welchem `MultiSampleType` wird das Gerät wirklich angelegt, was gibt `Renderer::Get_Multisample_Count` danach zurück? Sind die Bilder verschieden? Wenn das Gerät glättet, die Aufnahme aber gleich bleibt: Wo liest die Aufnahme das Bild (`TheFrameCapture`), vor oder nach dem Auflösen der Abtastungen? Vorschlag, wie ein geglättetes Bild prüfbar wird. Ergebnis in [[Plan/DirectX11]] (Prüflücke Kantenglättung).

Nur messen und beschreiben, kein Engine-Code (Sperrliste oben gilt). Ergebnisse kurz auch in [[Plan/Roadmap]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
