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

### Neue Aufgaben (2026-12-07 nachmittags), in dieser Reihenfolge
Immer die neueste exe von `dx11` bauen (vorher `git pull`). Bilder streng vergleichen: `imagediff --tolerance 0 --max-bad-percent 0`.

1. ✅ (2026-12-07: Viewport 0×0 wegen Texturgröße 0, dazu zwei weitere Fehler beim Auftragen; [[Replays/Liste]] Punkt 7) **Warum zeigt NVIDIA keine Textur-Schatten?** (eigener Fund) Auf der RTX 3060 zählt `projection-test.patch` Tausende Textur-Schatten, im Bild ist keiner; auf der AMD-Karte des Haupt-PCs sind sie deutlich zu sehen (`ZH_TEST_PROJECTION=1`, messung1, Frame 3600: große weiche Flecken). Nur messen, nichts einchecken. Ansatzpunkte in `W3DProjectedShadow.cpp`: Gelingt `Create_Render_Target` mit `A8R8G8B8` oder läuft der Ausweichweg ohne Alpha (`m_renderTargetHasAlpha`)? Was steht nach `W3DProjectedShadow::updateTexture` im Renderziel bzw. in der kopierten Textur (lokal als Bild speichern, z. B. über `Renderer::Read_Render_Target_Rect`)? Verwirft der Alpha-Test in `Begin_Projected_Shadow` alle Pixel? Ziel: die Ursache in einem Satz, mit Beleg (Zahlen, Bilder). Ergebnis in [[Replays/Liste]] beim Abschnitt Textur-Schatten. Unter DX11 muss es später auf beiden Karten gleich aussehen.
2. ✅ (2026-12-07: Tabelle in [[Replays/Liste]]; Schnee, Bäume, umkippende Bäume, Smudge (`textur-schatten.rep`, Mikrowellen-Panzer) und Gelände-Partikel (nur mit Test-INI) haben Prüf-Frames, Wellen am Strand noch nicht) **Prüfbilder für die Dateien von Weg Schritt 5.** `W3DSnow`, `W3DSmudge` und `W3DStatusCircle` sind schon erledigt (Haupt-PC). Für Hitzeflimmern fehlt nur noch ein echtes Replay: ein kurzes Gefecht mit **Mikrowellen-Panzer (USA) oder GPS-Störer (GLA)** im Bild, Frames heraussuchen, zwei Läufe pixelgleich. Für `W3DWaterTracks` (Wellen am Strand), `W3DTreeBuffer` (Bäume, auch umfallende und sich biegende) und `W3DTerrainParticles` herausfinden: (a) Was löst es im Spiel aus (INI- und Kartensuche wie bei den Bildschirmfiltern; Skript gern in `scripts/renderer/` auf `kollege/<thema>`)? (b) Treffen es die Replays aus [[Replays/Liste]] und in welchen Frames ist es im Bild? Dazu lokal einen Zähl-Patch wie `occlusion-test.patch` schreiben (je Datei die Zeichenaufrufe zählen, Ausgabe über eine Umgebungsvariable), nie einchecken; den Patch selbst in den Vault-Ordner `Werkzeuge/` legen. (c) Wenn keines es trifft: ein Gefecht aufnehmen, in dem es gut zu sehen ist, Frames suchen und zwei Läufe pixelgleich prüfen. Ergebnis als Tabelle in [[Replays/Liste]].
3. ✅ (2026-12-07: `textur-schatten.rep` mit Rezept in [[Replays/Liste]], Mod-INI wieder entfernt) **Mod-Replay mit Textur-Schatten** (für später, unabhängig von NVIDIA). Ein kurzes eigenes Gefecht mit der Mod-INI (Humvee und Crusader mit `Shadow = SHADOW_PROJECTION`, große Gebäude gehen erst mit einer exe ab Engine `6542bb6c7`, ältere stürzen dabei ab, siehe [[Plan/Szene-und-Schatten]]) als `textur-schatten.rep` aufnehmen, INI-Rezept in [[Replays/Liste]] (keine EA-Dateien in den Vault). Die Bilder nimmt der Haupt-PC auf seiner AMD-Karte auf. Danach die Mod-INI wieder aus dem Testordner nehmen.

Die Diagnose-INI (Dozer in `bitter-winter.rep`, Punkt 4 in [[Replays/Liste]]) prüft der Haupt-PC auf der AMD-Karte.

Weg Schritt 5 sowie die Vorarbeit 64 Bit (Ton und Videos) übernimmt der Haupt-PC selbst (Nutzer, 2026-12-07). Den eigenen Launcher (Etappe 6) baut der Kollege erst, wenn der Engine-Umbau so weit ist (Nutzer, 2026-12-07).

Das Spiel läuft dafür auf dem eigenen PC. Auf dem Haupt-PC stören eigene Spielstarts die laufenden Bildvergleiche.
