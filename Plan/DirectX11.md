# DirectX 11: Plan und Stand (Stand 2026-12-06)

> **PRIO 1:** Niemals schnell fertig werden wollen. Zeit lassen, logisch denken, keine Umwege und keine Abkürzungen. Der Nutzer hat mehr als genug Zeit. Siehe [[CLAUDE]].

## Ziel
Zero Hour läuft auf **echtem DirectX 11**: Der Spielcode spricht neutrale Grafik-Begriffe, jeder Effekt hat einen **von Hand geschriebenen HLSL-Shader**, das DX11-Backend kennt kein D3D8. Am Ende werden D3D8 und D3DX8 komplett gelöscht. Danach folgt [[Plan/64-Bit]].

**Was nicht erlaubt ist** (Entscheidung des Nutzers, siehe [[Entscheidungen]]): jeder Übersetzer, der D3D8 zur Laufzeit weiterleben lässt, auch versteckt. Also keine D3D8-Schnittstellen auf DX11, kein Übersetzen von D3D8-Zuständen oder D3D8-Shader-Bytecode, kein Shader, der D3D8-Texturstufen nachspielt.

**Wie geprüft wird:** Bis zur Abnahme bleibt das alte DX8-Backend als Referenz. Jeder Umbauschritt muss im Replay-Vergleich **pixelgleich** mit dem Original bleiben. Jeder neue Shader wird in `materialtest` gegen echtes D3D8 verglichen. Was am Original gemessen wurde, steht in [[Wissen/D3D8-Verhalten]].

## Bausteine

| Baustein | Ort (Engine, Zweig `dx11`) | Stand |
|---|---|---|
| **RHI** (`core_rhi`) | `Core/Libraries/Source/RHI` | fertig. D3D11-Gerät, Flip-Swapchain (randloses Vollbild, Tearing für freie FPS), Pipeline-Zustandsobjekte mit Cache, Puffer, Texturen, Sampler, Render-Targets, MSAA, Zurücklesen. HLSL wird beim Bauen mit `fxc` kompiliert (`rhi_add_shader`, row-major, `mul(vektor, matrix)`). |
| **Render-Bibliothek** (`core_render`) | `Core/Libraries/Source/Render` | fertig, geprüft gegen D3D8: `VertexFormat` (`RenderVertexFormat` → eine feste Eingangssignatur, fehlende Werte aus Vorgabe-Puffer), `TextureFormat` (alle 24 WW3D-Formate), `TextureResource`, `BufferResource` (statisch, dynamischer Ringpuffer), `DeviceResources` (Objekte hinter den Renderer-Handles), `SurfaceOps` (D3DX-Texturfunktionen auf der CPU, bytegleich). |
| **Material-Shader** (`W3DMaterial`) | `core_render` (`W3DMaterial.h/.cpp`, `Shaders/W3DMaterial.hlsl`) | fertig, gegen echtes D3D8 geprüft (höchstens 2 Farbstufen Rundung): [[Plan/Material-Shader]]. |
| **Effekte** (Wasser, Gelände, Straßen, Bildschirmfilter, Schatten …) | DX11-Backend | Wasser, Shader-Manager, `TerrainTex` gelesen und beschrieben: [[Plan/Effekte]]. Schatten und `W3DScene` noch nicht gelesen. |
| **`Renderer`-Schnittstelle** (von TheSuperHackers) + **DX8-Backend** | `WW3D2/Renderer.h`, `WW3D2/Backend/DX8Backend.cpp` | Das Spiel läuft darüber. Puffer, Surfaces und Texturen sind schon neutrale Handles (`RenderBuffer`, `RenderSurface`, `RenderTexture`). |
| **DX11-Backend** (`D3D11Backend.cpp`) | — | noch nicht begonnen |
| **Prüfwerkzeug** (`core_render_check`) | `Core/Libraries/Source/RenderCheck` | Nachbau der D3D8-Festfunktion (`FixedFunction.hlsl`, `ShaderBits`, `Lighting`, `TexCoords`, `FixedFunctionRenderer`) und Übersetzer für die alten Spiel-Shader (`LegacyShader`). **Nur `materialtest` linkt das**, nie das Spiel. Zeigt, wie das alte Bild genau aussah. |

## Stand des Spielcodes
- Der Spielcode greift nicht mehr am Wrapper vorbei auf das D3D8-Gerät zu (außer dem Profiler, nur mit `PROFILER_ENABLED`). Er benutzt aber noch überall D3D8-**Begriffe** über `DX8Wrapper` (Render-States, Texturstufen, `D3DLIGHT8`, `D3DMATRIX` …). Die müssen alle weg.
- **Zähler `count-d3d-terms.py`** (Zeilen mit D3D-Begriffen außerhalb des DX8-Backends):

| Gruppe | Zeilen | Dateien | binden D3D8/Wrapper ein | Zeilen mit `DX8Wrapper::` |
|---|---|---|---|---|
| **Ziel** (Core + GeneralsMD, muss auf 0) | **1.707** | 34 | 39 | 1.236 |
| DX8-Kern (`dx8wrapper`, `dx8caps`, `drawstatelog`) | 1.098 | 5 | 5 | |
| Editoren (WorldBuilder, später) | 22 | 3 | 1 | |

- Größte Brocken im Ziel: `W3DShaderManager.cpp`, `shader.cpp`, `TerrainTex.cpp`, `W3DWater.cpp`, `W3DScene.cpp`, `formconv.cpp`, `W3DVolumetricShadow.cpp`.

## Neutrale Begriffe (Entwurf, Grundlage: [[Plan/Effekte]])
Die `Renderer`-Schnittstelle von TheSuperHackers ist schon neutral (`WW3DFormat`, `ShaderClass`, `VertexMaterialClass`, `TextureClass`, `RenderViewport`, `Supports_*` statt Caps). Wir erweitern sie, statt eine zweite zu bauen. Neu bzw. erweitert:
1. **Normales Material** in W3D-Begriffen: [[Plan/Material-Shader]].
2. **Projizierte Schicht** = Textur + Matrix Welt→UV + Filter/Adresse (Wolken, Lichtkarte, Nebel des Krieges, Maske, Wasser-Rauschen). Auf einem normalen Material mit einer Verknüpfung (Farbe ×, Farbe und Alpha ×, ersetzen); in einem Effekt rechnet der Effekt sie selbst ein.
3. **Benannte Effekte** mit eigener Parameter-Struktur und je einem HLSL-Shader: `Terrain`, `FlatTerrain`, `Road`, `WaterRiver`, `WaterSurface`, `ScreenCopy`, `ScreenMonochrome`, `ScreenCrossFade`, `ScreenZoomBlur`, Graustufen-Bild der Oberfläche, später die Schatten. **Ein Effekt setzt bei jedem Zeichnen seinen ganzen Zustand.** Dadurch verschwinden alle „zurückstellen“-Stellen (`restore()`, `Invalidate_Cached_Render_States`, `ZFUNC EQUAL` zurück …).
4. **`RenderStateDesc`** nur für Szenen-Durchgänge in `W3DScene` (Farbmaske, Z-Bias, Drahtgitter, Stencil, Einfärben), mit `Push/Pop_Pass_State`. Wird beim Lesen von `W3DScene` festgelegt.
5. **`Renderer::Set_Transform(RenderTransform, const Matrix4x4&)`** für Welt, Ansicht, Projektion. Texturmatrizen verschwinden aus dem Spielcode (sie sind Mapper oder Schicht-Matrizen). Ein Mapper liefert dem Renderer genau die Werte von `TextureMapping` im Material-Shader (Eingabe, UV-Satz, Matrix, projiziert).
6. **Lichter:** `RenderLightDesc` statt `D3DLIGHT8` (Richtung oder Punkt, kein Spot), `Renderer::Set_Light`/`Clear_Light`/`Set_Ambient`/`Set_Normalize_Normals`. Die Lichtumgebung liefert sie (`Get_Render_Light`), der DX8-Kern macht erst beim Anwenden `D3DLIGHT8` daraus; das DX11-Backend übernimmt sie in `RenderLight` (`W3DMaterial.h`). ✅ Engine `e8218b648`, beide Mess-Replays pixelgleich ([[Plan/Material-Shader]], Abschnitt 3).
   - **Sortier-Renderer:** setzte seine Lichter früher sofort am Zustandsspeicher vorbei (Speicher und Gerät konnten danach verschiedene Lichter halten). Jetzt läuft er über `Renderer::Set_Light` wie DX11 es braucht. Gemessen mit einem Prüfeinbau: in beiden Mess-Replays über 16.000 bzw. 32.000 beleuchtete sortierte Zeichnungen, keine einzige mit anderen Lichtern.
   - Noch offen im Licht-Umfeld: `D3DRS_LIGHTING` aus in `W3DShaderManager` und den Schatten (gehört zu den Effekten), `D3DRS_SPECULARENABLE` in `shader.cpp` (gehört zu `ShaderClass::Apply`).
7. **Farben:** `WW3D2/packedcolor.h` mit `Pack_Color` (Vector3 + Alpha, Vector4), `Pack_Color_Clamp`, `Unpack_Color`, alles `uint32_t` = 0xAARRGGBB (D3D8: `D3DCOLOR`, DX11: `B8G8R8A8_UNORM`). Gepackt wird auf der CPU, für beide Backends gleich. Rundung wie das Original: ×255 und **abschneiden**; Werte über 1 laufen in den Nachbarkanal über, negative sind undefiniert, deshalb nie „verbessern“. `DX8Wrapper::Convert_Color`, `Convert_Color_Clamp`, `Clamp_Color`, `Set_Alpha` (unbenutzt), der alte `__asm`-Zweig und die `#if 0`-Fassung sind gelöscht; Nebelfarbe ist `uint32_t`. 16 Dateien binden `dx8wrapper.h` nicht mehr ein. Geprüft: für alle 2³² Float-Werte bitgleich mit der alten Rechnung (Release-Compileroptionen), beide Mess-Replays pixelgleich. ✅ Engine `402e0b54a`.
   - Noch nicht dabei (gehört zu anderen Punkten): `D3DCOLORWRITEENABLE_*` in `W3DScene`, `BaseHeightMap`, `HeightMap`, `FlatHeightMap`, `W3DShaderManager` (Farbmaske, Punkt 4 bzw. Effekte), `D3DVSDT_D3DCOLOR` in den Vertex-Shader-Deklarationen (Effekte), `D3DRS_FOGCOLOR` in `shader.cpp` (Punkt 10).
8. **Kein Gerätezeiger mehr** (`_Get_D3D_Device8` usw.): vorhandene `Renderer`-Funktionen oder neue, eng gefasste.
9. **Shader-Code gehört ins Backend.** Heute stehen D3D8-Shader als Bytecode im Spielcode (`W3DWater.cpp`) oder werden als `.pso/.vso` geladen. Künftig sagt der Spielcode nur „Effekt `WaterRiver`“; das DX8-Backend hält den alten Code, das DX11-Backend den HLSL-Shader.
10. **Die D3D8-Umsetzung der W3D-Begriffe wandert ins DX8-Backend:** `shader.cpp` (`ShaderClass::Apply`), `texturefilter.cpp`, `vertmaterial.cpp` (✅ `DX8Wrapper::Apply_Vertex_Material`, Engine `1fde64872`), `mapper.cpp`/`matrixmapper.cpp` (✅ `DX8Wrapper::Apply_Texture_Mapping`, Punkt 14), `formconv.cpp`, `dx8renderer.cpp`, `sortingrenderer.cpp`.
11. **Eigene Mathematik statt D3DX.** Wie D3DX 8 rechnet (je CPU ein anderer Weg, heute immer SSE2): [[Wissen/D3D8-Verhalten]], Abschnitt Matrizen.
   - `Matrix4x4::Inverse_SSE` rechnet die Inverse **bitgleich** wie `D3DXMatrixInverse` (Cramersche Regel in SSE wie Intel AP-928, `1/det` aus `rcpss` + ein Newton-Schritt, gibt bei Determinante 0 oder NaN auf und lässt die Ausgabe unverändert). Das Produkt `Matrix4x4 *` ist schon bitgleich mit `D3DXMatrixMultiply`: `D3DXMatrixMultiply(A, B)` = `Mb * Ma` (Spalten- statt Zeilenvektoren). Skalierung, Verschiebung, Einheit, Transponieren rechnen nichts (nur Werte umstellen), sind also von selbst gleich.
   - Geprüft mit `d3dxmathtest` (im `ctest`): je 20 Mio. Matrizen gegen echtes D3DX 8, Inverse ganz gleich, Produkt gleich bis auf das Bitmuster von NaN-Ergebnissen (welches NaN herauskommt, hängt von der Operandenreihenfolge ab, die der Compiler tauschen darf; jedes NaN zeichnet gleich).
   - `To_D3DMATRIX`/`To_Matrix4x4` liegen jetzt im DX8-Kern (`dx8wrapper.h/.cpp`), `WWMath` bindet kein Direct3D mehr ein. `W3DTreeBuffer` (Welt×Ansicht×Projektion über `Renderer::Get_Transform`, Messung: in beiden Replays alle ~9.400 Baum-Zeichnungen bitgleich) und `W3DVolumetricShadow` (`Vector4`) ohne D3DX. ✅ Engine `8e3149f63`, beide Mess-Replays pixelgleich.
   - **Offen, mit den Effekten:** `W3DShaderManager` und `W3DWater` rechnen ihre Texturmatrizen noch mit D3DX; sie werden beim Umbau zu Schicht-Matrizen (Punkt 2, 5) und nehmen dann `Inverse_SSE` und `Matrix4x4 *`. `TerrainTex` hat D3DX nur noch in `#if 0`-Teilen (fallen beim Umbau von `TerrainTex` weg).
   - **Spiellogik, nicht anfassen bis Weg Schritt 9:** `BezierSegment`/`BezFwdIterator` (Flugbahn in `DumbProjectileBehavior`) rufen `D3DXVec4Transform`/`D3DXVec4Dot`. TheSuperHackers hat dafür eine deterministische Fassung (`BezierMath`, `USE_DETERMINISTIC_MATH`), aktiv nur ohne `RETAIL_COMPATIBLE_CRC`.
   - `Matrix4x4::Inverse` (von TheSuperHackers, genaue Division) rechnet anders gerundet als D3DX. Die Schatten (`W3DVolumetricShadow::updateMeshVolume`) benutzen sie seit TheSuperHackers statt `D3DXMatrixInverse` (EA). Unsere Basis-exe hat das schon; bleibt so.
12. **Sperr-Flags** `RenderLockFlags` (`RenderLock_ReadOnly`, `_Discard`, `_NoOverwrite`, `_NoSysLock`) statt `D3DLOCK_*` für `Lock_Buffer`/`Lock_Surface`/`Lock_Texture_Level` und die Pufferklassen. Eigene Bitwerte, das DX8-Backend übersetzt an einer Stelle und meldet D3D8-Werte als Fehler. ✅ Engine `1b3cc230f`, beide Mess-Replays pixelgleich.
13. **Vertex-Formate:** `RenderVertexFormat` in `WW3D2/vertexformat.h` statt D3D8-FVF-Codes. Ein Vertex hat seine Teile immer in dieser Reihenfolge, jeden nur, wenn das Format ihn hat: Position `XYZ` (3 Floats, wird transformiert) **oder** `XYZRHW` (4 Floats, schon in Bildschirmpixeln, unbeleuchtet), Normale, Diffusfarbe, Glanzfarbe (je `0xAARRGGBB`), 0–8 UV-Sätze zu je 2 Floats. Mehr baut das Spiel nie.
   - `dx8fvf.h/.cpp` sind gelöscht. Neu: `VertexFormatInfoClass` (Größe, Lage der Teile), die Strukturen `VertexFormatXYZNDUV2` usw., `Is_Valid_Vertex_Format`. Weg mit ihnen: die unbenutzten Formate `XYZNDUV1TG3`, `XYZNUV2DMAP`, `XYZNDCUBEMAP`, Mischgewichte (`XYZB*`), Punktgröße und UV-Sätze mit 1, 3 oder 4 Werten (unerreichbar, [[Entscheidungen]]).
   - **Eigene Bitwerte** (`XYZ` = 1, `XYZRHW` = 0x10, Normale 0x20, Diffus 0x40, Glanz 0x80, UV-Anzahl in Bit 8–11). Ein gültiges Format hat nie die Bits 0x00E; ein aus Versehen übergebener D3D8-FVF-Code fällt bei `Is_Valid_Vertex_Format` durch. Nur `To_D3D_FVF` im DX8-Kern (`dx8wrapper.h`) macht FVF-Codes; `core_render` (`render::vertex`) liest dieselben Bitwerte.
   - `Renderer::Create_Vertex_Buffer`/`Draw_User_Primitives` nehmen `RenderVertexFormat` (das DX8-Backend prüft, dass die Schrittweite zum Format passt). `Renderer::Set_Vertex_Shader(0)` setzt jetzt das Format des gerade gesetzten Puffers; die Bäume nehmen das statt `DX8Wrapper::Set_Vertex_Shader(DX8_FVF_XYZNDUV1)`.
   - Geprüft: Größe und Lage aller 108 gültigen Formate gleich wie die alte `FVFInfoClass` (deren Lagen für `XYZRHW` falsch waren, sie rechnete die vierte Positionszahl nicht mit; kein Code liest sie). Temporärer Zähl-Einbau: jedes `Set_Vertex_Shader(0)` in beiden Replays (4.546 bzw. 4.990, alle von den Bäumen) setzte `0x152` wie vorher. Das `Set_Vertex_Shader(0)` in `W3DWater` (Wassergitter) lief in keinem Replay. `materialtest` Szene `vertexformat`: 20 Fälle, bis 8 UV-Sätze. ✅ Engine `4c598e7c6`, beide Mess-Replays pixelgleich.
14. **Texture-Mapper:** `TextureMapperClass::Get_Mapping(uv, MappingStruct&)` statt `Apply`: Eingabe (Vertex-UV, Kamera-Normale, -Position, -Reflexion), UV-Satz, projiziert, Matrix, bei `BumpEnvTextureMapperClass` die Bump-Matrix. `mapper.cpp`/`matrixmapper.cpp` sind D3D-frei; `DX8Wrapper::Apply_Texture_Mapping` setzt daraus die alten Stufen-Zustände auf der **eigenen Stufe des Mappers** (`Get_Stage`, kann von der Materialstufe abweichen). `Get_Mapping` ist zustandsbehaftet (Zeit, Ansichtsmatrix): genau einmal je Anwenden des Materials aufrufen. Matrix-Mapper: ungenutzte Zeilen sind jetzt Einheitszeilen statt Speichermüll (wirkt nicht, D3D8 liest bei `COUNT2` nur zwei Ausgaben). ✅ Engine `6c96501b9`, beide Mess-Replays pixelgleich.

## Weg (Reihenfolge)
1. ✅ **Material-Shader** `W3DMaterial.hlsl` gebaut und mit `materialtest` gegen echtes D3D8 geprüft.
2. ✅ Grundbegriffe in `Renderer.h` anlegen und im DX8-Backend umsetzen (Punkte 2–13 oben), soweit sie nicht an Effekten hängen. Jeweils Replay-pixelgleich.
   - Reihenfolge: ✅ Sperr-Flags → ✅ Vertex-Material (eigene Farben `ColorsType`, D3D8-Teil im DX8-Kern, pixelgleich) → ✅ Lichter (`RenderLightDesc`, pixelgleich) → ✅ Mapper (`Get_Mapping`, pixelgleich) → ✅ Farben (`Pack_Color`, bitgleich) → ✅ D3DX-Mathe (`Inverse_SSE`, bitgleich, Bäume und Schatten ohne D3DX) → ✅ Vertex-Formate (`RenderVertexFormat`). Material, Licht und Mapper zuerst: Sie sind die Eingaben des fertigen Material-Shaders.
   - **Stand:** Alle Grundbegriffe, die nicht an einem Effekt hängen, sind fertig. Was übrig ist, entsteht mit den Effekten: projizierte Schicht (Punkt 2), benannte Effekte (3), `RenderStateDesc` (4, beim Lesen von `W3DScene`), Texturmatrizen (5), Shader-Code ins Backend (9). Welt/Ansicht/Projektion stehen nur noch in `W3DShaderManager`, `W3DWater`, `TerrainTex` (Effekte) und `sortingrenderer.cpp` (Punkt 10) auf D3D8.
   - Kleine Dateien mit Zuständen, die zu keinem Effekt in [[Plan/Effekte]] gehören und noch keinen neutralen Begriff haben: `W3DSnow` (Punkt-Sprites), `W3DSmudge` (Hitzeflimmern über der Bildschirmkopie), `W3DWaterTracks`, `W3DStatusCircle`, `render2d`, `ww3d.cpp`. Vor dem Umbau ganz lesen und einem Effekt oder Begriff zuordnen.
3. Erster Effekt: **Wasser** (`WaterRiver`, `WaterSurface`), ganz verstanden und mit `messung-wasser.rep` prüfbar. ← **jetzt**
4. Shader-Manager (Gelände, Straßen, Bildschirmfilter), `TerrainTex`, `W3DScene`, Schatten. Jede Datei vorher ganz lesen.
5. WW3D2-Umsetzung ins DX8-Backend, bis der Zähler „Ziel“ auf 0 steht.
6. **`D3D11Backend.cpp`** auf RHI + `core_render`.
7. DX8-exe gegen DX11-exe pixelgleich: alle Karten, Multiplayer.
8. WorldBuilder (Zero Hour) auf DX11 (Nutzer: ja, aber nach dem Spiel).
9. **Checkpunkt vor dem Löschen:** Die [[#Bekannte Prüflücken (vor der Abnahme schließen)|Prüflücken]] sind geschlossen: Replays dafür aufgenommen, Referenzbilder mit der DX8-exe gezogen, gegen DX11 verglichen. Ohne DX8-Backend lassen sich keine Referenzbilder mehr erzeugen. `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF` ist umgelegt (sonst ruft die Bezier-Rechnung noch D3DX, siehe Punkt 11 oben).
10. D3D8/D3DX8 komplett löschen, auch Caps und Bildschirmmodi (dann über DXGI).

**Unerreichbare Teile:** werden im DX11-Backend nicht nachgebaut und im übrigen Code beim Umbau gelöscht ([[Entscheidungen]]). Betrifft die Shader-Manager-Fassungen für alte Karten, die `getChipset`-Herstellertabelle, die `#if 0`-Teile von `TerrainTex`, Wassertyp 1 und 2 und den Shader `WaterReflection` (Einzelheiten in [[Plan/Effekte]]).

## Werkzeuge
**Bauen** (in der „x86 Native Tools Command Prompt for VS 2022“ bzw. nach `vcvars32.bat`): `cmake --preset win32`, dann `cmake --build build\win32 --config Release`. Tests: in `build\win32` `ctest -C Release -L rhi` (braucht `RTS_BUILD_OPTION_TESTS=ON`).

**Replay-Bildvergleich** (der Beweis, dass ein Umbau das Bild nicht ändert):
- `generalszh.exe -captureFrames 300,900,… -captureDir <ordner>` speichert das Bild bei diesen Spiel-Frames und beendet sich. Für wiederholbare Bilder: feste Uhr (ein Spiel-Frame pro Bild), Replay-Kamera an (der Spieler wird automatisch ausgewählt), keine Zeit-/FPS-Anzeige, keine echte Maus, Detailstufe immer **Very High**. Jede Aufnahme schreibt `capture_info.txt` (Stencil, Schatten, Detailstufe, Filter).
- **`scripts/renderer/port-check.ps1`** erledigt eine Runde: bauen, die neue exe kopieren, Bilder mit der Basis-exe vergleichen, Zähler zeigen. **Achtung: `-NoBuild` vergleicht die zuletzt kopierte exe, nicht den aktuellen Code.** Weicht ein Bild ab, wird es noch einmal aufgenommen; nur eine wiederholte Abweichung zählt (Rauchpartikel beim allerersten Start einer neuen exe).
- Referenzbilder der Basis-exe: `%LOCALAPPDATA%\ZH-Engine\port-check\base` (Basis = Commit `0e728c77d` + `capture.patch` + `sky.patch`, beide Patches liegen dort).
- Mess-Replays: `messung1.rep` (Gefecht, 7 Frames) und `messung-wasser.rep` (Wasser ab Frame 2400, Bäume, F-22, Hubschrauber): `port-check.ps1 -Replay messung-wasser.rep -Frames 600,1200,1800,2400,3000,3600,4200,4800 -CacheDir %LOCALAPPDATA%\ZH-Engine\port-check-wasser`.
- **Bildschirmfilter** laufen im Mess-Replay nicht (siehe [[Technik-Fallen]]). Eigener Test: `filter-test.patch` (im selben Ordner) erzwingt einen Filter über `ZH_TEST_FILTER` / `ZH_TEST_FILTER_MODE` (1/1 = Schwarz-Weiß). Ablauf: Options.ini sichern, `AntiAliasing = 0`, Vorgänger-Commit + Patch als `generalszh-base-filter.exe` bauen, aktuellen Stand + Patch mit `port-check.ps1 -BaseExe generalszh-base-filter.exe` vergleichen, alles zurückstellen.
- `scripts/renderer/frame-compare.ps1`: ein Replay mit zwei beliebigen exe-Versionen vergleichen. `imagediff.exe`: zwei BMPs vergleichen (Exit 0 = gleich, Diff-Bild rot).

**Vergleich mit echtem D3D8 ohne Spiel:**
- `materialtest.exe` zeichnet jede Szene einmal mit echtem D3D8 und einmal mit DX11 und zählt abweichende Pixel. Szenen: Material, Licht, Texturkoordinaten, `vertexformat` (alle Formatteile des Spiels, bis 8 UV-Sätze), `textureformat` (24 Formate + Ersatzwege), `resources` (Mip-Ketten, Sperren, Puffer), `drawstates` (die geloggten Zustände), `shaders` (alle Spiel-Shader). `--api d3d11` zeichnet mit dem Prüfwerkzeug, `--api w3d` mit dem Material-Shader (dazu `--w3d`: beide Seiten zeichnen nur, was es in W3D-Begriffen gibt; Szene `w3d` prüft fehlende Texturen, Bump, ungültige Werte, Alpha-Test und Ausblenden). Bilder der gültigen Teile: [[Messungen/rhitest-2026-12-04.png]], [[Messungen/vertexformattest-2026-12-06.png]], [[Messungen/textureformattest-2026-12-04.png]], [[Messungen/resourcestest-2026-12-04.png]].
- `surfaceopstest.exe`: D3DX-Funktionen und Texturen Byte für Byte gegen D3DX 8 (`-v`, `-f NAME`).
- `d3dxmathtest.exe`: `Matrix4x4::Inverse_SSE` und `Matrix4x4 *` gegen `D3DXMatrixInverse`/`D3DXMatrixMultiply` (SSE2-Weg und den von D3DX gewählten Weg), `-n N` Matrizen (Standard 2 Mio.).
- `rhitest.exe`: RHI-Testbild mit Referenz (`rhi_base`, `rhi_msaa4`, `rhi_resize`, `rhi_fullscreen`).
- Desktop-Verknüpfung „DX11-Vergleich“ (`C:\Users\tanki\ZH-Engine-Test\DX11-Vergleich.ps1`): zeigt die `materialtest`-Szenen D3D8 und DX11 nebeneinander mit Unterschiedsbild.

**Zählen und Messen:**
- `scripts/renderer/count-d3d-terms.py` (`--files`, `--group Ziel`, `--lines <datei>`): Zeilen mit D3D-Begriffen außerhalb des DX8-Backends. Kommentare, Texte und `#if 0` zählen nicht. `Generals/Code` wird nicht gezählt (wird nicht gebaut).
- `ZH_DRAWSTATE_LOG` + `draw-states.ps1`: welche Zustände das Spiel wirklich benutzt, siehe [[Plan/Zeichenzustaende]].
- `scripts/renderer/assemble-shaders.py`: Assembler für die alten Shader-Quellen; alle 18 ausgelieferten Shader kommen tokengleich heraus (für `materialtest`).

## Bekannte Prüflücken (vor der Abnahme schließen)
Bewusst erst kurz vor dem Löschen von D3D8 (Weg, Schritt 9), nicht jetzt. Die Basis-exe lässt sich jederzeit neu bauen (Commit `0e728c77d` + Patches), Referenzbilder sind also bis dahin erzeugbar.
- **Schnee** (Punkt-Sprites): umgebaut, nie im Bild geprüft. Braucht ein Replay auf einer Karte mit Schneefall.
- **Texture-Mapper außer LinearOffset und Environment** (Grid, Rotate, Sine/Step/ZigZag, Random, Classic-/WS-/Grid-Environment, Edge, Screen, BumpEnv, Matrix, Composite): seit `Get_Mapping` nie im Bild geprüft. Eine Zählung zeigte, dass die beiden Mess-Replays nur LinearOffset und Environment benutzen. Die Umstellung wurde beim Umbau automatisch Zeile für Zeile gegen die alten D3D8-Werte geprüft (Eingabe, Anzahl, projiziert), die Matrizen rechnet weiter `Calculate_Texture_Matrix`. Braucht Replays mit solchen Modellen (Kartenfund mit `draw-states.ps1` oder Zählung).
- **Wassertyp 3** (Gitter): nur per Karten-Skript `enableWaterGrid`, braucht ein eigenes Mess-Replay. Dort läuft auch das `Renderer::Set_Vertex_Shader(0)` in `W3DWater`, das kein Replay erreicht.
- **Nebel** (Nachtkarten), **Bildschirmfilter mit Kantenglättung**, **Kampagne** (zuletzt).

## Wichtige Funde aus dem bisherigen Umbau
- **Bildschirmfilter und Kantenglättung:** Mit MSAA legt das Spiel keine Bildschirmkopie an, Schwarz-Weiß/Unschärfe/Überblenden sind dann aus. In DX11 kann man das MSAA-Bild per `ResolveSubresource` in die Kopie auflösen: dann gehen Filter auch mit Kantenglättung.
- **Wassertyp 2 (Meer) ist von EA stillgelegt:** Die Wellen-Texturen werden nicht geladen, das Meer wird eine milchige Fläche. Für ein „Meer mit Spiegelung“ im Grafikmenü müsste man es neu bauen. Sein Himmel lief nach `timeGetTime`, jetzt nach `TheFramePacer->getUpdateTime()` (im Spiel gleich, bei der Aufnahme fest).
- **Mauszeiger** läuft über `Renderer::Show_Device_Cursor` usw.; unter DX11 wird er ein Windows-Cursor.
- **Vollbild** unter DX11 = randloses Fenster mit Flip-Modell (exklusives Vollbild ist dort unnötig: gleiche Latenz, sofortiges Alt+Tab).
- Behobene Fehler: `m_pBumpTexture2` war nicht vorbelegt; `TextureClass(Handle)` hielt eine Referenz auf Ebene 0 fest (die Bildschirmkopie blieb im Grafikspeicher); der Decal-Indexring ist 65532 statt 65536 (Puffer fassen höchstens 65535 Indizes).
