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

### Neue Aufgaben (2026-12-08 tags), in dieser Reihenfolge
Der Haupt-PC baut weiter die großen Dateien von Weg Schritt 5 um (`shader.cpp` ist fertig, jetzt `texturefilter.cpp`, danach `formconv.cpp`, `dx8renderer.cpp`, `sortingrenderer.cpp`). **Neu seit 2026-12-08 (`dx11` `cabbb7d60`):** Aufnahmen mit `-captureFrames` hängen nicht mehr an der echten Uhr (keine dynamische Detailstufe, kein Ladebildschirm mitten im Anlegen der Kartenobjekte, feste Zeit für Nebel und Uferwellen). Zwei Läufe derselben exe sind damit auch mit vielen Spielen gleichzeitig gleich, auch auf Kampagnenkarten sollte die Abweichung durch den Ladebildschirm weg sein (bitte bei Gelegenheit mit CHI06 gegenprüfen). Eine Basis-exe für Vergleiche immer mit dem neuen [[Werkzeuge/capture.patch]] + [[Werkzeuge/sky.patch]] auf `0e728c77d` bauen. Immer die neueste exe von `dx11` bauen (vorher `git pull`), Bilder streng vergleichen: `imagediff --tolerance 0 --max-bad-percent 0`. **Achtung:** Ohne `--max-bad-percent 0` lässt `imagediff` bis 0,5 % abweichende Pixel als „MATCH“ durch. Zähl- und Test-Patches nur lokal, nie einchecken.

1. ✅ (2026-12-08 tags: 22 von 35 Kombinationen in messung-wasser, 5 der 15 fehlenden darunter, in beiden Haupt-Replays fehlen noch 10; siehe [[Replays/Liste]]) **Rest von Aufgabe 1: `messung-wasser.rep`.** Liegt jetzt im Vault unter `Messungen/messung-wasser.rep` (nach `Replays\` kopieren). Mit [[Werkzeuge/shader-zaehl-test.patch]] die Shader-Kombinationen in messung-wasser zählen (bis Frame 4.800). In der Tabelle „Shader-Kombinationen“ in [[Replays/Liste]] eine Spalte „messung-wasser“ ergänzen und sagen, welche der 15 Kombinationen dort vorkommen.
2. ✅ (2026-12-08 tags: EA hat `SlowDeathScale` und `DebrisSkipMask` überall auf no-op gesetzt; Mod-INI mit EAs auskommentierten Werten: 12 gleiche Läufe unter Last enden in 4 verschiedenen Spielständen, Replay meldet CRC-Abweichung; Detailstufe schaltet auch bei `-captureFrames` nach echter Bildrate; weitere Stellen: statische Detailstufe beim Kartenladen (nur Einzelspieler), Skript-Kamerafahrten je Bild; siehe [[Technik-Fallen]]) **Dynamische Detailstufe und Spiellogik (Determinismus):** Die dynamische Detailstufe wird nach der **echten** Bildrate gewählt (`W3DDisplay::draw` → `findDynamicLODLevel`). Sie setzt nicht nur Partikel-Werte, sondern auch `SlowDeathScale`, und den liest die **Spiellogik** (`SlowDeathBehavior.cpp`, Zeile mit `getSlowDeathScale`: bei 0 wird die Einheit sofort gelöscht, sonst das Sterben beschleunigt).
   - a) Lies in `INIZH.big` die `DynamicGameLOD`-Blöcke von `GameLOD.ini`: alle Werte je Stufe (`MinimumFPS`, `SlowDeathScale`, Partikel-/Trümmer-Masken …). Ist `SlowDeathScale` überall 1, wirkt es im normalen Spiel nicht.
   - b) Zeige mit einer Test-INI (lose `Data\INI\GameLOD.ini` mit `SlowDeathScale` < 1 in den unteren Stufen; **danach wieder entfernen**, `Data` ist ein Link auf die Steam-Installation), ob dieselbe Partie unter Last (viele Spiele gleichzeitig) und ohne Last anders abläuft. Ohne `-captureFrames` und nicht `-headless` (sonst wird nicht gezeichnet und die Stufe nie umgeschaltet). Prüfen über die Replay-Abweichungsmeldung bzw. Geld/Einheiten am Ende.
   - c) Gibt es weitere Werte, die nach Bildrate oder Wanduhr gewählt werden und die Logik berühren? (`grep` nach `getAverageFPS`, `m_averageFPS`, `timeGetTime`, `GetTickCount` außerhalb von GUI/Netzwerk.)
   Nur messen und beschreiben, kein Engine-Code. Ergebnis als Abschnitt in [[Technik-Fallen]] (Determinismus) und kurz in [[Plan/Roadmap]].
3. ✅ (2026-12-08 tags: 5 von 10 Aufrufern kommen vor, alle mit Prüfstelle; Ring, Kugel, Linie, Box, Dynamesh nie; siehe [[Replays/Liste]]) **Sortier-Renderer (`sortingrenderer.cpp`, Vorarbeit):** Durchsichtiges wird gesammelt, nach Abstand sortiert und am Ende des Bildes gezeichnet (`SortingRendererClass::Insert_Triangles`, `Flush`). Wer schickt etwas hinein? Aufrufer laut Code: `dx8polygonrenderer.h` (Modelle mit `SORT`-Flag), `dynamesh`, `pointgr` (Punktgruppen), `ringobj`, `sphereobj`, `seglinerenderer`, `streakRender`, `linegrp`. Zähle mit einem lokalen Patch je Aufrufer, wie oft und in welchen Frames (über alle Prüf-Replays, messung1, messung-wasser, `all-maps.py`). Je Aufrufer eine wiederholbare Prüfstelle (Replay + Frame, zwei Läufe gleich, Pixelzahl, wenn man ihn mit einem lokalen Schalter weglässt). Wenn ein Aufrufer nie vorkommt: aufschreiben, ob INI/Modelle ihn auslösen könnten. Ergebnis als Abschnitt „Sortier-Renderer“ in [[Replays/Liste]].
4. ✅ (2026-12-08 tags: Ausblenden mit/ohne Alpha-Test und Material-Ersatz (Ketten) mit Prüfstellen in messung1; skalierte Teile kommen nie vor; sortierte Modelle ignorieren das Ausblenden; siehe [[Replays/Liste]]) **Modelle (`dx8renderer.cpp`, Vorarbeit):**
   - a) **Ausblenden** (`Get_Alpha_Override() != 1`, Zeile ~1835: Material-Deckkraft und Alpha-Schwelle 0x60 × Wert): Wo blenden Modelle aus (Tarnung, Gebäude-Platzhalter, Einheiten im Nebel …)? Prüfstellen mit zwei Läufen gleich, getrennt nach „mit Alpha-Test“ und „ohne“.
   - b) **Skalierte Objekte** (`Get_ObjectScale() != 1`, Normalen werden normiert): welche Objekte, Prüfstellen.
   - c) **Material-Ersatz** (`USER_DATA_MATERIAL_OVERRIDE`): wer setzt das, wo im Bild, Prüfstellen.
   Ergebnis als Abschnitt „Modelle“ in [[Replays/Liste]].

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
