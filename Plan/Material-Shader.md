# Material-Shader in W3D-Begriffen (Entwurf 2026-12-05)

Teil von [[Plan/DirectX11]]. Das ist der Shader, mit dem das Spiel unter DX11 alle normalen Oberflächen zeichnet (Modelle, Einheiten, Gebäude, Partikel, Oberfläche). Der alte Nachbau der D3D8-Texturstufen (`FixedFunction.hlsl` in `core_render_check`) ist nur das Prüfwerkzeug, gegen das dieser Shader verglichen wird.

**Grundlage:** ganz gelesen: `shader.cpp`, `vertmaterial.cpp`, `mapper.cpp`/`.h`, `matrixmapper.cpp`/`.h`, der Licht-Teil von `dx8wrapper.cpp` (`Set_Light`, `Set_Light_Environment`, Grundzustände), `lightenvironment.cpp`/`.h` (GeneralsMD). Dazu die gemessenen D3D8-Regeln aus [[Wissen/D3D8-Verhalten]], die für den pixelgleichen Vergleich gelten.

## Eigenheiten von `ShaderClass` (müssen exakt so bleiben, alle Assets sind damit gebaut)
- **Quell-Mischfaktor 3** heißt `SRCBLEND_ONE_MINUS_SRC_ALPHA`, wird aber als **DESTCOLOR** gemischt (`srcBlendLUT`). Wir übernehmen das Verhalten, nicht den Namen.
- **Alpha-Test:** Schwelle fest 0x60 (96/255), Vergleich „≥“. Der Sonderfall für invertiertes Alpha im Code wird nie erreicht.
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
- **Eigenheit, prüfen:** Die Engine setzt Luminanz-Skala/-Versatz (1/0) auf Stufe **1**, D3D liest sie aber von der Stufe mit der Bump-Rechnung (Stufe 0, Vorgabe 0). Dann wäre `…LUMINANCE` im Original immer schwarz im Detail. Die Prüf-Bibliothek liest Stufe 0. Mit `materialtest` gegen echtes D3D8 bestätigen.

**Fehlende Textur** (Textur `nullptr`, z. B. `WW3D::Enable_Texturing(false)` in `W3DScene`; gemessene D3D8-Regel):
- Stufe 0 fehlt → Ergebnis D, die Detailstufe entfällt.
- Stufe 1 fehlt → Detailfarbe entfällt. Ist nur Detail-**Alpha** an, liest die fehlende Textur als 0.

**Danach in dieser Reihenfolge:**
1. **Alpha-Test** (`ALPHATEST_ENABLE`): verwerfen, wenn Alpha < 0x60/255.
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
2. **`Renderer::Set_Light(LightClass)`**: nur `W3DWater` (eine Richtungslampe, Umgebung 0,1, Diffus 1). Die Umrechnung erlaubt auch Punkt und Spot (Spot: innerer = äußerer Winkel, Richtung **nicht** mit der Lichtmatrix gedreht – Eigenheit), Abschwächung 1/(1 + d/a). Wird mit umgesetzt, weil die Schnittstelle jede `LightClass` annimmt.
3. **Szenen-Umgebung** direkt gesetzt: `W3DScene` (Umgebungslicht der Szene), `W3DWater` (0 = aus).

**Formel** (bleibt exakt, sie ist das Aussehen des Spiels; Rechnung im Kameraraum):
Diffus = sat(E + A·(Umgebung + Σ Lichtumgebung·Abschw.) + Dm·Σ Diffus·max(N·L, 0)·Abschw.), Alpha = Dm.a.
Glanz (nur bei `SECONDARY_GRADIENT_ENABLE`) = sat(Sm·Σ Glanz·(N·H)^Stärke·Abschw.), H = normalize(V + L), V = Richtung zur Kamera („lokaler Betrachter“ ist immer an).
Punktlicht außerhalb der Reichweite trägt nichts bei, auch keinen Umgebungsanteil.

**Material** (`VertexMaterialClass`): Umgebung, Diffus, Glanz, Eigenleuchten, Glanzstärke. Umgebung/Diffus/Eigenleuchten dürfen aus Vertexfarbe 1 oder 2 kommen (`Set_*_Color_Source`), Glanz immer aus dem Material. Fehlt die Vertexfarbe im Format: Vertex-Diffus weiß, Vertex-Glanz schwarz, eine Farbquelle „Vertex“ fällt auf die Materialfarbe zurück.
**Licht aus** (`UseLighting` false, auch `Apply_Null`, Einfärben): D = Vertexfarbe 1, S = Vertexfarbe 2.
**Normalen** werden normalisiert, wenn das Objekt skaliert ist (`Get_ObjectScale() != 1`, `dx8renderer.cpp`), sonst nicht.
**Ohne Wirkung:** die Material-Flags `DEPTH_CUE` und `COPY_SPECULAR_TO_DIFFUSE` werden gesetzt, aber nirgends gelesen.

**Neuer neutraler Begriff `RenderLight`** (statt `D3DLIGHT8`): Art {Richtung, Punkt, Spot}, Diffus, Glanz, Umgebung, Position und Richtung **in Weltkoordinaten**, Reichweite, Abschwächung (konstant, linear, quadratisch), Spot-Kegel und -Exponent. `Set_Light_Environment` und `Set_Light(LightClass)` füllen ihn (die Regeln oben stehen dann einmal im neutralen Code), das DX8-Backend macht daraus `D3DLIGHT8`, das DX11-Backend die Konstanten.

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
- Neue neutrale Funktion am Mapper, z. B. `Get_Mapping(TextureMapping&)` → Eingabe, Matrix, projiziert. Dann wird `mapper.cpp` D3D-frei; das DX8-Backend baut daraus die alten Stufen-Zustände, das DX11-Backend die Konstanten.

## 5. Nebel und Rasterung

- Linearer Vertex-Nebel: f = sat((Ende − Abstand)/(Ende − Start)). Abstand = Entfernung zur Kamera (Bereichsnebel; im Original an, wenn die Karte ihn kann, auf heutigen Karten immer) – mit `materialtest` bestätigen.
- **Pixelmitten wie D3D8** (Bild um einen halben Pixel verschoben) ist eine Rasterregel des ganzen Backends, nicht des Materials. Bleibt als Schalter, solange gegen D3D8 verglichen wird.

## 6. Aufbau im Code

- **`core_render`** bekommt `W3DMaterial.h/.cpp` und `Shaders/W3DMaterial.hlsl`. Kompiliert beim Bauen mit `fxc` (`rhi_add_shader`), kein Laufzeit-Compiler.
- `core_render` hängt nicht von WW3D2 ab. Darum eigene Beschreibungen **mit den W3D-Namen und -Werten**: `MaterialShading` (Primärverlauf, Detailfarbe, Detail-Alpha, Texturierung, Alpha-Test, Glanz, Nebelart), `MaterialColors` (VertexMaterial), `LightSet` (bis 4 `RenderLight` + Umgebung), `TextureMapping` je Stufe. Das DX11-Backend füllt sie aus `ShaderClass`/`VertexMaterialClass`/Mapper durch Feld-für-Feld-Übernahme.
- **Eingangs-Signatur:** Vorschlag: die bestehende feste Signatur aus `VertexFormat` behalten (Position, Normale, 2 Farben, 8 UV-Sätze; fehlende Werte aus dem Vorgabe-Puffer). Sie beschreibt die W3D-Vertexformate, ist schon geprüft, und ein Shader reicht für alle Formate.
- **Verzweigung statt Varianten:** Die Auswahl (Primärverlauf, Detail, Mapper-Eingabe, Lichtart) ist je Zeichenaufruf gleich. Vorschlag: zuerst ein Shader mit einheitlichen Verzweigungen (jeder Pixel nimmt denselben Weg). **Abwägung:** Die Alternative sind beim Bauen kompilierte Varianten für die im Spiel gezählten Kombinationen ([[Plan/Zeichenzustaende]]). Die wären pro Pixel etwas schneller, kosten aber einen Zähl-Lauf, viele Shader und Pipeline-Objekte, und eine nicht gezählte Kombination fehlt dann. Beide Wege zeigen dasselbe Bild. Nach Regel „erst messen“: mit dem fertigen Backend messen und nur dann Varianten bauen, wenn die Messung es zeigt. Die Formeln stehen in Funktionen, ein späterer Wechsel ändert nur, wie sie ausgewählt werden.

## 7. Prüfung

`materialtest` bekommt eine zweite Seite: jede Einstellung wird mit **echtem D3D8** (über die alte Stufen-Umsetzung) und mit **`W3DMaterial.hlsl`** gezeichnet und Pixel für Pixel verglichen. Fälle:
1. Alle Primärverläufe × alle Detailfarben × alle Detail-Alphas, mit und ohne Textur 0/1.
2. Alpha-Test, Glanz, die vier Nebelarten, Texturierung aus.
3. Jeder Mapper-Typ (feste Zeit, damit beide Seiten dieselbe Matrix bekommen), dazu Bump und Bump-Luminanz.
4. Licht: Lichtumgebung mit 0–4 Richtungs- und Punktlichtern, Farbquellen aus Vertexfarben, Licht aus, skaliertes Objekt (Normalen normieren), Glanz.
5. Danach das Spiel: Replay-Vergleich DX8-exe gegen DX11-exe, sobald das Backend Material zeichnen kann.

## Offen
- Bump-Luminanz-Stufe (oben) und Bereichsnebel mit `materialtest` gegen echtes D3D8 bestätigen.
- Einfärben und Texturierung-aus gehören zu `W3DScene`-Durchgängen: beim Lesen von `W3DScene` festlegen.
