# Material-Shader in W3D-Begriffen (gebaut 2026-12-05)

**Stand:** gebaut und gegen echtes D3D8 geprüft (Engine `097d5c417`, Alpha-Schwelle `ec7a7f400`). Ergebnisse in Abschnitt 7.

Teil von [[Plan/DirectX11]]. Das ist der Shader, mit dem das Spiel unter DX11 alle normalen Oberflächen zeichnet (Modelle, Einheiten, Gebäude, Partikel, Oberfläche). Der alte Nachbau der D3D8-Texturstufen (`FixedFunction.hlsl` in `core_render_check`) ist nur das Prüfwerkzeug, gegen das dieser Shader verglichen wird.

**Grundlage:** ganz gelesen: `shader.cpp`, `vertmaterial.cpp`, `mapper.cpp`/`.h`, `matrixmapper.cpp`/`.h`, der Licht-Teil von `dx8wrapper.cpp` (`Set_Light`, `Set_Light_Environment`, Grundzustände), `lightenvironment.cpp`/`.h` (GeneralsMD). Dazu die gemessenen D3D8-Regeln aus [[Wissen/D3D8-Verhalten]], die für den pixelgleichen Vergleich gelten.

## Eigenheiten von `ShaderClass` (müssen exakt so bleiben, alle Assets sind damit gebaut)
- **Quell-Mischfaktor 3** heißt `SRCBLEND_ONE_MINUS_SRC_ALPHA`, wird aber als **DESTCOLOR** gemischt (`srcBlendLUT`). Wir übernehmen das Verhalten, nicht den Namen.
- **Alpha-Test:** Vergleich „≥“, Schwelle 0x60 (96/255). **Beim Ausblenden** (Alpha-Override ≠ 1, `dx8renderer.cpp`) setzt die Engine die Schwelle auf int(0x60 · Override) und danach wieder 0x60. Die Schwelle ist darum eine Eingabe (`alphaReference`), kein fester Wert. Der Sonderfall für invertiertes Alpha im Code wird nie erreicht.
- **Detail-Funktionen SUB, SUBR, BLEND** rechnen anders als die Kommentare in `shader.h` sagen (Formeln unten). Maßgeblich ist der Code.
- `GRADIENT_MODULATE2X` prüft die falsche Fähigkeits-Konstante, ergibt auf jeder heutigen Karte trotzdem MODULATE2X.
- `Get_Depth_Compare()` hat einen Klammerfehler (`&` vor `>>`), wirkt nur zufällig richtig (Verschiebung 0).
- Tiefenvergleich: D3D-Wert = Engine-Wert + 1. Culling-Richtung kann global umgedreht werden (`Invert_Backface_Culling`, für Spiegelungen).
- **Entfällt ersatzlos:** der Voodoo3-Sonderweg (3dfx) und N-Patches (Hardware-Tessellierung von 2001); keine heutige Karte nimmt diese Wege.

## Leitgedanke

Der Shader liest die **W3D-Beschreibung** einer Oberfläche: `ShaderClass` (Farbrechnung, Nebel, Alpha-Test, Glanz), `VertexMaterialClass` (Materialfarben, Licht an/aus, Farbquellen), Textur-Mapper je Stufe und die Lichter. Er kennt **keine** Texturstufen, keine `D3DTOP_*`, keine `D3DTA_*`, keine `D3DTSS_*`. Jede Formel steht direkt als HLSL da, so wie die Oberfläche im Original aussieht.

Die Zustände, die kein Shader sind (Tiefe, Mischen, Farbmaske, Culling), gehen als Pipeline-Zustand an die RHI.

## 1. Farbrechnung im Pixel-Shader (aus `ShaderClass::Apply`)

Bezeichnungen: **T0** = Textur Stufe 0, **T1** = Textur Stufe 1 (Detail), **D** = Vertex-Diffus (nach Licht), **S** = Vertex-Glanz (nach Licht). Jede Rechnung ist gesättigt (0…1).

**Primärverlauf** (`PRIGRADIENT`, nur mit `TEXTURING_ENABLE`):

| Wert | Farbe | Alpha |
|---|---|---|
| `DISABLE` | T0 | T0.a |
| `MODULATE` (auch jeder ungültige Wert) | T0·D | T0.a·D.a |
| `ADD` | T0+D | T0.a·D.a |
| `MODULATE2X` | 2·T0·D | T0.a·D.a |
| `BUMPENVMAP` | D | 1 |
| `BUMPENVMAPLUMINANCE` | D | 1 |

Ohne Texturierung (`TEXTURING_DISABLE`): Ergebnis D, keine Detailstufe.

**Detailfarbe** (`DETAILCOLOR`; L = bisheriges Ergebnis, O = T1):
DETAIL = O · SCALE = L·O · INVSCALE = O+L−O·L · ADD = L+O · **SUB = O−L** · **SUBR = L−O** · **BLEND = lerp(L, O, O.a)** · DETAILBLEND = lerp(L, O, L.a) · ADDSIGNED = L+O−0,5 · ADDSIGNED2X = 2·(L+O−0,5) · SCALE2X = 2·L·O · MODALPHAADDCOLOR = L.rgb + L.a·O.rgb.
(Fett: weicht von den Kommentaren in `shader.h` ab, der Code gilt.)

**Detail-Alpha** (`DETAILALPHA`): DETAIL = O.a · SCALE = L.a·O.a · INVSCALE = O.a+L.a−O.a·L.a.
Ist nur die Farbe an, bleibt Alpha = L.a; ist nur Alpha an, bleibt die Farbe = L.

**Bump** (`BUMPENVMAP…`): T0 ist eine vorzeichenbehaftete du/dv-Textur. Die UV der Detailstufe wird um (du, dv) × Bump-Matrix verschoben. Die Bump-Matrix kommt vom `BumpEnvTextureMapperClass` der Stufe 0 (c·Skala, −s·Skala; s·Skala, c·Skala, drehend über die Zeit), sonst Einheitsmatrix (Startzustand). Bei `…LUMINANCE` wird T1.rgb mit sat(T0.b·Skala + Versatz) multipliziert.
- **Eigenheit, gemessen:** Die Engine setzt Luminanz-Skala/-Versatz (1/0) auf Stufe **1**, D3D8 liest sie aber von Stufe 0 (bleibt 0/0). Im Original ist das Detail bei `…LUMINANCE` darum **immer schwarz**. `W3DMaterial` bekommt Skala/Versatz der Stufe 0 (`bumpLuminance`, Vorgabe 0/0) und zeigt dasselbe.

**Fehlende Textur** (Textur `nullptr`, z. B. `WW3D::Enable_Texturing(false)` in `W3DScene`; gemessene D3D8-Regel):
- Stufe 0 fehlt → Ergebnis D, die Detailstufe entfällt.
- Stufe 1 fehlt → Detailfarbe entfällt. Ist nur Detail-**Alpha** an, liest die fehlende Textur als 0.
- **Bump ohne Stufe 0:** Die Bump-Rechnung bleibt an, du/dv = 0 (keine Verschiebung), das Detail läuft normal.
- **Bump ohne Stufe 1:** in D3D8 undefiniert (Treiber-Müll, kommt in keinem gemessenen Replay vor). `W3DMaterial` lässt das Detail weg wie bei jeder fehlenden Detailtextur.

**Danach in dieser Reihenfolge:**
1. **Alpha-Test** (`ALPHATEST_ENABLE`): verwerfen, wenn Alpha < Schwelle/255 (0x60, beim Ausblenden tiefer).
2. **Glanz** (`SECONDARY_GRADIENT_ENABLE`): Farbe = sat(Farbe + S.rgb).
3. **Nebel** (nur wenn `FOG_*` ≠ DISABLE **und** der Szenen-Nebel an ist): Farbe = lerp(Nebelfarbe, Farbe, f). `FOG_ENABLE` = Szenen-Nebelfarbe, `FOG_SCALE_FRAGMENT` = Schwarz, `FOG_WHITE` = Weiß.

**Einfärben** (`WW3D::Enable_Coloring`, nur `W3DScene` für Drahtgitter-Umrisse verdeckter Einheiten): Licht aus, Farbe und Alpha = feste Farbe. **Eigenheit:** `Enable_Coloring(0xff008000)` wirft die übergebene Farbe weg, sichtbar wird der zuletzt gesetzte Texturfaktor (nach Gerätestart 0). Gehört zum Szenen-Durchgang (`RenderStateDesc`), nicht ins Material. Wird beim Lesen von `W3DScene` festgelegt.

## 2. Pipeline-Zustand (aus `ShaderClass::Apply`, kein Shader)

- **Mischen:** Quelle {ZERO, ONE, SRCALPHA, **DESTCOLOR** (Wert 3, heißt `ONE_MINUS_SRC_ALPHA`)}, Ziel {ZERO, ONE, SRCCOLOR, INVSRCCOLOR, SRCALPHA, INVSRCALPHA}. Mischen an, wenn Quelle ≠ ONE oder Ziel ≠ ZERO. `COLOR_WRITE_DISABLE` → Quelle ZERO, Ziel ONE.
- **Tiefe:** Vergleich = Engine-Wert + 1 (D3D-Zählung), Schreiben laut `DEPTH_WRITE`.
- **Culling:** an = im Uhrzeigersinn weg (umgedreht bei `Invert_Backface_Culling`), aus = keins.
- Die Kombinationen sind wenige und fest: Pipeline-Objekte werden bei Bedarf gebaut und zwischengespeichert (Schlüssel = diese Bits).

## 3. Licht im Vertex-Shader

**Woher die Lichter kommen** (alles im Spiel, nichts davon ist D3D8):
1. **`LightEnvironmentClass`** (fast alle Modelle, Gelände): bis zu 4 Lichter, nach Beitrag sortiert, plus Szenen-Umgebungslicht (`Get_Equivalent_Ambient`, auf 0…1 begrenzt). Jedes Licht ist
   - **Richtung**: Weltrichtung zum Licht, Diffus; Glanz weiß nur bei Licht 0, sonst schwarz; kein Umgebungsanteil.
   - **Punkt** (`isPointLight`): Mitte, Diffus, Umgebungsanteil, Reichweite = äußerer Radius, Abschwächung 1 / (1 + (0,1/innerer Radius)·d + (8/äußerer Radius²)·d²). Gleiche Radien → linearer Anteil 0.
   - Aus `Set_Light_Environment`. Schwache Punkt-/Spotlichter hat die Lichtumgebung schon auf der CPU in Umgebungslicht umgerechnet, Spots kommen dort nie als Spot an.
2. **Sortier-Renderer** (`sortingrenderer.cpp`): merkt sich beim Einsortieren die Lichter und setzt sie vor dem Zeichnen wieder (`Renderer::Set_Light`/`Clear_Light`), nur bis zum ersten ausgeschalteten Licht. Ein einzelnes `LightClass`-Licht setzt niemand mehr (die Aufrufe in `scene.cpp` und `W3DWater` waren toter Code und sind gelöscht). **Spot entfällt** ([[Entscheidungen]]); Punkt bleibt, weil die Lichtumgebung ihn braucht.
3. **Szenen-Umgebung** direkt gesetzt: `Renderer::Set_Ambient` aus `WW3D::Render` und `W3DScene` (Umgebungslicht der Szene).

**Formel** (bleibt exakt, sie ist das Aussehen des Spiels; Rechnung im Kameraraum):
Diffus = sat(E + A·(Umgebung + Σ Lichtumgebung·Abschw.) + Dm·Σ Diffus·max(N·L, 0)·Abschw.), Alpha = Dm.a.
Glanz (nur bei `SECONDARY_GRADIENT_ENABLE`) = sat(Sm·Σ Glanz·(N·H)^Stärke·Abschw.), H = normalize(V + L), V = Richtung zur Kamera („lokaler Betrachter“ ist immer an).
Punktlicht außerhalb der Reichweite trägt nichts bei, auch keinen Umgebungsanteil.

**Material** (`VertexMaterialClass`): Umgebung, Diffus, Glanz, Eigenleuchten, Glanzstärke. Umgebung/Diffus/Eigenleuchten dürfen aus Vertexfarbe 1 oder 2 kommen (`Set_*_Color_Source`), Glanz immer aus dem Material. Fehlt die Vertexfarbe im Format: Vertex-Diffus weiß, Vertex-Glanz schwarz, eine Farbquelle „Vertex“ fällt auf die Materialfarbe zurück.
**Licht aus** (`UseLighting` false, auch `Apply_Null`, Einfärben): D = Vertexfarbe 1, S = Vertexfarbe 2.
**Normalen** werden normalisiert, wenn das Objekt skaliert ist (`Get_ObjectScale() != 1`, `dx8renderer.cpp`, `Renderer::Set_Normalize_Normals`), sonst nicht.
**Ohne Wirkung:** die Material-Flags `DEPTH_CUE` und `COPY_SPECULAR_TO_DIFFUSE` werden gesetzt, aber nirgends gelesen.

**Neutraler Begriff im Spielcode: `RenderLightDesc`** (`Renderer.h`, statt `D3DLIGHT8`): Art {Richtung, Punkt}, Diffus, Glanz, Umgebung, Position und Leuchtrichtung **in Weltkoordinaten**, Reichweite, Abschwächung (konstant, linear, quadratisch). Die Regeln oben stehen einmal in `LightEnvironmentClass::Get_Render_Light`. Der DX8-Kern speichert `RenderLightDesc` im Zustand und macht erst beim Anwenden `D3DLIGHT8` daraus (`To_D3D_Light`). Das DX11-Backend übernimmt `RenderLightDesc` Feld für Feld in `RenderLight`/`LightSet` von `W3DMaterial.h` (`LightSet` = Szenen-Umgebung + bis zu 4 Lichter), genau wie beim Material.

## 4. Texturkoordinaten im Vertex-Shader (aus den Mappern)

Jeder W3D-Mapper ist **zwei Dinge**: eine **Eingabe** und eine **Matrix** (`Calculate_Texture_Matrix`, reine W3D-Rechnung mit `Matrix4x4`, inklusive der ganzen Zeit-Logik). Nur `Apply()` übersetzt das heute in D3D8-Zustände.

| Eingabe | Mapper |
|---|---|
| Vertex-UV (Satz `UVSource`), als (u, v, 1, 0) | ohne Mapper (Einheitsmatrix), Scale, LinearOffset, Grid, Rotate, SineLinearOffset, StepLinearOffset, ZigZagLinearOffset, Random, BumpEnv |
| Normale im Kameraraum (x, y, z, 1) | ClassicEnvironment, WSClassicEnvironment, GridClassicEnvironment, GridWSClassicEnvironment, Edge (ohne `UseReflect`), Matrix `NORMAL_GRADIENT` |
| Reflexionsvektor im Kameraraum | Environment, WSEnvironment, GridEnvironment, GridWSEnvironment, Edge (mit `UseReflect`) |
| Position im Kameraraum | Screen, Matrix `ORTHO`/`PERSPECTIVE`/`DEPTH_GRADIENT`, CompositeMatrix |

Rechnung: UV = (Zeile 0 · Eingabe, Zeile 1 · Eingabe). **Projiziert** (Screen, Matrix `PERSPECTIVE`): geteilt durch Zeile 2 · Eingabe, **pro Pixel**.
- Die Matrizen sind so gebaut, dass der Versatz in der **dritten** Spalte steht („since its 2D“): Darum hat die Vertex-UV die 1 an dritter Stelle. Das ist Teil der Mapper-Definition und bleibt so.
- Reflexion = E − 2(N·E)N, E = normalize(Position im Kameraraum).
- **Eigenheit `ScreenMapperClass`:** Sie nimmt die Projektionsmatrix und erwartet laut Kommentar die Teilung durch w. Bei 3 Komponenten wird aber durch die **dritte** (Clip-z) geteilt. Für pixelgleich genau so übernehmen. `MatrixMapperClass` `PERSPECTIVE` legt w selbst in Zeile 2 und ist richtig.
- **Gebaut:** `TextureMapperClass::Get_Mapping(uv, MappingStruct&)` liefert Eingabe, UV-Satz, projiziert, Matrix und (nur BumpEnv) die Bump-Matrix; `mapper.cpp` ist D3D-frei. Das DX8-Backend baut daraus die alten Stufen-Zustände (`DX8Wrapper::Apply_Texture_Mapping`), das DX11-Backend übernimmt es Feld für Feld in `TextureMapping`. Der Mapper wirkt auf **seine eigene Stufe** (`Get_Stage`).

## 5. Nebel und Rasterung

- Linearer Vertex-Nebel: f = sat((Ende − Abstand)/(Ende − Start)). Abstand = Entfernung zur Kamera (Bereichsnebel; auf heutigen Karten immer an). Gemessen gleich mit D3D8 (`RANGEFOGENABLE` an).
- **Pixelmitten wie D3D8** sind eine Rasterregel des ganzen Backends, nicht des Materials: Das DX11-Backend legt den Viewport-Ursprung auf (0,5 / 0,5), an genau einer Stelle. Gemessen bitgleich mit der Verschiebung im Shader ([[Entscheidungen]], halber Pixel). Der Material-Shader selbst verschiebt nichts.

## 6. Aufbau im Code

- **`core_render`**: `Include/Render/W3DMaterial.h`, `Source/W3DMaterial.cpp`, `Shaders/W3DMaterial.hlsl`. Kompiliert beim Bauen mit `fxc` (`rhi_add_shader`, mit `DEFINES` für Varianten), kein Laufzeit-Compiler.
- `core_render` hängt nicht von WW3D2 ab. Darum eigene Beschreibungen **mit den W3D-Namen und -Werten** (`namespace render::w3d`: Bit-Aufbau von `ShaderClass`):
  - `W3DMaterialDraw`: Shader-Bits, Alpha-Schwelle, Welt/Ansicht/Projektion, Normalen normieren, welche Vertexfarben es gibt, `MaterialColors` (VertexMaterial), `LightSet`, `TextureMapping` je Stufe (Eingabe, UV-Satz, projiziert, Matrix), welche Texturen da sind, Nebel, Bump-Matrix und -Luminanz.
  - `w3dMaterialConstants` macht daraus die zwei Konstantenpuffer (Vertex b0, Pixel b1); `materialPipelineState` den Pipeline-Zustand aus Abschnitt 2.
  - Das DX11-Backend füllt `W3DMaterialDraw` aus `ShaderClass`/`VertexMaterialClass`/Mapper durch Feld-für-Feld-Übernahme. `VertexMaterialClass` liefert dafür `Peek_Colors()` (Diffus, Umgebung, Glanz, Eigenleuchten, Stärke; Opazität = Diffus-Alpha), `Get_Lighting()`, die drei Farbquellen, `Get_UV_Source(stufe)` und `Peek_Mapper(stufe)`, alles `const` und ohne D3D8; vom Mapper kommt `Get_Mapping` (einmal je Anwenden, er zählt die Zeit weiter). Das Einfärben (`WW3D::Is_Coloring_Enabled`) schaltet das Licht aus, wie im DX8-Kern (`DX8Wrapper::Apply_Vertex_Material`).
- **Eingangs-Signatur:** die feste Signatur aus `VertexFormat` (Position, Normale, 2 Farben, 8 UV-Sätze; fehlende Werte aus dem Vorgabe-Puffer). Ein Shader für alle Formate.
- **Vor-transformierte Eckpunkte (XYZRHW)** gehören nicht in den Material-Shader: Sie werden in den Effekten (Oberfläche, Bildschirm) gezeichnet.
- **Verzweigung statt Varianten**, mit einer Ausnahme: Die Auswahl (Primärverlauf, Detail, Mapper-Eingabe, Lichtart) ist je Zeichenaufruf gleich, also einheitliche Verzweigungen. **Alpha-Test ist eine eigene Variante** (`ALPHA_TEST`, [[Entscheidungen]]): `discard` schaltet den frühen Tiefentest ab, darum enthält nur diese Variante `discard`. `[earlydepthstencil]` ist verboten (würde Tiefe schreiben, bevor der Test verwirft). Weitere Varianten nur, wenn eine Messung mit dem fertigen Backend es zeigt.

## 7. Prüfung

`materialtest --api w3d` zeichnet jede Szene mit `W3DMaterial`, `--api d3d8` mit **echtem D3D8** (alte Stufen-Umsetzung). Mit `--w3d` zeichnen beide Seiten nur, was es in W3D-Begriffen gibt. ctest: `{material,lighting,texcoord,w3d}_d3d8_vs_w3d`.
- Szene `w3d` (eigens dafür): fehlende Texturen, Bump/Bump-Luminanz, ungültige Bit-Werte, Alpha-Test nach Detail und mit Glanz, **Ausblenden** (Schwelle 48, 28 mit Alphablend, 0), Nebelarten ohne Textur.

| Szene | W3D gegen echtes D3D8 (ohne Toleranz) |
|---|---|
| `material` | 1 Pixel, höchstens 1 Stufe |
| `lighting` | 2 Pixel, höchstens 1 Stufe |
| `texcoord` | 0,3 %, höchstens 1 Stufe |
| `w3d` | 0,049 %, höchstens 2 Stufen |
| `mipfilter` | 202 Pixel, höchstens 1 Stufe (nur 16-Bit-Formate) |

Die Reste sind Rundung der Grafikkarte (Festfunktion gegen Shader), keine Regel. **Trilinear** (Mip-Filter LINEAR auf einer Stufe, `W3DMaterialDraw::trilinear`) mischt der Shader die zwei Mip-Stufen selbst (`sampleStage` in `W3DPixel.hlsli`), weil der D3D11-Treiber anders mischt als D3D8 ([[Wissen/D3D8-Verhalten]], Texturfilter). Die drei Ausblend-Kacheln sehen deutlich verschieden aus (bei 0x60 verschwindet die Kachel ganz), ein fester Wert fiele also sofort auf.
Die Position rechnet der Shader mit einer Matrix `worldViewProjection`, die die CPU als `(Welt·Ansicht)·Projektion` bildet (wie D3D8, [[Wissen/D3D8-Verhalten]]); `worldView` bleibt für Licht, Mapper und Nebel. Im Spiel (Weg 6f): 9 Prüf-Replays DX8 gegen DX11 mit derselben Rundung wie hier, Einzelheiten in [[Plan/DirectX11]].

## Offen
- Einfärben und Texturierung-aus gehören zu `W3DScene`-Durchgängen: beim Lesen von `W3DScene` festlegen.
