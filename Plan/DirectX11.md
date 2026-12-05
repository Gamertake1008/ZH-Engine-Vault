# DirectX 11 — Umbauplan (überarbeitet 2026-12-04)

> **PRIO 1:** Niemals schnell fertig werden wollen. Zeit lassen, logisch denken, keine Umwege und keine Abkürzungen. Der Nutzer hat mehr als genug Zeit. Siehe [[CLAUDE]].

**Vorgabe des Nutzers: richtig gebaut, nativ in DirectX 11, keine Abkürzung, nichts halb fertig.**
→ Der zuerst vorgeschlagene Weg „D3D8-Schnittstelle auf D3D11 nachbauen“ (Übersetzungsschicht) ist **verworfen**. Siehe [[Entscheidungen]].

## Ausgangslage (Analyse 2026-12-04)
- 89 Dateien hängen an DirectX 8; ~1.300 Aufrufe `DX8Wrapper::…` (150 Funktionen) + ~430 direkte D3D8-Aufrufe außerhalb der Grafikbibliothek.
- Direkte Aufrufe vor allem in `W3DWater.cpp` (143), `W3DShaderManager.cpp` (93), `W3DVolumetricShadow.cpp` (82), `W3DProjectedShadow.cpp` (61).
- Alte **Fixed-Function-Grafik** (Render-/Texturstufen-Zustände statt Shader), 13 Assembler-Shader (`*.nvp`) + Pixel-Shader, D3DX8 in 12 Dateien.
- Kern: `WW3D2` (`dx8wrapper`, `dx8renderer`, `dx8polygonrenderer`, `dx8vertexbuffer`, `dx8indexbuffer`, `texture`, `shader`, `vertmaterial`).

## Zielarchitektur
1. **Render-Schnittstelle (RHI)** im Stil moderner APIs, 64-Bit-fest: Gerät, Puffer, Texturen, Konstantenpuffer, **Pipeline-Zustandsobjekte** (statt hunderter Einzelschalter), Render-Pässe.
2. **D3D11-Backend** als einzige Umsetzung dieser Schnittstelle.
3. **Material- und Shadersystem in HLSL**: Die W3D-Materialien (VertexMaterial + Shader-Einstellungen + Texturen) werden auf einen festen Satz echter HLSL-Shader abgebildet, beim Bauen kompiliert. Licht, Nebel, Alpha-Test, Blending sauber im Shader.
4. **Jedes Grafik-Subsystem wird auf die neue Schnittstelle umgeschrieben** — keine D3D8-Aufrufe mehr irgendwo.
5. **D3D8 und D3DX8 werden vollständig entfernt.**

## Etappen
| # | Inhalt | fertig wenn |
|---|---|---|
| 1 | Werkzeuge: Bildvergleich (Screenshot gleicher Replay-Stelle, alt gegen neu), GPU-Zeitmessung | wir jeden Unterschied sehen |
| 2 | RHI entwerfen + D3D11-Backend (Gerät, Swapchain, Vollbild/Fenster, Auflösungen, Puffer, Texturen, Formate, Zustände) | Testbild + Textur auf dem Schirm |
| 3 | Material-/Shadersystem in HLSL, Ersatz für Fixed-Function | Shader decken alle W3D-Materialien ab |
| 4 | W3D-Modelle (Mesh-/Polygon-Renderer, Skinning) | Einheiten, Gebäude korrekt |
| 5 | 2D/Oberfläche, Text, Maus | Menüs vollständig |
| 6 | Gelände (Heightmap, Texturmischung, Straßen, Brücken, Klippen) | Karten korrekt |
| 7 | Wasser, Bäume, Schnee, Smudge, Shroud/Nebel des Krieges | |
| 8 | Partikel und Effekte | |
| 9 | Schatten (Volumen- und projizierte Schatten), Render-Targets, Nachbearbeitung | Bild vollständig |
| 10 | D3D8 + D3DX8 entfernen, Aufräumen | kein Altcode |
| 11 | Abnahme: alle Karten, Replays, Bildvergleich, Leistung, verschiedene GPUs (AMD/NVIDIA/Intel) | D3D11 ist die Engine |
| 12 | Neu: MSAA, bessere Schatten, Hoch-/Widescreen-Auflösungen | sichtbarer Gewinn |

## Folgen
- **Während des Umbaus**: Ein Bild kann nicht halb mit D3D8 und halb mit D3D11 gezeichnet werden. Der D3D11-Zweig zeigt erst nach Etappe 9 das komplette Spiel. Bis dahin bleibt die heutige exe (D3D8) zum Spielen; der Umbau läuft auf einem eigenen Git-Zweig.
- Deutlich mehr Arbeit als die Übersetzungsschicht, dafür sauberer Code, bessere Leistung, und neue Grafik-Features sind danach einfach.
- Für 64 Bit ([[Plan/64-Bit]]) ist danach nur noch Audio (Miles), Video (Bink) und Code-Bereinigung offen.

## Fortschritt
### 2026-12-04 — Etappe 2 begonnen: RHI + D3D11-Backend steht
- Code-Zweig **`dx11`** (GitHub `Gamertake1008/ZH-Engine`). `main` bleibt die spielbare D3D8-Version.
- `Core/Libraries/Source/RHI/Include/RHI/RHI.h` — die neue Render-Schnittstelle: Geräte, Puffer, Texturen (mit Mips, BC/DXT-Formaten), **Pipeline-Zustandsobjekte** (Blend/Tiefe/Stencil/Raster), Sampler, Render-Targets, Capture. Kein D3D-Typ dringt nach außen.
- `Core/Libraries/Source/RHI/Source/D3D11Device.cpp` — D3D11-Umsetzung: Flip-Modell-Swapchain (Tearing für ungedrosselte FPS), Zustands-Cache (gleiche Zustände teilen sich ein D3D-Objekt), Debug-Namen für Grafik-Debugger.
- **HLSL wird beim Bauen kompiliert** (CMake-Funktion `rhi_add_shader`, fxc, Konvention row-major + `mul(vektor, matrix)` wie die Engine).
- **Testprogramm `rhitest.exe`** (`build\win32\Core\Release\`): Szene mit Tiefenpuffer, Alpha-Blending, Mip-Stufen in Testfarben, Konstantenpuffer. `--frames N --screenshot datei.bmp --debug`.
- **Ergebnis:** läuft auf der RX 9060 XT, 120 Bilder, Screenshot korrekt (Tiefe, Blending, Mips sichtbar) → [[Messungen/rhitest-2026-12-04.png]]. Gebaut ohne Fehler/Warnungen.
- Nebenbefund: Im 32-Bit-Prozess meldet DXGI nur **3072 MB** Grafikspeicher statt 16 GB (32-Bit-Zahlen) — ein weiterer Grund für [[Plan/64-Bit]].

### 2026-12-04 (später) — Bildvergleich, MSAA, Fenstergröße, Vollbild
- **`imagediff.exe`**: vergleicht zwei Bilder (BMP), zählt abweichende Pixel, PSNR, schreibt Diff-Bild (rot = Abweichung). Exit 0 = gleich, 1 = verschieden. Grundlage für jeden späteren Alt-gegen-Neu-Vergleich.
- **MSAA** (Kantenglättung, Ziel mit Resolve): 4x weicht nur an Kanten ab (0,136 % der Pixel) ✔
- **Fenstergröße ändern** während des Laufs: Bild danach **pixelgleich** ✔
- **Vollbild = randloses Vollbild** (Fenster deckt den Monitor ab, Flip-Modell). Exklusives Vollbild scheiterte (`0x887A0022`, verlangt Vordergrund) und ist beim Flip-Modell ohnehin nicht nötig: Windows schaltet automatisch auf direkte Ausgabe, gleiche Latenz, Alt+Tab sofort, Tearing (FPS ohne Limit) bleibt möglich. Hin- und Zurückschalten: Bild **pixelgleich** ✔
- **Automatischer Test:** Referenzbild `Core/Tools/RHITest/reference/rhitest_base.bmp`, Skript `RunImageTest.cmake`, CTest-Tests `rhi_base`, `rhi_msaa4`, `rhi_resize`, `rhi_fullscreen` (mit `RTS_BUILD_OPTION_TESTS=ON`). Alle 4 bestehen; Gegenprobe (absichtlich falsche Toleranz) schlägt korrekt fehl.
- **Materialsystem analysiert** → Entwurf in [[Plan/Materialsystem]] (mit den Eigenheiten des Originals, die exakt nachgebaut werden müssen).

**Offen:** GPU-Zeitmessung.

### 2026-12-04 (abends) — Etappe 3 begonnen: Materialsystem, pixelgleich mit dem Original
- Neue Bibliothek `core_render`: alte Materialbeschreibung (ShaderBits) → D3D11-Zustände + `Material.hlsl` (Texturstufen, Alpha-Test, Nebel, Glanzlicht). Details: [[Plan/Materialsystem]].
- `materialtest.exe` zeichnet alle Materialmodi mit **echtem Direct3D 8** und mit dem **neuen System** → **0 Pixel Unterschied**. Gegenprobe schlägt korrekt an. Läuft als automatischer Test.
- **Nächstes:** Licht im Vertex-Shader (Ambient + 4 Lichter wie `Set_Light_Environment`), dann Texture-Mapper inkl. Bump-Env — jeweils wieder mit D3D8-Vergleich.

### 2026-12-04 (nachts) — Licht + Texturkoordinaten fertig, Andockpunkt gefunden
- **Licht** (alle D3D-Lichtarten, Farbquellen, Glanz) und **Texturkoordinaten/Mapper/Bump** umgesetzt → Details [[Plan/Materialsystem]]. D3D8-Vergleich: Licht 5 Pixel, Texturkoordinaten 1 Pixel um je 1/255 verschieden. Insgesamt 7 automatische Bildtests.
- **TheSuperHackers bauen die Schnittstelle `Renderer`** („genau ein Backend wird gelinkt“). Unser D3D11-Teil wird dieses Backend → [[Entscheidungen]].
- **Nächstes:** `D3D11Backend.cpp` hinter `Renderer`: Gerät/Swapchain, Puffer (statisch/dynamisch), Texturen (alle WW3D-Formate), Zeichenaufrufe mit Material, Licht, Mapper → erste Modelle im echten Spiel über D3D11.

### 2026-12-04 (später nachts) — Vertex-Formate fertig, Vergleichs-Starter
- Alle Vertex-Formate des Spiels laufen über den neuen Weg, D3D8-Pixelraster wird im D3D11-Shader nachgebildet, Entfernungs-Nebel → Details [[Plan/Materialsystem]]. **8 automatische Bildtests, alle bestanden.**
- **Zum Selbst-Ansehen:** Desktop-Verknüpfung **„DX11-Vergleich“** (Skript `C:\Users\tanki\ZH-Engine-Test\DX11-Vergleich.ps1`) zeichnet alle Testszenen mit echtem DirectX 8 und mit DirectX 11 und öffnet eine Seite mit beiden Bildern + Unterschiedsbild nebeneinander.
- **Im Spiel selbst ist DX11 noch nicht zu sehen.** Grund: Das Spiel ruft D3D8 noch an ~2.000 Stellen direkt auf (nicht nur über TSHs `Renderer`). Ein Bild kann nicht halb D3D8, halb D3D11 sein.
- **Nächstes:** Texturformate (alle WW3D-Formate inkl. DXT, A8L8, L8, A4R4G4B4, P8 …) mit D3D8-Vergleich, danach Puffer-Klassen (statisch/dynamisch, Sperren) → dann die erste Etappe im echten Spiel.

### 2026-12-04 (Nacht, weiter) — Texturformate fertig
- Alle 24 Texturformate des Spiels laufen über den neuen Weg (unverändert, mit gesetzten X-Bits, umgewandelt oder als Bump-Format), dazu Ersatzwege für ältere Treiber und DXT-Sondergrößen → Details [[Plan/Materialsystem]].
- Befund: D3D8 liefert bei V8U8-Bump-Maps Blau = 1 → nachgebaut.
- **9 automatische Bildtests, alle bestanden**; der Vergleichs-Starter zeigt die neue Szene mit.
- **Nächstes:** Textur- und Puffer-Klassen (Mip-Ketten, Sperren/Schreiben/Zurücklesen, statische und dynamische Puffer) → dann Andocken ans Spiel.

### 2026-12-04 (Nacht, später) — Textur- und Puffer-Klassen fertig
- `TextureResource` (Mip-Ketten, Sperren von Stufen/Rechtecken, Zurücklesen, Render-Targets) und `BufferResource` (statisch, dynamischer Ringpuffer mit DISCARD/NOOVERWRITE) verhalten sich wie D3D8 → Details [[Plan/Materialsystem]].
- Neue Szene `resources` pixelgleich mit D3D8, 10 Selbstprüfungen OK, **10 automatische Bildtests bestanden**.
- **Nächstes:** Andocken ans Spiel. Erst ein Gerüst `D3D11Backend` hinter `Renderer`, dann die DX8Wrapper-Teile (Gerät, Zustände, Texturen, Puffer, Zeichnen) der Reihe nach auf die neuen Klassen umstellen.

### 2026-12-04 (Nacht, noch später) — Andocken ans Spiel beginnt: Messwerkzeug + Umbauweg
- **Ziel bleibt: das ganze Spiel läuft auf DirectX 11** (Menüs, Gefechte, Multiplayer, Kampagne). Replays dienen nur als **Messwerkzeug**.
- **Bildaufnahme im Spiel:** `-captureFrames 300,900,1800 -captureDir <Ordner>` speichert das Bild bei diesen Spiel-Frames und beendet das Spiel. Für gleiche Bilder bei jedem Lauf werden dabei Replay-Kamera, Uhrzeit/FPS/Latenz-Anzeige und die echte Maus abgeschaltet. **Zwei Läufe = 0 Pixel Unterschied.**
- **`scripts/renderer/frame-compare.ps1`:** spielt ein Replay mit zwei Programmversionen ab und vergleicht alle Bilder (imagediff).
- **`scripts/renderer/count-d3d8.py`:** zählt die Stellen, die DX8 noch direkt ansprechen (am DX8Wrapper/Renderer vorbei). Stand: **675 → 670 Zeilen in 30 Dateien.** Größte Brocken: Wasser, Gelände-Shader (W3DShaderManager, eigene DX8-Shaderprogramme .pso/.vso → in HLSL neu), Schatten, Textur-Klassen.
- **Umbauweg (entschieden):** Jede direkte DX8-Stelle wird auf den Renderer/DX8Wrapper umgestellt, **während das Spiel noch auf DX8 läuft**, und per Replay-Vergleich geprüft (muss pixelgleich bleiben). Bei 0 Stellen kann der Renderer dahinter komplett auf DX11 umgeschaltet werden. Die DX8Wrapper-Zustände (Render-States, Texturstufen, Licht, Transformationen) werden dann in D3D11 vom Material-System übersetzt.
- **Erster Umbau:** Geräte-Zustand (`Renderer::Get_Device_State`, statt `TestCooperativeLevel` direkt) an 5 Stellen → Replay-Vergleich an 5 Zeitpunkten **pixelgleich** ✔
- **Nächstes:** die übrigen Stellen datei-weise, kleine zuerst; Textur-/Surface-Klassen; dann Gelände, Wasser, Schatten.


### 2026-12-04 (Umbau-Runde 2) — Gelände-/Baum-Atlas, Mauszeiger, Bildschirm-Quads
- **Gesammelte Umbauten, ein Vergleich pro Runde** (etwa 2 Minuten, 7 Zeitpunkte von Frame 300 bis 9000). Das Spiel muss also nicht für jede Stelle einzeln neu gestartet werden.
- **Umgestellt:**
  - `TerrainTex` und `W3DTreeBuffer` sperren ihre Atlas-Texturen jetzt über `SurfaceClass`.
  - Neu in `TextureClass`: `Generate_Mip_Levels_From_Top`, `Set_Texture_LOD` und `Share_Image_Of`.
  - Hardware-Mauszeiger über `Renderer::Show_Device_Cursor`, `Set_Device_Cursor_Image` und `Set_Device_Cursor_Position`. Für DX11 kommt das später als Windows-Cursor.
  - Das Spielerfarben-Quad in `W3DScene` läuft über `Renderer::Draw_User_Primitives`.
  - Das Texturlog in `assetmgr` braucht kein D3D8 mehr.
  - Toter Code entfernt: `PRE_TRANSFORM_VERTEX` und eine alte TerrainTex-Version.
- **Ergebnis:** alle 7 Bilder sind pixelgleich mit dem unveränderten Build ✔
- **Zähler:** **659 → 624 Zeilen in 25 Dateien** (Engine-Commit `20d409fcf`).
- **Beobachtung:** Ein Lauf hatte bei Frame 7200 und 9000 andere Rauchwolken, die Wiederholung war dann gleich. Zwei Läufe der Basis-Exe untereinander sind gleich. Vermutung: Rauchpartikel hängen beim allerersten Start einer neuen Exe (kalter Datei-Cache) an der echten Zeit. Wenn das wieder auftritt, die Partikel-Zeitbasis bei der Aufnahme festnageln.
- **Rest, der größte zuerst:**
  - Wasser 138
  - W3DShaderManager 128 (die .pso/.vso-Shader müssen als HLSL neu geschrieben werden)
  - Schatten 156
  - Textur-/Surface-/Puffer-Klassen, also das eigentliche Backend, etwa 130
  - W3DSmudge, ProfilerFrameCapture, Schnee
- **Automatisiert:** `scripts/renderer/port-check.ps1` erledigt eine Runde in einem Aufruf: bauen, Bilder mit dem unveränderten Build vergleichen, Stellen zählen.
  - Die Ausgabe sind nur noch etwa 4 Zeilen.
  - Die Referenzbilder der Basis-Exe liegen einmalig in `%LOCALAPPDATA%\ZH-Engine\port-check\base`. Pro Runde startet das Spiel deshalb nur noch einmal (vorher zweimal).
  - Weicht ein Bild ab, wird es automatisch noch einmal aufgenommen. Nur eine Abweichung, die sich wiederholt, zählt (wegen des Rauch-Ausreißers).
- **Runde 3 (Smudge):**
  - Der Hardware-Test für den Bildverzerrungs-Effekt (Smudge) liest das Bild jetzt über `Renderer::Read_Render_Target_Rect`.
  - Seine Test-Quads zeichnet er über `Draw_User_Primitives`.
  - Ergebnis: MATCH, **624 → 611**.
  - `W3DProfilerFrameCapture` wird nur mit `PROFILER_ENABLED` gebaut. Es kommt später zusammen mit den Shader-Klassen dran.
- **Runde 4 (Ressourcen-Zugriffe):**
  - **Zähler verschärft:** Er zählt jetzt auch, wenn Code sich den DX8-Zeiger aus einer Textur, Surface oder einem Puffer holt (`Peek_D3D_*`, `Get_DX8_*_Buffer`, `_Copy_DX8_Rects`). Diese Stellen hatte er bisher übersehen.
  - **Getrennte Zählung:** Die Ressourcen-Klassen (Textur, Surface, Vertex-/Indexpuffer, Texturlader, DDS) werden jetzt getrennt gezählt. Sie werden nicht umgebaut, sondern bekommen in Phase 2 eine eigene DX11-Version auf `TextureResource` und `BufferResource`. *(Überholt 2026-12-05: stattdessen Renderer-Handles, siehe Eintrag „Ressourcen-Klassen hinter die Renderer-Naht“.)*
  - **Neu:** `SurfaceClass::Copy_Whole`, `TextureClass::Has_Image` und `Get_Level_Count`. Damit greifen Bildschirmfoto, Bildaufnahme, Texturatlas, Schrift und Assetmanager nicht mehr selbst auf DX8 zu.
  - **Ergebnis:** MATCH. **Spielcode: 486 Zeilen in 12 Dateien**, dazu 190 Zeilen in den Ressourcen-Klassen.
  - **Rest im Spielcode:**
    - Wasser 140
    - Shader-Manager 129
    - Schatten 158
    - Profiler 17
    - Baum-Shaderkonstanten 14
    - Schnee 8
- **Runde 5 (Schatten):**
  - **Umbau:** Die volumetrischen Schatten und die Decal-Schatten benutzen jetzt Engine-Puffer (`DX8VertexBufferClass` / `DX8IndexBufferClass`). Neu dafür: `Lock_Vertices` / `Lock_Indices` mit DISCARD/NOOVERWRITE, also genau das Verhalten, das `BufferResource` in DX11 schon hat.
  - Binden, Weltmatrix und Zeichnen laufen über den `Renderer`, die Zustände über `DX8Wrapper::Set_DX8_*`.
  - Der Decal-Indexring ist von 65536 auf 65532 verkleinert, weil Puffer höchstens 65535 Indizes fassen. Es wird trotzdem beim selben Feld geleert, weil die Zähler in Sechserschritten wachsen.
  - **Messfehler gefunden:** In allen bisherigen Vergleichen lief das Spiel auf Detailstufe **Low**: ohne Schatten, Wolkenschatten und Hitzeflimmern. Die `Options.ini` dieses PCs sagt „Custom“, das Spiel landete trotzdem auf Low. Die Ursache ist noch offen, siehe [[Offene-Fragen]].
    - **Lösung:** Im Aufnahme-Modus läuft das Spiel jetzt immer auf **Very High**, egal was die Optionen sagen.
    - Jede Aufnahme schreibt zusätzlich eine `capture_info.txt` mit Stencil, Schatten-Einstellungen und Detailstufe.
    - Die Basis-Exe wurde neu gebaut: Commit `0e728c77d` plus derselbe Aufnahme-Code.
  - **Ergebnis bei Very High:** 7 Frames MATCH, Schatten sind sichtbar. Weil die Basis vor allen Umbauten liegt, sind damit auch die Runden 1–4 mit allen Effekten nachgeprüft.
  - **Zähler:** **486 → 328 Zeilen** Spielcode (Engine `238406184`).
  - **Noch offen bei den Schatten:** der Render-Target-Teil der projizierten Schatten. Er wird über den Shader-Manager mit umgestellt.
- **Runde 6 (Aufnahme folgt der Kamera):**
  - Die Aufnahme hatte die Replay-Kamera aus, deshalb blieb das Bild immer am Startpunkt. Wasser, Schnee und Flugzeuge kamen nie ins Bild.
  - **Feste Uhr:** Mit `-captureFrames` zeichnet der FramePacer genau einen Spiel-Frame pro Bild (`1/30 s`). Dadurch ist die Replay-Kamera wiederholbar, und sie ist jetzt an.
  - **Spieler auswählen:** Das Spiel folgt der aufgenommenen Kamera nur, wenn man im Beobachter-Menü den Spieler angeklickt hat (`onSetReplayCamera`). Die Aufnahme wählt diesen Spieler beim ersten Kamera-Eintrag jetzt selbst aus, genau wie ein Klick.
  - Neues Mess-Replay **`messung-wasser.rep`** (Wasser, Schnee, Bäume, F-22, Hubschrauber). Das Wasser ist ab etwa Frame 2400 (1:20) im Bild.
  - Das Spielfenster lässt sich nicht minimiert starten, das Spiel holt sich sein Fenster selbst.
- **Runde 7 (Wasser):**
  - **Neu im Renderer:**
    - Pixel-Shader: `Create_Pixel_Shader(name, d3d8_code)`, `Release_`, `Set_`, `Set_Pixel_Shader_Constant`. Der Name sagt, welchen HLSL-Shader DX11 später nimmt: `WaterRiver`, `WaterTrapezoid`, `WaterReflection`.
    - Vertex-Shader: `Release_`, `Set_Vertex_Shader`, `Set_Vertex_Shader_Constant`.
    - `Bind_Texture` für Texturstufen, die ein Pixel-Shader liest.
    - Die Konstanten werden immer geschrieben, weil der Shader-Manager sie noch direkt aufs Gerät schreibt. Ein „schon gesetzt“-Test könnte sonst falsch überspringen.
  - **Umgestellt:**
    - Alle Wassertypen: Flüsse, Wasserflächen, Meer (Typ 2), 3D-Gitter (Typ 3).
    - Uferwellen (`W3DWaterTracks`).
    - Meer und Gitter benutzen jetzt `DX8VertexBufferClass`/`DX8IndexBufferClass`, die Bump-Texturen sind `TextureClass`.
  - **Ergebnis:**
    - Typ 0 (das Wasser im Spiel), 8 Frames: MATCH.
    - Typ 2 über eine Test-`GameData.ini` mit `WaterType = 2` im Testordner, danach wieder gelöscht, 5 Frames: MATCH.
    - Typ 3 ist gebaut, aber nicht im Bild geprüft. Er wird nur eingeschaltet, wenn ein Karten-Skript das verlangt (`enableWaterGrid`), und das kommt in keinem Mess-Replay vor.
  - **Typ 2 war nicht wiederholbar:** Der Himmel, der sich im Meer spiegelt, lief nach `timeGetTime`. Er läuft jetzt mit `TheFramePacer->getUpdateTime()`. Im Spiel ist das gleich, bei der Aufnahme fest.
    - Die Basis-Exe hat jetzt `capture.patch` plus `sky.patch`. Beide liegen in `%LOCALAPPDATA%\ZH-Engine\port-check\`.
  - **Typ 2 ist in Zero Hour von EA stillgelegt:** Die Wellen-Texturen werden nicht geladen (`#if 0`). Das Meer liegt dann als milchige Fläche über der ganzen Karte. Für ein „Meer mit Spiegelung“ im Grafikmenü (Etappe 7) müsste man es richtig neu bauen.
  - **Fehler behoben:** `m_pBumpTexture2` wurde nie mit null vorbelegt.
  - **Zähler:** **328 → 179 Zeilen** Spielcode, Wasser ist 0 (Engine `61e2c7cd7`).
  - **Rest:**
    - Shader-Manager 129 (`.pso`/`.vso` und Shader-Laden)
    - Profiler 17
    - Baum-Shaderkonstanten 14
    - Schnee 8
    - und ein paar kleine
  - **Für Phase 2 (DX11):** Die Pixel- und Vertex-Shader des Wassers brauchen HLSL-Gegenstücke mit diesen Namen. Die Wasser-Shader lesen Texturkoordinaten, die im Fixed-Function-Teil erzeugt werden (Kameraraum, Texturmatrix Stufe 2). Das muss der DX11-Vertex-Shader dann mitliefern.
- **Runde 8 (Shader-Manager, Teil 1):**
  - Texturen laufen jetzt über `Renderer::Bind_Texture`, Pixel-Shader über `Set_/Release_Pixel_Shader`, Konstanten über `Set_Pixel_Shader_Constant`. Das waren 78 Stellen.
  - Ergebnis: `messung-wasser.rep`, 8 Frames MATCH. **Zähler 179 → 101** (Engine `git log` auf `dx11`).
  - **Nächste Sitzung, hier weitermachen (Shader-Manager, Teil 2):**
    - Render-Target-Teil der Bildschirmfilter: `GetRenderTarget`/`SetRenderTarget`/`GetDepthStencilSurface`/`CreateTexture`, die `tex`-Variablen bei `SetTexture(0,tex)`.
    - Shader-Datei-Vertex-Shader (`SetVertexShader` mit eigenem Shader, falls noch übrig).
    - Danach Profiler (17).
    - Prüfen: `port-check.ps1 -Replay messung-wasser.rep -Frames 600,1200,1800,2400,3000,3600,4200,4800 -CacheDir %LOCALAPPDATA%\ZH-Engine\port-check-wasser`
- **Runde 9 (Shader-Manager, Teil 1b):** Die 8 Bildschirm-Quads laufen über `Draw_User_Primitives`, dazu 4 einzelne Zustände über den Wrapper. 8 Frames MATCH, **Zähler 101 → 77**.
- **Runde 10 (Bäume):** Wackel-Vertex-Shader, Konstanten und Texturstufen der Bäume laufen über Renderer und Wrapper. 8 Frames MATCH, **Zähler 77 → 63**.
- **Runde 11 (Schnee):**
  - Neu: `DX8VertexBufferClass::USAGE_POINTS` und `Renderer::Draw_Points`, also Punkte ohne Indexpuffer.
  - Die Punkt-Sprites des fallenden Schnees benutzen jetzt einen Engine-Puffer.
  - 8 Frames MATCH, **Zähler 63 → 56**.
  - **Offen:** Ob in `messung-wasser.rep` überhaupt Schnee fällt, ist nicht bestätigt (`SnowEnabled` wird pro Karte gesetzt). Bei Gelegenheit ein Replay auf einer Karte mit Schneefall prüfen.
- **Runde 12 (Shader-Dateien):** `LoadAndCreateD3DShader` erzeugt Pixel- und Vertex-Shader über den Renderer (neu: `Create_Vertex_Shader`). Der Dateiname ist der Name, über den DX11 das HLSL-Gegenstück findet (z. B. `shaders\monochrome.pso`). 8 Frames MATCH, **Zähler 56 → 54**.
- **Runde 13 (Bildschirm-Kopie, Shader-Manager fertig):**
  - Neu im Renderer: `Create_Screen_Copy`, `Start_/Stop_Rendering_To_Screen_Copy`, `Release_Screen_Copy` (Render-Textur so groß wie der Backbuffer, für Bildschirmfilter und Smudge) und `Get_Adapter_Info` (Hersteller/Treiber für die Chipsatz-Erkennung).
  - Der Shader-Manager hält keine DX8-Surfaces mehr, `endRenderToTexture`/`getRenderTexture` liefern `TextureClass`. Shader-Manager, Smudge und Schnee sind jetzt 0.
  - **Zähler 54 → 17** (nur noch der Profiler). Engine `973a933b6`.
  - **Messfalle:** Das Mess-Replay läuft diesen Weg gar nicht. Der Standardfilter zeichnet seit einem TSH-Fix nicht mehr in eine Textur, und mit `AntiAliasing = 8` (Options.ini dieses PCs) legt das Spiel die Render-Textur überhaupt nicht an – dann sind Schwarz-Weiß, Bewegungsunschärfe und Überblenden ganz aus.
  - **Deshalb eigener Filtertest:** `%LOCALAPPDATA%\ZH-Engine\port-check\filter-test.patch` erzwingt im Aufnahme-Modus einen Filter über `ZH_TEST_FILTER` / `ZH_TEST_FILTER_MODE` (1/1 = Schwarz-Weiß; `setFadeParameters(1,1)` ist nötig, sonst ist die Filterstärke 0) und schreibt den Filterzustand in `capture_info.txt`. Ablauf: Options.ini sichern, `AntiAliasing = 0`, Vorgänger-Commit + Patch als `generalszh-base-filter.exe` bauen, aktuellen Stand + Patch mit `port-check.ps1 -BaseExe generalszh-base-filter.exe` vergleichen, alles zurückstellen.
  - Ergebnis: 3D-Ansicht schwarz-weiß, Oberfläche farbig (richtig so, der Filter gilt nur der 3D-Ansicht), 4 Frames MATCH. Normaler Lauf mit MSAA 8: 8 Frames MATCH.
  - **Für Phase 2:** Mit MSAA gibt es keine Filter. In DX11 kann man das MSAA-Bild per `ResolveSubresource` in die Kopie auflösen – dann gehen Filter auch mit Kantenglättung.
  - **Nächstes:** Profiler (17, nur mit `PROFILER_ENABLED` gebaut), danach die Ressourcen-Klassen (190) als DX11-Version auf `TextureResource`/`BufferResource`.

### 2026-12-05 — Phase 2 beginnt: Zähl-Lauf der Zeichenzustände
- Der Spielcode spricht DX8 nicht mehr direkt an (Profiler ausgenommen). Ab jetzt geht es darum, **was hinter dem DX8Wrapper in DX11 passieren muss**.
- Neues Protokoll `ZH_DRAWSTATE_LOG` und Skript `draw-states.ps1`: **96 Zustandskombinationen** in beiden Mess-Replays und im Hauptmenü. Ergebnis, Lücken und nächster Schritt stehen in [[Plan/Zeichenzustaende]].
- Bestätigt: In `messung-wasser.rep` fällt **kein Schnee** (keine Punkt-Zeichenaufrufe). Runde 11 (Schnee) ist damit im Bild noch ungeprüft.
- Bild unverändert (3 Frames MATCH). Engine `db6000db4`.

### 2026-12-05 (später) — Übersetzer DX8-Zustand → DX11 steht, pixelgleich
- `Render/FixedFunction` übersetzt den rohen D3D8-Zustand (Render-States, Texturstufen, Texturmatrizen, Licht-Schalter) in DX11-Pipeline-Zustand, Shader-Konstanten und Sampler. `Material.hlsl` kann jetzt alle Texturstufen-Operationen und hat eine FLAT-Variante.
- Neue Prüfszene `materialtest --scene drawstates`: 58 Kacheln mit den geloggten Kombinationen, **0 abweichende Pixel** gegen echtes D3D8. 11/11 gpu-Tests grün, die alten Szenen unverändert.
- Gemessenes D3D8-Verhalten (Stufen ohne Textur, ALPHAOP DISABLE, ZBIAS = 2 Einheiten + 0,15 × Steigung) steht in [[Plan/Zeichenzustaende]]. MIN/MAG-Falle in [[Technik-Fallen]].
- Das Spiel läuft weiter über DX8; der Übersetzer ist noch nicht angeschlossen. Bild unverändert.
- **Kampagne vorerst zurückgestellt** (spielt kaum jemand). Ziel „ganzes Spiel auf DX11“ bleibt, sie kommt aber zuletzt.
- Engine `7e1d199d5`. Nächstes: die eigenen Shader des Spiels (`terrainnoise2`, `roadnoise2`, `WaterTrapezoid`, `Trees.vso`) als HLSL.

### 2026-12-05 (Nacht) — Übersetzer für die Spiel-Shader steht (noch ohne Bildvergleich)
- Neu `Render/LegacyShader`: übersetzt D3D8-Shader-Bytecode (ps.1.0–1.3, vs.1.1) beim Laden in HLSL. `Create_Pixel_Shader`/`Create_Vertex_Shader` bekommen den Bytecode schon heute, also laufen auch Mod-Shader. Konstanten in cbuffer b4. Alpha-Test und Nebel hängen wie bei D3D8 hinter dem Shader. Es gibt eine FLAT-Variante. Der Vertex-Shader nimmt sein Eingabe-Layout aus der D3DVSD-Deklaration. Kompiliert wird mit `rhi::compileHlsl` (D3DCompile).
- `scripts/renderer/assemble-shaders.py`: Assembler für die Shader-Quellen. Alle **18 ausgelieferten Shader** aus shaders.big/ShadersZH.big kommen **tokengleich** heraus. Dazu kommen die Wasser-Shader aus `W3DWater.cpp` und 6 Test-Shader; alles landet in `MaterialTest/GameShaders.h`.
- `materialtest --translate-shaders`: alle 27 Shader übersetzen und kompilieren. Material.hlsl hat jetzt uv2/uv3 (4 Texturstufen). 11/11 gpu-Tests grün.
- Engine `a0542ad28`.
- **Nächstes: Szene `shaders`** (Pixelvergleich gegen D3D8).
  - DrawItem bekommt pixelShader, vertexShader, declaration, vsStride, texture2 und texture3.
  - D3D8-Seite: CreatePixelShader/CreateVertexShader mit Konstanten und 4 Stufen.
  - DX11-Seite: über LegacyShader.
  - Kacheln: alle Spiel-Shader plus die Test-Shader. Trees/wave/MotionBlur-VS bekommen die WVP transponiert in c4/c2. Dazu Alpha-Test, Nebel und FLAT.
- **Offen:**
  - Begrenzt ps.1.x Zwischenwerte auf einen Bereich? Mit `range.pso`/`range4.pso` messen und `MaxPixelShaderValue` aus den D3D8-Caps ausgeben.
  - Mit welchem Wert starten oD0 und oFog, wenn ein Vertex-Shader sie nicht schreibt?

### 2026-12-05 (Nacht, weiter) — Spiel-Shader pixelgleich mit D3D8
- Neue Szene `materialtest --scene shaders`: alle Spiel-Shader, als Pixel- und als Vertex-Shader, gegen echtes D3D8. Abweichung höchstens 1 Farbstufe, nur bei `texbem`, sonst 0. 12/12 gpu-Tests grün, die alten Szenen unverändert.
- Gemessene D3D8-Eigenheiten stehen in [[Plan/Zeichenzustaende]] unter „Spiel-Shader“: texbem-Matrix transponiert, oFog-Startwert 0, texcoord-Komponenten, kein Begrenzen der Zwischenwerte.
- Beide offenen Fragen vom letzten Eintrag sind damit geklärt.
- Engine `bf5a5eaae`. **Nächstes:** der DX11-Hintergrund des DX8Wrapper (Zustände sammeln → Übersetzer → zeichnen).

### 2026-12-05 (Nacht, weiter) — FixedFunctionRenderer als Andockstelle
- Den DX11-Zeichenweg aus `materialtest` als `Render/FixedFunctionRenderer` in die Render-Bibliothek gezogen. Zwischenspeicher für Pipelines, Sampler und Shader sind eingebaut. Prüfszenen unverändert, 12/12 gpu-Tests grün.
- Den Plan für den DX8Wrapper unter DX11 (Ressourcen-Klassen → Build-Schalter → Gerät → Replay-Vergleich) steht in [[Plan/Zeichenzustaende]].
- Engine `dfc6a2111`.

### 2026-12-05 (Nacht, weiter) — Ressourcen-Klassen hinter die Renderer-Naht
- **Entscheidung (ersetzt „eigene DX11-Version der Ressourcen-Klassen“ von oben):** Die Klassen (`VertexBufferClass`, `IndexBufferClass`, `SurfaceClass`, später Texturen) behalten ihre Logik in **einer** Fassung. Nur die GPU-Aufrufe gehen über undurchsichtige `Renderer`-Handles (`RenderBuffer`, `RenderSurface`). Das DX8-Backend setzt sie mit D3D8 um (Handle = D3D8-Zeiger), das spätere DX11-Backend mit `BufferResource`/`TextureResource`.
- **Puffer:** `Create_Vertex_Buffer`/`Create_Index_Buffer`, `Lock_Buffer`, `Unlock_Buffer`, `Release_Buffer`, `Discard_Managed_Resources`. Replay 7 Frames MATCH. **Zähler (Ressourcen) 190 → 170.** Engine `cae7fffb5`.
- **Surfaces:** `Create_Surface(_From_File)`, `Add_Ref/Release_Surface`, `Get_Surface_Description`, `Lock/Unlock_Surface`, `Copy_Surface_Rects`, `Load_Surface` (D3DX-Laden mit Filter None/Triangle). `RenderRect`/`RenderPoint` haben das Layout von RECT/POINT. Restliche D3D8-Nutzer casten `Peek_Render_Surface()` zurück. Replay MATCH. **Zähler 170 → 145.** Engine `cc715ebe1`.
- **Texturen:** `TextureClass`, `ZTextureClass`, Cube, Volume, Textur-Tracker (`dx8texman.h`), Textur-Lader, `MissingTexture` und `ddsfile` laufen über `RenderTexture`-Handles: `Create_Texture` (+ `_From_Surface`, `Create_Depth/Cube/Volume_Texture`), `Add_Ref/Release_Texture`, `Get_Texture_Level_Count`, `Get_Texture_Level_Description` (Breite, Höhe, Tiefe, Format, Tiefenformat, Größe), `Get_Texture_Surface`, `Lock/Unlock_Texture_Level` (2D, Würfelseite, Volumen), `Update_Texture`, `Generate_Mip_Levels`, `Set_Texture_LOD`, `Get/Set_Texture_Priority`, `Bind_Texture_Handle`. Die Größengrenzen der Karte kommen aus `Get_Texture_Limits` statt aus `D3DCAPS8`. Tote `#if 0`-Würfelkonstruktoren entfernt. Replay MATCH, Gesamtbau inkl. Generals und Tools grün. **Zähler Ressourcen 145 → 0.** Engine `2f05e7cd2`.
  - Auch die Aufrufe, die der Zähler nicht sieht (`GetDesc`, `GetLevelDesc`, `SetLOD`, `D3DXFilterTexture`, `D3DCAPS8`), sind raus. In den Ressourcen-Klassen bleiben nur D3D8-**Daten**: FVF-Konstanten (übersetzt `VertexFormat`), `D3DLOCK_*`-Flags und das FourCC-Format im DDS-Kopf.
  - **Bewusste Änderung:** `TextureClass(Handle)` hat früher eine Referenz auf Ebene 0 nie freigegeben. Dadurch blieb die Bildschirmkopie (`Create_Screen_Copy`, Default-Pool) nach `Release_Screen_Copy` im Grafikspeicher. Jetzt wird sie freigegeben. Kein Einfluss aufs Bild.
- **Stand:** Spielcode und Ressourcen-Klassen sprechen D3D8 nur noch über den Renderer an (außer Profiler, 17 Zeilen, nur mit `PROFILER_ENABLED`). D3D8 steckt jetzt nur noch in `dx8wrapper`, `DX8Backend`, `dx8caps` und `drawstatelog`.
- ~~**Nächstes:** das DX11-Backend. Erst die Handles (`RenderBuffer`, `RenderSurface`, `RenderTexture`) auf `BufferResource`/`TextureResource`, dann der Build-Schalter, dann Zeichnen über `FixedFunctionRenderer`. *(Teil 1 erledigt, s. unten)*~~

### 2026-12-05 (Tag) — SurfaceOps: D3DX 8 auf der CPU, bytegleich
- **Warum:** Unter DX11 gibt es kein D3DX. Das Spiel braucht aber `D3DXLoadSurfaceFromSurface` (Formatwandlung, DXT-Dekodierung, Skalieren mit Box-/Dreiecksfilter; `SurfaceClass::Copy`, `Stretch_Copy`, Textur aus Surface) und `D3DXFilterTexture` mit Box-Filter (Gelände- und Baum-Atlas). Neu in der Render-Bibliothek: `Render/SurfaceOps.h` mit `loadSurface` und `filterMipChain` auf Speicherbildern im D3D8-Format.
- **Prüfwerkzeug `surfaceopstest`** (ctest-Label `rhi;gpu`) vergleicht jede Operation Byte für Byte mit echtem D3DX 8. Es startet nicht das Spiel. Optionen: `-v` (Abweichungen zeigen), `-f NAME`, `-probe`, `-probefilter`. **Ergebnis: 341 Fälle, 317 gleich.** Die 24 übrigen sind alle DXT2/DXT4-Quellen (vormultipliziertes Alpha). Die nutzt das Spiel vermutlich nicht.
- **Gemessene D3DX-8-Regeln** (durch Messen bestätigt, mehrere naheliegende Annahmen waren falsch):
  - **Kanal lesen:** `float(v) * (1.0f/float(max))`. Nicht mit Bit-Replikation.
  - **Kanal schreiben:** `floor(double(f)*max + 0.5)`. Das Produkt wird **nicht** auf float gerundet.
  - **Ungenutzte Bits beim Schreiben:**
    - In X-Formaten werden sie als 0 geschrieben.
    - Gleiches Format bei gleicher Größe ist eine reine Bytekopie. Dabei bleiben die ungenutzten Bits erhalten.
  - **DXT-Farbblock:**
    - Alle DXT1–5 werden wie DXT1 dekodiert. Bei `c0 <= c1` gilt also der 3-Farb-Modus, der vierte Eintrag ist Schwarz.
    - Die Zwischenfarben entstehen als float `x + (y-x)*t` mit t = 1/3, 2/3 oder 0,5. **Keine** Zwischenrundung auf 8 Bit.
  - **DXT-Alpha:**
    - DXT3: `v*(1/15)`.
    - DXT5: `a0 + (a1-a0)*(i/7 bzw. i/5)`.
  - **Luminanz schreiben:** Gewichte 0,2125 / 0,7154 / 0,0721.
  - **Box 2:1 im gleichen Format** (auch bei `D3DXFilterTexture`):
    - Gerechnet wird ganzzahlig je Kanal in seiner eigenen Bittiefe: `(a+b+c+d+2)>>2`.
    - Bei X8R8G8B8 wird das X-Byte **mitgemittelt**. Bei X1/X4 kommen die ungenutzten Bits als 0 heraus.
    - Das gilt **nur, wenn beide Richtungen halbiert werden**. Mip-Ebenen mit 1 Texel Höhe oder Breite laufen auch bei D3DX über den float-Weg (Dekodieren, Mitteln, Kodieren). Dort wird X = 0 geschrieben.
  - **Dreiecksfilter 2:1:**
    - Trennbare Gewichte `1,7,7,1 /16` (nicht 1-3-3-1), als float-Produkte.
    - Am Rand des Quellrechtecks wird umgebrochen (Wrap).
    - Die 16 Produkte werden in Speicherreihenfolge der Quelle aufsummiert (Zeile, dann Spalte).
    - Summiert wird in float, kodiert mit dem double-Weg von oben.
- Engine `9f7c47454`.

### 2026-12-05 (Tag, weiter) — DeviceResources: Texturen und Surfaces für das DX11-Backend
- **`Render/DeviceResources`** enthält die Objekte hinter `RenderTexture`/`RenderSurface` für das spätere DX11-Backend. Sie verhalten sich wie unter D3D8 und haben COM-artige Referenzzählung.
  - `render::Texture`:
    - Arten: 2D, Tiefe, Würfel, Volumen.
    - Pools: Default, Managed, Systemspeicher.
    - 2D-Texturen laufen über `TextureResource`. Systemspeicher-Texturen haben dabei nur die Speicherkopie und keine GPU-Textur.
    - Tiefentexturen sind reine GPU-Texturen und nicht sperrbar.
    - **Würfel- und Volumentexturen** gibt es vorerst nur im Speicher, ohne GPU-Gegenstück. Das Spiel legt sie über die Asset-Typen an, zeichnet aber keine.
  - `render::Surface`: entweder ein eigenes Bild (`CreateImageSurface`) oder eine Mip-Stufe einer 2D-Textur. Im zweiten Fall hält die Surface die Textur am Leben.
  - Operationen: `copySurfaceRects`, `loadSurfaceFromSurface`, `updateTexture`, `generateMipLevels`. Sie laufen über SurfaceOps.
- **Geprüft in `surfaceopstest`: 90 neue Fälle.** Dieselben Abläufe laufen einmal mit D3D8/D3DX und einmal mit DeviceResources auf einem D3D11-Gerät. Verglichen wird jede Stufe Byte für Byte. Zusätzlich wird die GPU-Textur zurückgelesen und mit der umgewandelten Speicherkopie verglichen, das prüft den Upload. Die Abläufe:
  - Stufenzahl und -größen wie bei `D3DXCreateTexture`, auch bei Größen, die keine Zweierpotenz sind;
  - Sperren ganzer Stufen und von Rechtecken, mit `D3DXFilterTexture` danach;
  - Textur aus einer Surface;
  - Laden auf eine Stufe mit Rechtecken, None- und Dreiecksfilter;
  - `CopyRects`.
  - **Ergebnis: 431 Fälle, 0 anders, 24 offen** (nur DXT2/DXT4). Alle 13 ctest-Fälle mit Label `rhi` sind grün.
- **Neue D3DX-Regel:** Bei gleichem DXT-Format, gleicher Größe und gleichem Blockraster kopiert D3DX die Blöcke unverändert.
- **Lücke, bewusst offen:** Bei DXT erzeugt `D3DXFilterTexture` die unteren Stufen mit seinem eigenen DXT-Kompressor neu. Den hat SurfaceOps nicht. Das Spiel macht Texturen aus Surfaces aber nur für umgefärbte bzw. farbverschobene Kopien (`W3DAssetManager`). Die verlangen 16- oder 32-Bit-Formate, also kein DXT. `generateMipLevels` liefert bei DXT `false`.
- **RHI:** `readTexture` legt die Staging-Textur jetzt mit der ganzen Mip-Kette an. Sonst scheitert das Zurücklesen von BC-Stufen unter 4×4.
- Engine `c5cc0d80e`.
- ~~**Nächstes:** `DX11Backend.cpp`~~ → überholt durch die Entscheidung unten (D3D8on11).

### 2026-12-05 (Nachmittag) — ÜBERHOLT (s. Abend, „Umplanung“): Entscheidung D3D8-Schnittstellen auf DX11 (`core_d3d8on11`)
- **Entscheidung (ersetzt „eigenes `DX11Backend.cpp`“ und „DX11-Fassung der ~70 Geräteaufrufe im Wrapper per Build-Schalter“):** Die DX11-exe bekommt eine **eigene Implementierung der D3D8-Schnittstellen auf DX11**. `DX8Wrapper`, das DX8-Backend des `Renderer`, `DX8Caps` und der ganze Renderer-Code bleiben **eine einzige Fassung**. Die DX11-exe unterscheidet sich von der DX8-exe nur darin, welche D3D8-Implementierung dahintersteht.
  - **Warum:**
    - Wrapper, Backend und Caps rufen zusammen nur etwa **75 D3D8-Methoden** auf und dazu 4 D3DX-Texturfunktionen. Gezählt wurde in `dx8wrapper.cpp/.h`, `DX8Backend.cpp`, `dx8caps.cpp` und `drawstatelog.cpp`.
    - Spielcode und Ressourcenklassen sprechen D3D8 schon nicht mehr direkt an (Zähler 0, außer dem Profiler).
    - Der Wrapper hält Zustände bereits zwischen, mit Puffern und Texturen als Handles. Diese Logik bleibt unverändert, und das ist gut für die Pixelgleichheit.
    - Keine `#ifdef`s im Wrapper.
  - **Fähigkeiten (Caps), Adapter und Bildschirmmodi** kommen weiter vom echten D3D8-Laufzeitsystem. Dort wird nur kein Gerät angelegt. So nimmt das Spiel dieselben Codepfade wie mit D3D8.
  - **D3DX:** Die Mathefunktionen bleiben aus `d3dx8.lib`. Die Texturfunktionen gibt es als `d3d8on11::createTexture`, `loadSurfaceFromSurface` und `filterTexture`. Wie sie in der DX11-exe an die Stelle von `D3DXCreateTexture` usw. treten, entscheidet sich beim Linken. Möglich sind gleichnamige Exporte oder eine kleine Umleitung an den 13 Aufrufstellen.
- **Stand, Engine `5e8aa3440`:**
  - Neue Bibliothek `Core/Libraries/Source/D3D8on11`.
  - Fertig sind die Ressourcen-Schnittstellen (`IDirect3DTexture8`, `CubeTexture8`, `VolumeTexture8`, `Surface8`, `VertexBuffer8`, `IndexBuffer8`) über DeviceResources und `BufferResource`. Mip-Surfaces sind bei jedem Aufruf dasselbe Objekt und teilen die Referenzzählung der Textur, wie in D3D8.
  - `IDirect3DDevice8` hat die Ressourcenmethoden, `CopyRects`, `UpdateTexture` und den kompletten D3D8-Zustand samt Grundwerten. Nur gültige Zustandsnummern werden angenommen.
  - Noch nicht da: Zeichnen, Present/Reset, Render-Targets, Mauszeiger, Gamma auf dem Bildschirm, `IDirect3D8`.
- **Geprüft:**
  - `surfaceopstest` enthält **31 Abläufe, einmal gegen die D3D8-Schnittstellen geschrieben**. Sie laufen auf echtem D3D8+D3DX und auf D3D8on11 und werden Byte für Byte verglichen: Stufen, Beschreibungen, Referenzzähler, Puffer und Grundzustand.
  - **Gesamt 462 Fälle, 0 anders, 24 offen** (DXT2/DXT4). Alle 13 ctest-Fälle mit Label `rhi` sind grün.
- **Gemessen:**
  - `D3DSURFACE_DESC::Size` rechnet mit Zeilen, die auf 4 Bytes aufgefüllt sind. Eine 1×1-Stufe in R5G6B5 hat also Size 4.
  - Das D3D8 von Windows 10 läuft intern über D3D9. Unbekannte Zustandsnummern (z. B. Stufenzustand 12) beantwortet es mit `0xBAADCAFE` statt mit einem Fehler. Ein paar seltene Zustände (`POINTSIZE_MIN`, `DEBUGMONITORTOKEN`, `POSITIONORDER`, `NORMALORDER`) lehnt es ab. Das Spiel fragt keinen davon ab.
- ~~**Nächstes:** 1. `IDirect3D8` und Gerät mit Swapchain …~~ → erledigt, s. unten.

### 2026-12-05 (Abend) — D3D8on11 Schritt 1: `IDirect3D8`, Bildpuffer, Present/Reset
- **Stand, Engine `0edfd732b`:**
  - `d3d8on11::create` hat dieselbe Signatur wie `Direct3DCreate8`. Adapter, Modi, Formatprüfungen und Caps reicht es an das echte `d3d8.dll` durch (per `LoadLibrary`, ohne dort ein Gerät anzulegen). `CreateDevice` prüft erst mit dem echten `CheckDeviceType` und legt dann ein DX11-Gerät mit `Device8` an. Angenommen werden nur A8R8G8B8/X8R8G8B8-Backbuffer; 16 Bit ist noch offen.
  - Gezeichnet wird in eine **eigene Bildtextur** (B8G8R8A8, mit MSAA falls verlangt) samt D24S8-Tiefe. `Present` kopiert bzw. resolved sie in die Flip-Swapchain. Vsync nur im Vollbild und nicht bei `INTERVAL_IMMEDIATE`, weil gefenstertes D3D8 per Kopie ohne Warten präsentiert.
  - Back- und Tiefenpuffer sind Geräte-Surfaces. Der Backbuffer lässt sich sperren und per `CopyRects` kopieren (für `Read_Render_Target_Rect` und Screenshots).
  - Fertig: `SetRenderTarget`, `GetRenderTarget`, `GetDepthStencilSurface`, `Reset`, `Clear` über das ganze Ziel, `GetFrontBuffer`, `GetDisplayMode`, `GetDeviceCaps`.
  - Noch nicht da: Zeichnen, `Clear` auf einem Teil des Ziels (kommt mit dem Zeichnen als Quad), Mauszeiger, Gamma, MSAA ungetestet, Ziel-Alpha bei X8R8G8B8-Backbuffer.
- **Gemessen an echtem D3D8:**
  - `SetRenderTarget` setzt den Viewport auf das ganze neue Ziel.
  - `Reset` setzt alle Render-, Stufen- und Transformzustände auf die Grundwerte zurück.
  - `GetDepthStencilSurface` ohne Tiefenpuffer liefert `D3DERR_NOTFOUND`.
  - Back- und Auto-Tiefenpuffer melden in `D3DSURFACE_DESC` **Size 0**.
- **Geprüft:** `surfaceopstest` hat 4 neue Geräte-Abläufe: Puffer und Viewport, Clear und Lesen, Render-Target-Textur, Reset. Jeder läuft auf einem echten D3D8-Gerät und auf einem D3D8on11-Gerät, jeweils in einem eigenen Fenster. **Gesamt 466 Fälle, 0 anders, 24 offen** (DXT2/DXT4). ctest `rhi` 13/13 grün.
- **Nächstes:**
  2. Zeichnen: Zustand → `FixedFunctionState` → `FixedFunctionRenderer::apply` → Draw. Dazu Vertex-/Pixel-Shader über die vorhandenen Übersetzer.
  3. Build-Schalter `RTS_RENDERER=DX11` in eigenem Build-Ordner: kein `d3d8.lib`, D3DX-Texturfunktionen umleiten.
  4. Replay-Bildvergleich DX8-exe gegen DX11-exe (`port-check.ps1`).

### 2026-12-05 (spät) — Umplanung: echtes DX11. Entwurf der neutralen Begriffe
- **Entscheidung:** [[Entscheidungen]] vom 2026-12-05 abends. D3D8on11 ist überholt.
- **Befund:** Die `Renderer`-Schnittstelle von TheSuperHackers ist schon neutral. Sie arbeitet mit `WW3DFormat`, `ShaderClass`, `VertexMaterialClass`, `TextureClass`/`ZTextureClass`, `RenderViewport`, `RenderPrimitive` und `Supports_*` statt Caps. Darauf bauen wir auf und erweitern sie, statt eine zweite Schnittstelle zu bauen.
- **Grundregel:** Nur das Backend darf `d3d8.h` sehen (heute `DX8Backend.cpp`, später `D3D11Backend.cpp`). Das ganze D3D8-Wissen wandert ins DX8-Backend. Messgröße: `count-d3d8.py` zählt D3D-Typen außerhalb des Backends. **Ziel ist 0.**
- **Neue bzw. erweiterte Begriffe (Entwurf):**
  1. **Effekte statt Texturstufen-Schalter**, für 865 `Set_DX8_Texture_Stage_State` + einen Großteil der 496 `Set_DX8_Render_State`. Benannte Effekte wie `TerrainBlend`, `CloudShadow`, `Noise`, `WaterReflection`, `ShadowVolume`, `ProjectedShadow` mit einem kleinen Parameterblock (Texturen, Matrizen, Farben).
     - Im DX8-Backend steht genau die alte Schalterfolge. Dadurch bleibt das DX8-Bild pixelgleich.
     - Im DX11-Backend wird jeder Effekt ein HLSL-Shader.
     - Größte Quellen: `W3DShaderManager` (532), `TerrainTex` (232), `W3DWater` (158), Schatten.
  2. **`RenderStateDesc`** (neutral, passt 1:1 zu den RHI-Pipeline-Zuständen) für die restlichen Einzelfälle:
     - Blend (Quelle, Ziel, Operation)
     - Tiefe (Test, Schreiben, Vergleich)
     - Culling, Farbmaske, Alpha-Test
     - Stencil (Vergleich, Operationen, Referenz, Maske)
     - Nebel an/aus und Farbe, Z-Bias
  3. **`Renderer::Set_Transform(RenderTransform, const Matrix4x4&)`** mit World, View, Projection und Texture0..7. Ersetzt `_Set_DX8_Transform`/`_Get_DX8_Transform` und `D3DMATRIX`.
  4. **Licht:** `LightClass` bzw. ein neutrales `RenderLight` statt `D3DLIGHT8` (betrifft `Set_DX8_Light`).
  5. **Farben:** `Convert_Color` liefert schon ein 32-Bit-ARGB. Neuer Name `Pack_Color`, Typ `uint32_t` statt `D3DCOLOR`.
  6. **Kein Gerätezeiger mehr:** Die 66 Stellen mit `_Get_D3D_Device8` und die Stellen mit `_Get_DX8_Back_Buffer`, `_Create_DX8_Surface` und `_Copy_DX8_Rects` gehen auf vorhandene `Renderer`-Funktionen (Render-Target, Screen-Copy, `SurfaceClass`) oder auf neue, eng gefasste Funktionen.
  7. **Shader-Programme** (`Set_Vertex_Shader`/`Set_Pixel_Shader` mit D3D8-Handles): Effekte aus Punkt 1 übernehmen sie. Das DX8-Backend lädt intern die alten `.vso`/`.pso`, das DX11-Backend **von Hand geschriebene** HLSL-Shader (nicht die von `LegacyShader` übersetzten, s. unten).
- **Reihenfolge:**
  1. Neue Begriffe in `Renderer.h` anlegen und im DX8-Backend umsetzen.
  2. Eine kleine Datei (z. B. `W3DSnow` oder `W3DSmudge`) als Probe umstellen und per Replay prüfen.
  3. Dann `W3DShaderManager`/`TerrainTex` (Effekte), Wasser, Schatten, `W3DScene`.
  4. Danach `D3D11Backend.cpp`.

### 2026-12-05 (spät, weiter) — Kein Übersetzer, nirgends. D3D8on11 entfernt
- **Entscheidung des Nutzers** (siehe [[Entscheidungen]]): echtes DirectX 11, kein Übersetzer. Das gilt nicht nur für D3D8on11, sondern auch für:
  - `Render/FixedFunction` + `FixedFunctionRenderer` (übersetzen D3D8-Zustand in DX11) und
  - `Render/LegacyShader` (übersetzt D3D8-Shader-Bytecode in HLSL).
  - Beide sind ab jetzt **nur noch Prüfwerkzeuge**: Sie zeigen, wie das alte Bild genau aussah. Das DX11-Backend benutzt sie nicht. Jeder Effekt bekommt einen von Hand geschriebenen HLSL-Shader.
- **D3D8on11 ist aus dem Code entfernt** (Engine `6415fb415`, Rücknahme von `5e8aa3440` und `0edfd732b`). Der Code ist damit wieder genau auf dem Stand `c5cc0d80e`.
  - `surfaceopstest`: 431 Fälle, 0 anders, 24 offen (DXT2/DXT4). ctest `rhi` 13/13 grün. Gesamtbau grün.
  - Die Spiel-exe linkt diesen Code nicht und ist unverändert. Ein Replay-Vergleich war deshalb nicht nötig.
  - Die gemessenen D3D8-Eigenheiten aus der D3D8on11-Zeit (oben, Einträge „Nachmittag“ und „Abend“) bleiben als Wissen gültig.
- **Offen, vor dem eigentlichen Umbau:**
  1. **Zählwerkzeug für das neue Ziel.** `count-d3d8.py` zählt nur direkte Gerätezugriffe (heute 17 Zeilen, nur Profiler). Gebraucht wird ein Zähler für „D3D-Typen und -Konstanten außerhalb des DX8-Backends“, Ziel 0.
  2. **Wo die beiden Prüf-Übersetzer liegen.** Heute sind sie in der Laufzeit-Bibliothek `core_render`, aus der auch das DX11-Backend bauen wird. Sauberer wäre eine eigene Prüf-Bibliothek, damit das Backend sie gar nicht erreichen kann. Entscheiden, wenn das Backend gebaut wird.
  3. **Prüflücken:** Schnee (Runde 11) und Wassertyp 3 (Runde 7) wurden umgebaut, aber nie im Bild geprüft. Für die DX11-Abnahme braucht es Mess-Replays mit Schneefall bzw. `enableWaterGrid`.
- **Nächstes:** Entwurf der neutralen Begriffe prüfen. Dafür `W3DShaderManager.cpp` (3.712 Zeilen), `W3DWater.cpp` (3.392) und `TerrainTex.cpp` (984) ganz lesen und daraus die echten Effekte ableiten.

### 2026-12-05 (spät, weiter) — Neuer Zähler: D3D-Begriffe außerhalb des Backends
- **`scripts/renderer/count-d3d-terms.py`** (Engine `3b3d9c724`) ersetzt `count-d3d8.py`. Der alte Zähler hat nur direkte Gerätezugriffe gezählt. Der neue findet alles, was der alte fand (gegengeprüft), und dazu jeden D3D-Typ, jede D3D-Konstante, D3DX und die nach D3D8 benannten Wrapper-Funktionen (`Set_DX8_Render_State`, `_Get_D3D_Device8` …). Kommentare und Texte in Anführungszeichen zählen nicht.
- **Gruppen:**
  - **Ziel** = Core + GeneralsMD. Muss auf 0.
  - **DX8-Kern** = `dx8wrapper`, `dx8caps`, `dx8convert`, `drawstatelog`. Geht ins DX8-Backend oder wird gelöscht.
  - **Generals** = das Basisspiel ohne Zero Hour (`Generals/Code`), getrennt gezeigt.
  - **Editoren** = WorldBuilder usw., getrennt gezeigt.
  - Nicht gezählt: `Backend/DX8Backend.cpp`, die neue Render-Bibliothek und die Prüfprogramme gegen echtes D3D8.
- Zusätzlich zeigt er, wie viele Dateien `d3d8.h`/`dx8wrapper.h` einbinden und wie viele Zeilen `DX8Wrapper::` überhaupt aufrufen. Auch der Wrapper selbst muss aus dem Spielcode verschwinden; TheSuperHackers ersetzen ihn durch `Renderer`.
- `port-check.ps1` meldet jetzt die Zeile „Ziel“. Hilfe: `--files`, `--group Ziel`, `--lines <datei>`.
- **Ausgangswerte 2026-12-05:**

| Gruppe | Zeilen mit D3D-Begriffen | Dateien | binden D3D8/Wrapper ein | Zeilen mit `DX8Wrapper::` |
|---|---|---|---|---|
| Ziel | **2.103** | 51 | 61 | 1.488 |
| DX8-Kern | 1.066 | 6 | 6 | 226 |
| Generals | 361 | 15 | 11 | 171 |
| Editoren | 38 | 3 | 1 | 14 |

- Die frühere Zahl „2.637 Zeilen in 49 Dateien“ war eine einfache Suche ohne Kommentarfilter und anders abgegrenzt. Ab jetzt gilt dieser Zähler.
- Größte Dateien im Ziel: `W3DShaderManager.cpp` 667, `shader.cpp` 256, `TerrainTex.cpp` 244, `W3DWater.cpp` 192, `W3DScene.cpp` 88, `formconv.cpp` 80, `W3DVolumetricShadow.cpp` 76.
- ~~Offene Frage: Generals und Editoren auch auf DX11?~~ **Entschieden** (siehe [[Entscheidungen]], 2026-12-05): Generals nein (wird nicht mehr gebaut, nicht mehr gezählt), WorldBuilder ja, aber nach dem Spiel.

### 2026-12-05 (spät, weiter) — Begriffe-Entwurf überarbeitet (nach `W3DShaderManager`, `TerrainTex`, `W3DWater`)
Grundlage: die drei Dateien sind ganz gelesen, die Auswertung steht in [[Plan/Effekte]]. Die übrigen Dateien der Gruppe „Ziel“ sind bisher nur **stichprobenhaft** angesehen. Jede wird vor ihrem Umbau ganz gelesen.

**Was sich am Entwurf von oben ändert:**
- Die Liste „Effekte“ war zu grob. Es gibt **drei verschiedene Dinge**, und sie brauchen drei verschiedene Begriffe:
  1. **Normales Material** (W3D: `ShaderClass` + `VertexMaterialClass` + Texturen + Textur-Mapper + Licht). Das ist ein eigener W3D-Begriff, kein D3D8. Unter DX11 setzt ihn `ShaderBits` + `Material.hlsl` um, von Hand geschrieben und schon pixelgleich. **Das bleibt.** Es ist kein Übersetzer: Es liest die W3D-Beschreibung, nicht D3D8-Zustand. Was wegfällt, ist nur der Weg über `FixedFunctionState`.
  2. **Projizierte Schicht** = Textur + Matrix Welt→UV (in Weltkoordinaten) + Filter/Adresse. Sie kann an ein normales Material gehängt werden (dann mit einer Verknüpfung: Farbe ×, Farbe und Alpha ×, ersetzen), oder ein Effekt liest sie selbst und rechnet sie nach eigener Formel ein. Beispiele: Wolken, Lichtkarte, Nebel des Krieges, Maske, Wasser-Rauschen.
  3. **Benannte Effekte** mit eigener Mischung und je einem handgeschriebenen HLSL-Shader:
     - `Terrain` (zwei Atlas-Texturen nach Vertex-Alpha, × Vertexfarbe, 0–2 Schichten)
     - `FlatTerrain` (dasselbe, Nebel als Schicht)
     - `Road`
     - `WaterRiver`, `WaterSurface` (Formeln in [[Plan/Effekte]])
     - Bildschirm: `ScreenCopy`, `ScreenMonochrome`, `ScreenCrossFade`, `ScreenZoomBlur`
     - Schatten (`W3DVolumetricShadow`, `W3DProjectedShadow`): noch nicht gelesen, kommen dazu.
- **Ein Effekt kennt seinen ganzen Zustand.** Er setzt bei jedem Zeichnen Blend, Tiefe, Culling, Sampler und Shader vollständig. Dadurch verschwinden alle „zurückstellen“-Stellen (`restore()`, `resetShader`, `Invalidate_Cached_Render_States`, `ZFUNC EQUAL` zurück …). Varianten sind Parameter des Effekts, zum Beispiel „additiv“ oder „weicher Rand (Ziel-Alpha)“, keine Render-States im Spielcode.
- **Parameter je Effekt als eigene Struktur** (z. B. `WaterSurfaceParams { Texturen, Rauschen-Schicht, Nebel-Schicht, additiv, weicherRand }`), nicht ein allgemeiner Block. Vorteil: Der Compiler prüft, was ein Effekt braucht. Das DX8-Backend setzt für jeden Effekt genau die alte Schalterfolge, dadurch bleibt das Vergleichsbild gleich.
- **`RenderStateDesc` bleibt, aber nur für Durchgänge, nicht für Effekte.** `W3DScene` zeichnet ganze Szenen-Durchgänge mit Sonderzustand: Farbmaske nur Alpha, Z-Bias, Drahtgitter, Stencil für verdeckte Einheiten in Spielerfarbe. Das ist kein Effekt, sondern ein Zustand über einem ganzen Durchgang. Neutral: `RenderStateDesc` mit Farbmaske, Z-Bias, Füllart, Stencil, und `Renderer::Push/Pop_Pass_State`. Wird beim Lesen von `W3DScene` und den Schatten endgültig festgelegt.
- **Die D3D8-Umsetzung der W3D-Begriffe wandert ins DX8-Backend.** Das betrifft die WW3D2-Dateien, die neutrale Begriffe auf D3D8 abbilden: `shader.cpp` (`ShaderClass::Apply`, Blend-Tabellen), `texturefilter.cpp`, `vertmaterial.cpp` (`D3DMATERIAL8`), `mapper.cpp`/`matrixmapper.cpp` (Texturmatrix, `TEXCOORDINDEX`), `formconv.cpp` (`WW3DFormat` ↔ `D3DFORMAT`), `dx8fvf`, `dx8renderer.cpp`, `sortingrenderer.cpp`. Das ist keine Übersetzung im Spielcode, sondern die Umsetzung im Referenz-Backend. Unter DX11 gibt es dafür schon `ShaderBits`, `TexCoords`, `Lighting`, `VertexFormat`, `TextureFormat`.
- **Shader-Code gehört ins Backend.** Heute stehen D3D8-Pixel-Shader als Bytecode im Spielcode (`W3DWater.cpp`: `riverWaterShader[]` …) bzw. werden als `.pso/.vso` vom Spielcode geladen. Künftig sagt der Spielcode nur „Effekt `WaterRiver`“. Das DX8-Backend hält den alten Bytecode, das DX11-Backend den HLSL-Shader.
- **Eigene Mathematik statt D3DX:** `matrix3d`/`matrix4` (Umwandlung nach `D3DMATRIX`) und `BezierSegment`/`BezFwdIterator` (rechnen mit `D3DXMATRIX`/`D3DXVECTOR4`) bekommen eigene Rechnungen. Achtung: Die Bezier-Rechnung kann Spiellogik sein. Vorher prüfen, ob sie die Logik berührt (Determinismus!), und dann bitgleich nachrechnen.
- **Transform:** `Renderer::Set_Transform` / `Get_Transform` mit `Matrix4x4` für World, View, Projection. Texturmatrizen (`D3DTS_TEXTUREn`) verschwinden aus dem Spielcode: Sie sind entweder Mapper (Material) oder Schicht-Matrizen.
- Licht (`RenderLight` statt `D3DLIGHT8`), Farben (`Pack_Color`, `uint32_t`) und „kein Gerätezeiger mehr“ bleiben wie im Entwurf oben.

**Tote Teile** (auf heutigen PCs bzw. in Zero Hour unerreichbar): die Shader-Manager-Fassungen für alte Karten (2 Stufen, NVIDIA-8-Stufen-Trick, `DOT3`-Schwarz-Weiß), `getChipset`-Herstellertabelle, die `#if 0`-Teile von `TerrainTex`, Wassertyp 1 und 2 (Meer, Spiegelung, Himmel, Mond, `wave.vso/pso`, Bump-Texturen), Shader `WaterReflection`. **Offene Entscheidung (dem Nutzer vorgelegt):** löschen statt umstellen?

**Reihenfolge (Vorschlag):**
1. Prüf-Übersetzer (`FixedFunction*`, `LegacyShader`) in eine eigene Prüf-Bibliothek, damit das DX11-Backend sie nicht erreichen kann.
2. Grundbegriffe in `Renderer.h` + DX8-Backend: `Set_Transform(Matrix4x4)`, `Pack_Color`, `RenderLight`, projizierte Schicht, Effekt-Mechanik. Kleine Dateien zuerst umstellen, jeweils Replay-pixelgleich.
3. Erster Effekt: **Wasser** (`WaterRiver`, `WaterSurface`), weil ganz verstanden und mit `messung-wasser.rep` prüfbar. Typ 3 (Gitter) braucht vorher ein Mess-Replay.
4. Dann Shader-Manager/Gelände/Straßen/Bildschirmfilter, `TerrainTex`, `W3DScene` + Schatten (vorher ganz lesen).
5. WW3D2-Umsetzung ins DX8-Backend.
6. Zähler „Ziel“ auf 0, dann `D3D11Backend.cpp`.

### 2026-12-05 (spät, weiter) — Materialsystem war ein D3D8-Nachbau; Prüf-Bibliothek
- Siehe [[Entscheidungen]] (gleiches Datum): Auch `ShaderBits` + `Material.hlsl` + `Lighting` + `TexCoords` bilden D3D8 nach (Texturstufen-Kaskade). Im Entwurf oben, Punkt 1 („Normales Material … bleibt“) ist das **überholt**.
- **Schritt 1 (jetzt):** neue Bibliothek `core_render_check` (`Core/Libraries/Source/RenderCheck`), nur für `materialtest`. Sie bekommt alles D3D8-Nachbauende einschließlich des Laufzeit-HLSL-Compilers (er war nur für übersetzte D3D8-Shader da). `core_render` behält Texturen, Puffer, `DeviceResources`, `SurfaceOps`, `TextureFormat`, `VertexFormat`. Reine Verschiebung, kein Verhalten geändert.
  - **Erledigt** (Engine `5d3cebb93`): `Core/Libraries/Source/RenderCheck`, Header unter `RenderCheck/…`. Nur `materialtest` linkt `core_render_check` (im Build-Graph geprüft); das Spiel linkt weder diese noch `core_render`. `core_rhi` linkt kein `d3dcompiler` mehr. Die Hilfen `setViewport`/`setVertexFormat` (für die Material-Konstanten) sind aus `VertexFormat.cpp` mit umgezogen. Zähler: `RenderCheck` wird nicht gezählt (Prüfwerkzeug).
  - Prüfung: Build grün, ctest `rhi` 13/13, Replay-Vergleich MATCH (7 Frames, mit neu gebauter exe).
  - Offen dazu: `VertexFormat` baut die feste Eingangssignatur (Position, Normale, 2 Farben, 8 UV-Sätze, fehlende Werte aus einem Vorgabe-Puffer). Ob der neue Material-Shader diese Signatur behält, wird beim Schreiben entschieden.
- **Schritt 2:** neuer Material-Shader in W3D-Begriffen in `core_render`. Davor `shader.cpp`, `vertmaterial.cpp`, `mapper.cpp`, `matrixmapper.cpp` und `dx8wrapper.cpp` (Licht) ganz lesen. Prüfung: `materialtest` zeichnet jede Materialeinstellung mit echtem D3D8 und mit dem neuen Shader.

### 2026-12-05 (spät, weiter) — Entwurf des Material-Shaders in W3D-Begriffen
- Alle Grundlagen ganz gelesen (dazu `lightenvironment.cpp`, das die Lichter je Objekt zusammenstellt). Entwurf: [[Plan/Material-Shader]].
- **Kern:** Der Shader liest `ShaderClass` (Primärverlauf, Detailfarbe/-Alpha, Alpha-Test, Glanz, Nebelart), `VertexMaterialClass`, die Lichter und je Stufe den Mapper als **Eingabe + Matrix**. Keine Texturstufen, keine D3D-Konstanten. Mischen/Tiefe/Culling sind Pipeline-Zustand.
- **Wichtige Funde:**
  - Mapper: Nur `Apply()` ist D3D8, `Calculate_Texture_Matrix` ist reine W3D-Rechnung. Neue Funktion `Get_Mapping` macht `mapper.cpp` D3D-frei.
  - Licht: Ins Gerät kommen nur Richtungs- und Punktlichter aus `LightEnvironmentClass` (Abschwächung 1/(1 + 0,1/innen·d + 8/außen²·d²)) und eine Richtungslampe des Wassers. Neuer Begriff `RenderLight` statt `D3DLIGHT8`.
  - Eigenheiten: `ScreenMapperClass` teilt durch Clip-z statt w; `Enable_Coloring` wirft die übergebene Farbe weg; Bump-Luminanz liest die Stufe, auf der die Engine nichts setzt (prüfen); Material-Flags `DEPTH_CUE`/`COPY_SPECULAR_TO_DIFFUSE` wirken nicht.
- **Vorschläge mit Abwägung** (im Entwurf): feste Eingangssignatur aus `VertexFormat` behalten; ein Shader mit einheitlichen Verzweigungen statt vieler Varianten, Varianten nur nach Messung.
- **Nächstes:** `W3DMaterial.hlsl` + Beschreibungen in `core_render` bauen und `materialtest` um den Vergleich „echtes D3D8 gegen W3DMaterial“ erweitern (Fälle im Entwurf, Abschnitt 7).
