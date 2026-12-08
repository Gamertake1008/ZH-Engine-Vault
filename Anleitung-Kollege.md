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

Erledigt (2026-12-07 nachts): Kampagnen-Abweichung erklärt (Ladebildschirm nach Wanduhr verschiebt nur den Client-Zufall, Logik gleich), graue Knöpfe mit Prüf-Frames (vom Haupt-PC gegen `render2d` geprüft), Texturfilter-Prüfbilder (9 Einstellungen), Gegenprobe NVIDIA Teil 2 (23/23). Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

Erledigt (2026-12-08 früh): 35 Shader-Kombinationen gezählt (15 nicht in messung1, 11 mit Prüfstelle), Abziehbilder kommen nicht vor, Kantenglättung auf NVIDIA, 16-Bit-Texturen und Textur-Formate. Einzelheiten in [[Replays/Liste]] und [[Plan/DirectX11]].

Erledigt (2026-12-08 tags): messung-wasser gezählt (in beiden Haupt-Replays fehlen noch 10 Shader-Kombinationen), dynamische Detailstufe und Logik (EA hat die Logik-Werte stillgelegt, eine Mod-INI lässt Partien auseinanderlaufen), Sortier-Renderer (5 von 10 Aufrufern mit Prüfstelle) und Modelle (Ausblenden, Ketten, skaliert nie). Einzelheiten in [[Technik-Fallen]] und [[Replays/Liste]].

### Neue Aufgaben (2026-12-08 nachmittags), in dieser Reihenfolge
**Was sich heute geändert hat** (Haupt-PC, `dx11`):
- `cabbb7d60`: Aufnahmen mit `-captureFrames` hängen nicht mehr an der echten Uhr. Keine dynamische Detailstufe, kein Ladebildschirm-Zeichnen mitten im Anlegen der Kartenobjekte (deine Kampagnen-Ursache), feste Zeit für Nebel und Uferwellen. Neu: `scripts/renderer/multi-check.ps1` (alle Prüf-Replays auf einmal). Alle Vergleiche streng; bei einer Abweichung nehmen die Skripte **beide** Seiten neu auf.
- `15171412f`: `shader.cpp` fertig (Zähler „Ziel“ 201). Danach folgt das Löschen der toten Spiegel-Zweige (`Invert_Backface_Culling`), dann `texturefilter.cpp`, `formconv.cpp`, `dx8renderer.cpp`, `sortingrenderer.cpp`.
- Basis-exe zum Vergleichen: `0e728c77d` + [[Werkzeuge/capture.patch]] (heute erneuert, enthält die Aufnahme-Regeln) + [[Werkzeuge/sky.patch]]. Eine ältere Basis-exe nimmt anders auf, also neu bauen.

Immer vorher `git pull` (Engine und Vault), Bilder nur streng vergleichen (`imagediff --tolerance 0 --max-bad-percent 0`), Test-Patches nur lokal. Optionsdateien (`Options.ini`, `Options_Instance02.ini`) vorher sichern und danach per Hash prüfen, dass sie wieder gleich sind.

1. **Gegenprobe auf NVIDIA mit den neuen Aufnahme-Regeln.** Neueste `dx11` bauen, Basis-exe wie oben bauen. Dann `multi-check.ps1 -MaxParallel 12` mit allen Prüf-Replays (Aufruf steht in [[Plan/DirectX11]], Werkzeuge; dazu `textur-schatten.rep` und `acht-farben-2.rep` mit ihren Frames, falls vorhanden). Erwartet: alles 0 Pixel. Zusätzlich einmal dieselbe exe gegen sich selbst (`-BaseExe` und `-PortExe` gleich), auch 12 gleichzeitig: Sind zwei Läufe unter Last jetzt immer gleich? Ergebnis mit Zahlen und allen „nicht wiederholbar“-Hinweisen des Skripts.
2. **Kampagnenkarten unter Last.** `all-maps.py --campaign`: zwei volle Läufe mit derselben neuen exe, einer davon unter Rechenlast (wie damals bei CHI06). Vorher wichen CHI01, CHI05, CHI06, md_chi05_intro und md_usa02 ab (Ladebildschirm). Sind jetzt alle 850 Bilder gleich? Wenn nicht: welche Karten, und mit [[Werkzeuge/ladezeit-zufall-test.patch]] (an den neuen Stand anpassen) die Ursache.
3. **Seltenes Flackern, das auch das Original hat** ([[Offene-Fragen]], erster Punkt). Auf dem Haupt-PC flackern `lights-out` Frame 300 (70 Pixel oben am Rand, x 966–975, y 1–15 in 1280×720) und `messung1` Frame 1800 (ein Pixel bei 725/376) in etwa 4 % der Läufe, Basis und Umbau gleich oft.
   - a) Mit [[Werkzeuge/flacker-zaehlen.ps1]] auf NVIDIA je 96 Läufe zählen (Bilder danach nach Inhalt gruppieren). Flackert es dort auch, gleich oft, an denselben Stellen?
   - b) Ursache eingrenzen, ausgeschlossen sind schon: Ladebildschirm, Nebel, Uferwellen, Texturladen. Vorschläge: Welches Objekt steht in lights-out oben am Rand (ein dunkles Modell, in der seltenen Variante fehlt seine obere linke Ecke)? Mit lokalen Schaltern zählen: ohne Schatten, ohne Partikel, ohne dieses Objekt. Client-Zufall je Bild mitschreiben und eine seltene gegen eine normale Variante vergleichen: Ab welchem Bild und an welcher Aufrufstelle weichen sie ab?
   - Ergebnis: Ursache und ein Vorschlag, wie man es im Aufnahme-Modus fest macht. Den Code ändert der Haupt-PC.
4. **Statische Detailstufe beim Laden und Gefechts-Replays** (dein Fund in [[Technik-Fallen]]): Läuft `messung1.rep` mit einer anderen Detailstufe oder ohne Bäume anders ab? Ohne `-captureFrames` (das erzwingt „Very High“), z. B. `-headless -replay messung1.rep`, einmal mit `StaticGameLOD = Low` und einmal mit `High`/`VeryHigh` in `Options_Instance02.ini`, dazu „Bäume aus“. Meldet das Replay eine CRC-Abweichung, oder bleibt die Logik gleich (Logik-Protokoll wie bei Aufgabe 2 von heute)? Wenn sie abweicht: Welche Objekte entstehen anders?
5. **Geskriptete Kamerafahrten in Mehrspielerkarten suchen** (dein zweiter Kandidat). Wie `screen-filter-scripts.py`: Welche Karten (Mehrspieler, Gefecht) haben Skripte, die auf „Kamerabewegung fertig“ warten und davor zoomen, neigen oder drehen? Gibt es keine, ist der Fall auf Einzelspieler begrenzt; sonst je Karte Skriptname und was danach passiert.

Nur messen und beschreiben, kein Engine-Code (Sperrliste oben gilt). Ergebnisse: 1 und 2 in [[Plan/DirectX11]] (Werkzeuge), 3 in [[Offene-Fragen]] (den ersten Punkt ergänzen), 4 und 5 in [[Technik-Fallen]] (dein Determinismus-Abschnitt), kurz in [[Plan/Roadmap]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
