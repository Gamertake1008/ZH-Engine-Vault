# Zeichenzustände: was das Spiel wirklich benutzt

Teil von [[Plan/DirectX11]] (Phase 2) und [[Plan/Materialsystem]] (dort Punkt 5: „Zähl-Lauf“). Stand: 2026-12-05.

## Wozu
DirectX 11 hat keine festverdrahtete Grafik (Texturstufen, Licht, Nebel) mehr. Der DX11-Renderer muss jeden Zustand, den das Spiel über den DX8Wrapper setzt, in Shader und Pipeline-Objekte übersetzen. Bevor wir das bauen, muss klar sein, **welche Kombinationen das Spiel wirklich benutzt**. Dann kann jede einzelne gegen echtes DirectX 8 geprüft werden.

## Werkzeug
- **`ZH_DRAWSTATE_LOG=<datei>`** (Umgebungsvariable) schaltet das Protokoll ein (`WW3D2/drawstatelog.cpp`, Engine `db6000db4`).
  - Bei jedem Zeichenaufruf liest es den Zustand, den das DX8-Gerät wirklich hat, nicht die Schattenkopie des Wrappers.
  - Gleiche Kombinationen werden gezählt, die Datei wird alle 300 Bilder und beim Beenden geschrieben (die häufigste zuerst).
  - Nur Zustände, die gerade wirken, kommen in den Schlüssel (z. B. Mischfaktoren nur bei eingeschaltetem Blending).
  - **ALPHAREF und TEXTUREFACTOR sind Werte, keine Zustände.** Ausblendende Objekte zählen ALPHAREF Schritt für Schritt herunter. In DX11 ist das eine Shader-Konstante.
  - Macht das Spiel stark langsamer, nur für Mess-Läufe.
- **`scripts/renderer/draw-states.ps1`** lässt beide Mess-Replays und das Hauptmenü (ohne Replay, 900 Frames) laufen und schreibt `union.txt` nach `%LOCALAPPDATA%\ZH-Engine\drawstates`.
- Ergebnis vom 2026-12-05: [[Messungen/zeichenzustaende-2026-12-05.txt]]

## Ergebnis 2026-12-05
- **96 Kombinationen** bei 3,9 Mio. (`messung1.rep`) + 7,5 Mio. (`messung-wasser.rep`) Zeichenaufrufen + Hauptmenü. Die Liste ist klein, der Umbau ist also gut prüfbar.
- **Texturstufen-Operationen** (Festfunktion, höchstens 2 Stufen):
  - Farbe: `SELECTARG1(TEXTURE)`, `SELECTARG2(DIFFUSE)`, `MODULATE(TEXTURE,DIFFUSE)`, `MODULATE(TEXTURE,CURRENT)`, `SELECTARG2(CURRENT)`.
  - Alpha: dieselben.
  - Einziger Sonderfall: Graustufen-Bilder der Oberfläche (`render2d.cpp`, ausgegraute Knöpfe/Bilder; dasselbe Muster im Schwarz-Weiß-Filter): Stufe 0 `MULTIPLYADD(TFACTOR.a, TEXTURE, TFACTOR.a)`, Stufe 1 `DOTPRODUCT3(CURRENT, TFACTOR)`.
- **Eigene Shader:**
  - Pixel-Shader: `terrainnoise2.pso` (Gelände, 4 Texturen), `roadnoise2.pso` (Straßen), `WaterTrapezoid` (Wasser).
  - Vertex-Shader: `Trees.vso` (Bäume).
  - Diese brauchen je ein HLSL-Gegenstück mit demselben Namen.
- **Erzeugte Texturkoordinaten:** `CAMERASPACEPOSITION` + Texturmatrix `COUNT2` (Wolkenschatten, Rauschen, Licht-/Schattenkarten) und `CAMERASPACEREFLECTIONVECTOR` (Spiegelung).
- **Mischmodi:**
  - Alpha (`SRCALPHA/INVSRCALPHA`)
  - Additiv (`ONE/ONE`)
  - Multiplikativ (`ZERO/SRCCOLOR`)
  - Vormultipliert (`ONE/INVSRCALPHA`)
  - Ziel-Alpha (`DESTALPHA/INVDESTALPHA`, Wasser)
  - `DESTCOLOR/ZERO` (Schattenfläche)
- **Stencil:**
  - Schattenvolumen: `GREATEREQUAL` + `INCR` / `DECRSAT`, Farbe aus.
  - Abdunkeln: `LESSEQUAL` bzw. `EQUAL`.
  - Objekte schreiben: `ALWAYS/REPLACE`.
- **Licht:** nur zwei Varianten: Materialfarben, oder Diffus+Ambient aus der Vertexfarbe (`COLOR1`). Kein Glanzlicht, `LOCALVIEWER` an.
- **Alpha-Test** immer `GREATEREQUAL`, Schwelle 0x60 oder ausblendend tiefer.
- **Texturformate:** DXT1, DXT5, A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4. Render-Ziele sind nicht im Bild.
- **Vertex-Formate (FVF):** 8 Stück (`0x2, 0x12, 0x44, 0x112, 0x142, 0x152, 0x242, 0x252`).
- **Kein Nebel** und keine Schnee-Punkte in diesen Läufen.

## Was die Läufe NICHT abdecken (vor der Abnahme nachholen)
- **Nebel:** Karten mit Nebel, z. B. Nachtkarten.
- **Fallender Schnee:** Punkt-Sprites. Der Lauf bestätigt, dass in `messung-wasser.rep` kein Schnee fällt, siehe [[Offene-Fragen]].
- **Andere Wassertypen und Effekte:** `WaterRiver`, `WaterReflection`, Bildschirmfilter, Smudge.
- **Kampagne/Zwischenszenen, niedrige Detailstufen:** Ohne Pixel-Shader nimmt das Gelände mehrere Durchgänge mit Festfunktion. **Vorerst zurückgestellt** (2026-12-05: Kampagne spielt kaum jemand).
- **Grundsatz:** Der DX11-Renderer setzt die Festfunktion **vollständig** um (alle Operationen und Argumente, 8 Stufen). Die Liste bestimmt, **was zuerst und am gründlichsten gegen DirectX 8 geprüft wird**. Sie begrenzt nicht, was gebaut wird.

## Übersetzer „DX8-Zustand → DX11“ (2026-12-05, Engine `7e1d199d5`)
- **`Render/FixedFunction.h/.cpp`** (`core_render`):
  - `FixedFunctionState` hält die Werte, wie ein D3D8-Gerät sie hält: Render-States, Texturstufen-States, Texturmatrizen und welche Stufe eine Textur hat. Der Konstruktor setzt die D3D8-Startwerte.
  - Daraus entstehen: Pipeline-Zustand (Mischen, Tiefe, Stencil, Culling, ZBIAS), `Material.hlsl`-Konstanten, Texturkoordinaten-Konstanten, Licht-Schalter und ein Sampler pro Stufe.
- **`Material.hlsl`** rechnet jetzt **alle** D3DTOP-Operationen und D3DTA-Argumente (mit COMPLEMENT/ALPHAREPLICATE) und hat eine zweite Pixel-Shader-Variante für `SHADEMODE FLAT` (Farben nicht interpoliert, wie D3D8 die Farbe der ersten Ecke).
- **Prüfung:** `materialtest --scene drawstates` (ctest `drawstates_d3d8_vs_d3d11`):
  - 58 Kacheln, jede mit rohem D3D8-Zustand und über den Übersetzer gezeichnet: **0 abweichende Pixel**.
  - Abgedeckt: die geloggten Stufen-Kombinationen inkl. Graustufen (MULTIPLYADD+DOTPRODUCT3), 6 Mischmodi inkl. Ziel-Alpha, Alphatest, ZFUNC, Culling, Farbmaske, Stencil (Objekte schreiben + Schattenvolumen mit Abdunkeln), erzeugte Texturkoordinaten, Licht (Material / COLOR1), gemischte MIN/MAG-Filter, FLAT, ZBIAS.
  - Die D3D8-Seite dieser Szene benutzt wie das Spiel einen Backbuffer mit Alpha (A8R8G8B8), sonst ist Ziel-Alpha nicht prüfbar.

### Was die Messung über D3D8 ergab (nicht in der Doku, auf dieser Grafikkarte gemessen)
- **Stufe ohne Textur:** Liest die **Farb**-Operation die Textur, ist die ganze Stufe aus (wie COLOROP DISABLE). Auf Stufe 0 heißt das: nur Vertexfarbe, die Kaskade endet dort. Liest nur die **Alpha**-Operation die Textur, liest sie 0. Argumente, die die Operation gar nicht benutzt (z. B. ARG1 bei SELECTARG2), zählen nicht.
  - Das Spiel hat beides: `S0 SELECTARG1(TEXTURE) tex=none` und viele `S1 MODULATE(TEXTURE,CURRENT) tex=none`.
- **ALPHAOP DISABLE neben aktiver Farb-Operation:** Stufe 0 ergibt Alpha 1, spätere Stufen reichen das bisherige Alpha weiter. Kommt im Spiel bei Schattenvolumen (Farbe aus) und beim Graustufen-Bild (Stufe 1) vor.
- **ZBIAS:** pro Stufe **2 Einheiten des D24-Tiefenpuffers + 0,15 × Tiefensteigung**. Gemessen mit schrägen Abziehbildern; in DX11 `DepthBias = -2·ZBIAS`, `SlopeScaledDepthBias = -0,15·ZBIAS`. Das Spiel benutzt ZBIAS 8 (Wasserspuren, `dx8renderer.cpp`).
  - Achtung: Wie stark ZBIAS wirkt, hängt in D3D8 vom Treiber ab. Auf einer anderen Grafikkarte kann das Original anders aussehen; Ziel ist „gleich wie das Original auf diesem Rechner“.
- **MIN/MAG-Filter:** Siehe [[Technik-Fallen]] (MaxLOD).

### Noch offen am Übersetzer
- Tabellen-Nebel ist eingebaut, aber nicht gegen D3D8 geprüft. Vertex-Nebel mit Pixel-Shader ist geprüft (Szene `shaders`).
- Punkt-Sprites (Schnee), Wireframe/FILL_POINT.

## Spiel-Shader (2026-12-05, Engine `bf5a5eaae`)
- `Render/LegacyShader` übersetzt den D3D8-Bytecode der Spiel-Shader zur Ladezeit in HLSL. Der Bytecode kommt aus `.pso`/`.vso` und den Token-Feldern in `W3DWater.cpp`. Also laufen Mod-Shader genauso.
- Szene `materialtest --scene shaders` (34 Kacheln, ctest `shaders_d3d8_vs_d3d11`):
  - alle 17 Pixel-Shader des Spiels und 6 Test-Shader
  - Alpha-Test, Vertex-Nebel, FLAT und Blending mit Pixel-Shader
  - Trees.vso (mit und ohne Pixel-Shader), wave.vso, wave_alpha.vso und MotionBlur.vso
  - Abweichung zu D3D8: höchstens 1 Farbstufe an ~200 Pixeln, nur bei `texbem`; alles andere 0.
  - Die Wasser-Shader sind dabei, auch wenn die Mess-Läufe sie nicht zeigten.

### Was die Messung über D3D8-Shader ergab
- **texbem tN** nimmt die Bump-Matrix der Stufe N, aber **transponiert** gegenüber der Festfunktion `BUMPENVMAP`: u' = u + M00·du + M01·dv, v' = v + M10·du + M11·dv. Gemessen mit einer anderen, unsymmetrischen Matrix je Stufe.
- **oFog**, das ein Vertex-Shader nicht schreibt, ist 0. Bei eingeschaltetem Nebel wird alles voll eingenebelt.
- **texcoord** (ps): Komponenten, die die Stufe nicht ausgibt, sind 0. Gibt eine Stufe nur (u, v) aus, ist Blau also 0, nicht 1. Material.hlsl gibt deshalb nur noch COUNTn bzw. die Größe des Koordinatensatzes weiter, den Rest auf 0.
- **Wertebereich:** `MaxPixelShaderValue` = FLT_MAX. Zwischenwerte im Pixel-Shader werden nicht auf [-1, 1] begrenzt (gemessen mit `range.pso`/`range4.pso`).
- **mov a0.x** rundet ab (floor): Index 0,6 → 0, 2,5 → 2.
- **dp3** darf in ps.1.1 nicht nur Alpha schreiben, sonst lehnt D3D8 den Shader ab.
- Treiber meldet PixelShaderVersion 1.4.

## FixedFunctionRenderer (2026-12-05, Engine `dfc6a2111`)
- `Render/FixedFunctionRenderer` ist der Zeichenweg, an den der DX8Wrapper unter DX11 andockt.
  - **Eingabe pro Zeichenaufruf:** D3D8-Zustand (`FixedFunctionState`), Welt-, Sicht- und Projektionsmatrix, Material, Licht, bis zu 4 Texturen, optional übersetzte Shader (`LegacyShaderObject`).
  - **Ergebnis:** Pipeline, Konstantenpuffer, Texturen und Sampler sind gebunden. Der Aufrufer setzt nur noch Vertex- und Indexpuffer und zeichnet.
  - **Caches:** Pipelines und Sampler werden nach ihrem Inhalt zwischengespeichert, Shader einmal übersetzt. Die FLAT-Variante entsteht erst bei Bedarf.
- `materialtest` zeichnet drawstates und shaders darüber. Das Bild ist unverändert (drawstates 0 Pixel Abweichung). drawstates braucht 28 statt 81 Pipelines und 6 statt 324 Sampler je Bild.

## Nächster Schritt: DX8Wrapper unter DX11
Der Wrapper hält schon alles, was der Renderer braucht:
- `RenderStates[256]` und `TextureStageStates[stufe][32]`
- `DX8Transforms`
- Licht (`D3DLIGHT8`), Material und Shader-Handles

Das entspricht fast 1:1 dem `FixedFunctionState`. DirectX 8 ruft er selbst nur noch an etwa 70 Stellen auf (`dx8wrapper.cpp`/`.h`, `DX8Backend.cpp`).

Reihenfolge:
1. **Ressourcen-Klassen hinter Renderer-Handles** (anfangs 190 Stellen, `count-d3d8.py`; Logik bleibt in einer Fassung, das Backend entscheidet D3D8 oder D3D11):
   - ✅ `VertexBufferClass`, `IndexBufferClass` → `RenderBuffer` (Engine `cae7fffb5`, 190 → 170)
   - ✅ `SurfaceClass` → `RenderSurface` (Engine `cc715ebe1`, 170 → 145)
   - ✅ `TextureClass`, `ZTextureClass`, Cube/Volume, Textur-Lader, `MissingTexture`, `ddsfile` → `RenderTexture` (Engine `2f05e7cd2`, 145 → 0)
   - ✅ Objekte für die DX11-Fassung: `Render/DeviceResources` (Engine `c5cc0d80e`, 431 Fälle gleich mit D3D8)
   - ✅ **Entscheidung 2026-12-05:** statt `DX11Backend.cpp` und `#ifdef`s im Wrapper eine eigene D3D8-Implementierung auf DX11, `core_d3d8on11` (siehe [[DirectX11]]). Ressourcen und Gerätezustand sind fertig (Engine `5e8aa3440`). Die Punkte 2 und 3 unten laufen deshalb innerhalb dieser Schicht, der Wrapper bleibt unverändert.
2. **Build-Schalter für DX11.** Die ~70 Geräteaufrufe des Wrappers bekommen eine DX11-Fassung:
   - Zustände sammeln in den vorhandenen Tabellen
   - beim Zeichnen `FixedFunctionState` füllen → `FixedFunctionRenderer::apply` → zeichnen
3. **Gerät und Fenster:** Swapchain, Present, Größenänderung/Vollbild, Render-Targets, Bildschirmkopie, Gamma, Mauszeiger (als Windows-Cursor).
4. **Prüfen:** Replay-Bildvergleich DX8-exe gegen DX11-exe (`port-check.ps1`).

- **Kampagne ist vorerst nicht wichtig** (spielt kaum jemand; Wunsch vom 2026-12-05). Ihre Lücken (Zwischenszenen, niedrige Detailstufen) kommen ans Ende.

## Früher geplant (überholt)
- Der Plan vom Vormittag (Übersetzer vom rohen Zustand aus, jede geloggte Kombination in `materialtest` gegen DX8) ist umgesetzt, siehe „Übersetzer“ oben. Die Szene prüft die geloggten Kombinationen nach Art (Stufen, Mischen, Stencil …), nicht jede der 96 Zeilen einzeln: Viele Zeilen unterscheiden sich nur im Texturformat oder Vertex-Format, und die sind in den Szenen `textureformat` und `vertexformat` geprüft.
