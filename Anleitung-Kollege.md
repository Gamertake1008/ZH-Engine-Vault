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

### Neue Aufgaben (2026-12-08 abends), in dieser Reihenfolge
**Was sich geändert hat** (Haupt-PC, `dx11`): `0bfad2a24` texturefilter, `a7954a48a` formconv, `83978be7d` dx8renderer, `07b336ff3` sortingrenderer (neuer Kopf `renderstate.h`), `ff3bb441a` kleine Reste (camera, render2dsentence, W3DScreenshot, rddesc). Zähler „Ziel“ 35. Die **Farbmaske im Gelände** ist inzwischen umgebaut (`56e0d2b28`, Zähler 25): Die Stellen aus Aufgabe 1 rufen jetzt `Renderer::Begin_Water_Edge_Alpha`/`End_Water_Edge_Alpha`/`Write_Colour_Without_Alpha`, gezählt wird dort genauso. Danach kommen der Drahtgitter-Weg in `HeightMap` (Aufgabe 2) und die `DX8Wrapper`-Aufrufe in `W3DDisplay` (Aufgabe 3).

**Neu seit `f02617ddd`:** Im Aufnahme-Modus gibt es keinen Maus-Tooltip mehr. Stumm startest du jetzt mit `-mute` (alle Lautstärken 0, Ton bleibt an, Videos ohne Tonspur, seit `ab21da023`); die Skripte machen das schon. **Nie `-noaudio`:** Das überspringt Kartenskript-Sounds, die den Logik-Zufall ziehen, und das Replay meldet einen Mismatch ([[Technik-Fallen]]). Basis-exe mit dem neuen `Werkzeuge/capture.patch` neu bauen, sonst kennt sie `-mute` nicht und spielt mit Ton.

Immer vorher `git pull` (Engine und Vault), neueste `dx11` bauen, Bilder nur streng vergleichen (`imagediff --tolerance 0 --max-bad-percent 0`), Test-Patches nur lokal. Optionsdateien vorher sichern und danach per Hash prüfen. **Instanz-Falle:** Parallele Spiele lesen `Options_Instance02.ini`, `03` … ([[Technik-Fallen]]); keine übrigen Spiele laufen lassen.

1. ✅ **Farbmaske im Gelände: Wer läuft wann?** Zählpatch (nur lokal) an allen Stellen, die die Farbmaske setzen (seit `56e0d2b28` die drei `Renderer`-Aufrufe oben), je mit eigener Marke:
   - `BaseHeightMap.cpp`: `renderShoreLines` (nur WorldBuilder) und `renderShoreLinesSorted` (Spiel): Anfang „nur Alpha“, Ende „wieder RGB“, und je der vorzeitige Ausstieg bei `!ib || !vb`; dazu die Stelle vor `renderTrees` (Zeile ~2793).
   - `HeightMap.cpp` (Zeile ~2013) und `FlatHeightMap.cpp` (Zeile ~542): „Gelände schreibt kein Alpha“, nur wenn der Back-Buffer `A8R8G8B8` ist.
   - Mitschreiben: das Back-Buffer-Format, ob `m_showSoftWaterEdge` an ist, und je Lauf, ob das flache Gelände (`FlatHeightMap`) oder das normale (`HeightMap`) zeichnet.
   - In allen 160 Läufen zählen (wie beim Sortier-Renderer). Ergebnis: eine Tabelle Marke → Aufrufe, Läufe, Frames mit. Für jede Marke, die vorkommt, eine Prüfstelle (Replay, Frame), an der man den Unterschied sieht: Ufer-Alpha weglassen (`ZH_TEST_SKIP…`), a gegen b. Marken, die nie vorkommen: Wodurch könnten sie entstehen?
   - Auf dem Haupt-PC schreiben in messung-wasser rund 4.900 Zeichnungen und im Menü rund 9.100 nur Alpha, in messung1 keine. Passt das zu deinen Zählungen?
2. ✅ **Drahtgitter im Gelände** (`HeightMap.cpp` Zeile ~1940–1975, `doMultiPassWireFrame`): Der Weg läuft bei `SCENE_PASS_ALPHA_MASK` oder `EXTRA_PASS_CLEAR_LINE`. Ohne Texturen setzt er den Texturfaktor auf `0xff808080`, danach auf `0xff008000`. Wann erreicht das Spiel diese Wege, mit und ohne `WW3D::Is_Texturing_Enabled()`? Mit Zählpatch in den 160 Läufen zählen. Kommt der Weg ohne Texturen nie vor: Wodurch könnte er entstehen (Debug-Schalter, WorldBuilder)?
3. ✅ **`W3DDisplay.cpp`: die 52 Aufrufe von `DX8Wrapper::`** (`python scripts/renderer/count-d3d-terms.py --lines Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp` zeigt die D3D-Zeilen, `grep -n "DX8Wrapper::"` alle Aufrufe). Je Aufruf: in welcher Funktion, wofür (Gerät anlegen, Auflösung, Gamma, Statistik, Bildschirmfilter …), und ob es schon eine passende `Renderer::`-Funktion gibt (`Renderer.h`). Dann mit Zählpatch zählen, welche in den 160 Läufen vorkommen. Ergebnis als Tabelle in [[Replays/Liste]] (neuer Abschnitt). Nichts umbauen.
4. ✅ **Kampagnen-Replay für die Detailstufe** (offener Punkt aus deiner Aufgabe 4): Eine Kampagnenmission spielen und als Replay aufnehmen (rund 5 Minuten reichen, eine Karte mit Bäumen und Zierobjekten). Dann wie bei messung1 mit Logik-Protokoll abspielen: `StaticGameLOD = Low`, `VeryHigh` und „ohne Bäume“. Bleibt die Logik Zeile für Zeile gleich? Wenn nicht: ab welchem Frame, und welche Objekte fehlen oder kommen dazu. Das Replay mit Rezept unter `Replays/` ablegen.

Nur messen und beschreiben, kein Engine-Code (Sperrliste oben gilt). Ergebnisse: 1–3 in [[Replays/Liste]] (je eigener Abschnitt) und kurz in [[Plan/DirectX11]] (Prüflücken), 4 in [[Technik-Fallen]] (dein Determinismus-Abschnitt), kurz in [[Plan/Roadmap]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
