# Materialsystem für DirectX 11 (Entwurf)

Teil von [[Plan/DirectX11]] (Etappen 3–4). Stand: 2026-12-04, Analyse des Original-Codes.

## Wie das alte System funktioniert

Die Engine beschreibt jede Oberfläche mit **drei Bausteinen**, die beim Zeichnen in D3D8-Zustände übersetzt werden:

| Baustein | Datei | Was er festlegt |
|---|---|---|
| **ShaderClass** | `WW3D2/shader.h/.cpp` | 32-Bit-Zahl `ShaderBits`: Tiefentest, Tiefe schreiben, Farbe schreiben, Mischmodus (Quelle/Ziel), Nebel, Alpha-Test, Culling, wie Textur und Vertexfarbe verrechnet werden (Stufe 0 „Primary Gradient“), wie eine zweite Textur dazukommt (Stufe 1 „Post Detail“ Farbe + Alpha), Glanzlicht an/aus |
| **VertexMaterialClass** | `WW3D2/vertmaterial.h/.cpp` | Licht an/aus, Materialfarben (Ambient, Diffus, Glanz, Eigenleuchten, Glanzstärke), ob diese Farben aus dem Material oder aus der Vertexfarbe kommen, welcher UV-Satz pro Texturstufe, **Texture-Mapper** |
| **TextureMapperClass** | `WW3D2/mapper.h/.cpp` | 22 Arten, UVs zu erzeugen oder zu bewegen: Verschieben/Skalieren/Drehen (animiert), Sinus/Stufen/Zickzack, Raster-Animation, Umgebungs-Spiegelung (Kameranormale, Reflexionsvektor), Bildschirm-Projektion, Bump-Env |

`ShaderClass::Apply()` macht daraus D3D8-Renderzustände und **Texture-Stage-States** (die festverdrahtete Farbrechnung von DX8). Genau diese Stufenrechnung gibt es in DirectX 11 nicht mehr — sie muss als echter Pixel-Shader geschrieben werden.

### Zwei Welten im Code
1. **Material-Weg** (Modelle, Einheiten, Gebäude, Partikel, UI): läuft über ShaderClass + VertexMaterial + Mapper. Sauber beschrieben, lässt sich vollständig in HLSL übertragen.
2. **Handgeschriebene Effekte**: Wasser, Gelände, Schatten, Shroud, Sonderfilter setzen Zustände direkt (insgesamt ~350 `Set_DX8_Render_State`- und ~800 `Set_DX8_Texture_Stage_State`-Aufrufe, plus 13 Assembler-Shader). Jeder dieser Effekte bekommt **einen eigenen HLSL-Shader** — einzeln portiert und per Bildvergleich geprüft (Etappen 6–9).

## Gefundene Eigenheiten (müssen exakt so nachgebaut werden, sonst sieht es anders aus)

- **Quell-Mischfaktor 3 ist falsch benannt:** `SRCBLEND_ONE_MINUS_SRC_ALPHA` wird in Wirklichkeit als **`DESTCOLOR`** gemischt (`srcBlendLUT` in shader.cpp). Alle Assets sind damit gebaut → wir übernehmen das Verhalten, nicht den Namen.
- **Alpha-Test-Schwelle fest 0x60** (96/255), Vergleich „≥“. Der Sonderfall für invertiertes Alpha im Code wird nie erreicht (die Bedingung kann nicht wahr werden).
- `GRADIENT_MODULATE2X` prüft die falsche Fähigkeits-Konstante — auf jeder heutigen Karte kommt trotzdem MODULATE2X heraus; das übernehmen wir.
- **Detail-Funktionen SUB, SUBR und BLEND** rechnen anders, als die Kommentare in shader.h sagen: SUB = Detailtextur − bisher, SUBR = bisher − Detailtextur, BLEND mischt mit dem Alpha der **Detailtextur**. Maßgeblich ist der Code (so sah es im Original aus).
- `Get_Depth_Compare()` hat einen Klammerfehler (`&` vor `>>`), wirkt nur zufällig richtig, weil die Verschiebung 0 ist.
- **Nebel:** `FOG_SCALE_FRAGMENT` = Nebelfarbe Schwarz, `FOG_WHITE` = Nebelfarbe Weiß. Nebel ist **Vertex-Nebel, linear** (FOGVERTEXMODE LINEAR) mit Start/Ende.
- Tiefenvergleich: D3D-Wert = Engine-Wert + 1.
- Culling-Richtung kann global umgedreht werden (`Invert_Backface_Culling`, für Spiegelungen).
- „Coloring“-Modus (Debug) ersetzt alle Farben durch eine Konstante.
- Voodoo3-Sonderweg (3dfx) → **entfällt** ersatzlos.
- N-Patches (Hardware-Tessellierung von 2001) → entfällt, unterstützt keine heutige Karte.

## Neuer Aufbau

> **Überholt (2026-12-05):** Umgesetzt wurde dieser Plan als Nachbau der D3D8-Texturstufen (`ShaderBits` → Stufen → `Material.hlsl`), das ist jetzt nur noch Prüfwerkzeug (`core_render_check`, siehe [[Entscheidungen]]). Der neue Entwurf in W3D-Begriffen steht in [[Plan/Material-Shader]]. Die Eigenheiten oben bleiben gültig.

### 1. Zustände → Pipeline-Objekte
Aus `ShaderBits` werden Blend-, Tiefen- und Raster-Zustand der RHI berechnet (Funktion `pipelineStateFromShader(bits)`). Das RHI-Backend hat schon den Zustands-Cache, also gibt es je Kombination genau ein D3D-Objekt.

### 2. Farbrechnung → HLSL mit Varianten
Ein Pixel-Shader `Material.hlsl`, der die alte Stufenrechnung **ausdrücklich** nachbildet:
- Stufe 0: `PRIMARY_MODE` = DISABLE / MODULATE / ADD / MODULATE2X / BUMPENV / BUMPENVLUM, jeweils mit und ohne Textur.
- Stufe 1: `DETAIL_COLOR` (13 Funktionen) und `DETAIL_ALPHA` (4 Funktionen) — als Formeln wie im Kommentar von shader.h (z. B. INVSCALE = local + (1−local)·other).
- Alpha-Test per `clip()` mit Schwelle 96/255.
- Nebel linear, Farbe abhängig von FOG-Modus.
- Glanzlicht (Secondary Gradient) wird addiert.

Die Varianten entstehen **beim Bauen** (fxc mit `/D`-Schaltern) für alle Kombinationen, die im Spiel wirklich vorkommen. Welche das sind, ermitteln wir mit einem Zähl-Lauf im alten Renderer (jede benutzte `ShaderBits`-Kombination protokollieren) → keine Shader-Kompilierung während des Spiels, keine Ruckler.

### 3. Licht → Vertex-Shader
D3D8-Festfunktions-Licht wird im Vertex-Shader nachgebaut: Ambient + bis zu 4 Lichter (gerichtet und Punktlicht wie in `Set_Light_Environment`), Material- oder Vertexfarbe als Quelle (Ambient/Diffus/Emissiv), Glanzlicht. Die Formeln stehen in der D3D8-Dokumentation („Mathematics of Lighting“) und werden 1:1 übernommen.

### 4. Texture-Mapper → Vertex-Shader
Jeder Mapper wird zu einer UV-Berechnung im Vertex-Shader:
- Verschieben/Skalieren/Drehen/Sinus/Stufen/Zickzack/Raster/Zufall → eine **UV-Matrix** pro Stufe (CPU rechnet sie wie bisher pro Bild aus, Shader multipliziert nur).
- Umgebungs-Mapper → UV aus Kameranormale bzw. Reflexionsvektor (Variante im Shader).
- Bildschirm-Mapper → projizierte UV aus Kameraposition.

### 5. Konstantenpuffer
| Puffer | Inhalt | Wechselt |
|---|---|---|
| `PerFrame` | Projektion, Ansicht, Nebel (Start/Ende/Farbe), Zeit | 1× pro Bild |
| `PerObject` | Weltmatrix, Lichter (Ambient + 4) | pro Objekt |
| `PerMaterial` | Materialfarben, Glanzstärke, UV-Matrizen der Stufen, Alpha-Schwelle | pro Material |

## Prüfung
- Für jeden Baustein ein Testbild im `rhitest` (alle Mischmodi, alle Detail-Funktionen, Nebel, Licht) — automatisch gegen ein Referenzbild verglichen (CTest, `imagediff`).
- Sobald Modelle laden: dieselbe Szene im alten D3D8-Spiel und im neuen Renderer aufnehmen → Bildvergleich.

## Umsetzung (Stand 2026-12-04)
- Bibliothek **`core_render`** (`Core/Libraries/Source/Render/`): `ShaderBits.h/.cpp` übersetzt die 32-Bit-Zahl in Pipeline-Zustände (`pipelineStateFromShaderBits`) und Shader-Konstanten (`materialConstantsFromShaderBits`), Schritt für Schritt wie `ShaderClass::Apply`. `Shaders/Material.hlsl` rechnet die zwei Texturstufen mit den echten Direct3D-Stufenoperationen, dann Alpha-Test, Glanzlicht, Nebel.
- **Ein Shader mit Modus-Konstanten** statt tausender Varianten: Der Modus ist pro Zeichenaufruf gleich, alle Pixel nehmen denselben Zweig → auf heutigen Karten praktisch kostenlos, und es gibt keine Shader-Kompilierung im Spiel. Feste Varianten für häufige Materialien können später dazukommen, wenn Messungen es verlangen (Zähl-Lauf, Punkt 5).
- **Beweis gegen das Original:** `materialtest.exe` zeichnet 69 Testkacheln (alle Stufe-0-Modi mit/ohne Textur, alle 12 Detail-Farbfunktionen, Detail-Alpha, alle 24 Mischkombinationen, Alpha-Test, alle Nebelmodi, Glanzlicht, alle 8 Tiefenvergleiche, Culling, Farbmaske) **einmal mit echtem Direct3D 8** (Logik von `ShaderClass::Apply` übernommen) und **einmal mit dem neuen D3D11-System**. Ergebnis auf der RX 9060 XT: **pixelgleich, 0 von 921.600 Pixeln abweichend**. Gegenprobe (Mischmodus 3 absichtlich „richtig nach Name“ gebaut): 6,9 % abweichend → Test schlägt an. CTest: `material_d3d8_vs_d3d11`. Bild: [[Messungen/materialtest-2026-12-04.png]]
- **Noch nicht im Test:** Bump-Env (Stufe-0-Modi BUMPENVMAP/…LUMINANCE) — braucht Bump-Texturformat und Bump-Matrix vom Mapper, kommt mit Punkt 4.

## Licht (umgesetzt 2026-12-04)
- `Render/Lighting.h/.cpp` + Vertex-Shader: Direct3D-Festfunktions-Licht 1:1 — globales Ambient, bis 4 Lichter (gerichtet, Punkt, Spot), Reichweite, Abschwächung a0 + a1·d + a2·d², Glanzlicht (lokaler/entfernter Betrachter), Farbquellen Material/COLOR1/COLOR2 für Ambient/Diffus/Emissiv/Glanz, NORMALIZENORMALS, Normalenmatrix (invers-transponiert).
- **Test:** 30 beleuchtete Kugeln (alle Lichtarten, Farbquellen, skaliert mit/ohne Normalisierung, Licht + Textur, Alpha aus Material/Vertex, die typische Engine-Lichtumgebung mit 4 Lichtern, Nebel) → D3D8 gegen D3D11: **5 Pixel um 1/255** verschieden (Rundung im Glanz-Exponenten). Bild: [[Messungen/lighttest-2026-12-04.png]]
- **Befund Spot-Licht:** Der AMD-D3D8/9-Treiber begrenzt den Spot-Faktor innerhalb des inneren Kegels **nicht** auf 1 (Direct3D-Spezifikation: 1). Bei θ = φ (so setzt `DX8Wrapper::Set_Light` Spots) wird der Kegel dort komplett weiß. **Das Spiel schickt aber nie Spot-Lichter an Direct3D** (Lichtumgebung rechnet Spots auf der CPU um, `scene.cpp`-Weg ist `#if 0`, Wasser nutzt gerichtetes Licht) → wir folgen der Spezifikation, Test prüft Spots nur im Übergangsbereich.

## Texturkoordinaten und Mapper (umgesetzt 2026-12-04)
- Statt 22 Mapper einzeln nachzubauen: die **Direct3D-Zustände**, die alle Mapper setzen, sind umgesetzt (`Render/TexCoords.h`): Quelle (UV-Satz 0/1, Kameranormale, Kameraposition, Spiegelvektor), Texturmatrix, COUNT2/3/4, PROJECTED (Division pro Pixel), Bump-Matrix. Der CPU-Code der Mapper (Animation, Zeit) bleibt unverändert.
- Bestätigt: 2D-Koordinaten werden wie in D3D als **(u, v, 1, 0)** aufgefüllt → Verschiebung steht in Zeile 3 der Matrix (so rechnet `LinearOffsetTextureMapper`), Zeile 4 wirkt nicht.
- Bump-Maps (V8U8, nur Wasser + Modelle mit Bump-Material) kommen vorzeichenrichtig an (seit dem Texturformat-Umbau als RGBA16F, siehe unten).
- **Test:** 22 Kacheln → **1 Pixel um 1/255** verschieden. Bild: [[Messungen/texcoordtest-2026-12-04.png]]
- Nicht abgedeckt: BUMPENVMAPLUMINANCE mit L6V5U5/X8L8V8U8 (im Spiel kein Format dafür gefunden).

## Vertex-Formate (umgesetzt 2026-12-04)
- `Render/VertexFormat.h/.cpp`: liest jeden D3D8-FVF-Code (Position XYZ/XYZRHW/XYZB1–5 mit UBYTE4, Normale, Punktgröße, zwei Farben, bis 8 Texturkoordinaten-Sätze mit 1–4 Komponenten) und baut daraus das D3D11-Eingabeformat für **einen** Shader.
- **Fehlende Attribute** kommen aus einem zweiten Vertex-Puffer mit Schrittweite 0 (weiß, schwarz, 0) → keine Daten kopieren, keine Shader-Varianten.
- **Halber Pixel:** Der D3D11-Shader verschiebt das Bild selbst so, dass es genau die Pixel trifft wie D3D8 (`d3d8PixelCenters`). Der Test vergleicht jetzt unverschobenes D3D8 gegen D3D11 → alle Szenen weiterhin gleich.
- **Befunde aus dem Vergleich mit echtem D3D8 (AMD RX 9060 XT):**
  - Texturkoordinaten werden so aufgefüllt: nach der letzten vorhandenen Komponente eine 1, dann Nullen → (u,1,0,0), (u,v,1,0), (u,v,w,1).
  - Fehlt eine Vertexfarbe, die das Licht als Quelle nutzen soll (COLOR1/COLOR2), nimmt D3D die **Materialfarbe** (nicht Weiß).
  - **XYZRHW** (Bildschirm-Eckpunkte, z. B. Oberfläche): keine Texturmatrix, Projektion nur bei COUNT3/COUNT4, Nebel aus dem Alpha der Glanzfarbe.
  - Das Spiel schaltet **Entfernungs-Nebel** (`RANGEFOGENABLE`) ein, wenn die Karte es kann – die AMD-Karte kann es → der Shader rechnet Nebel nach Abstand zur Kamera, wenn gesetzt.
- **Test:** Szene `vertexformat` mit 29 Formaten aus dem Spiel → **4 Pixel um 1/255**. Bild: [[Messungen/vertexformattest-2026-12-04.png]]
- Punkt-Sprites (nur Schnee, `W3DSnow`) kommen mit dem Schnee-Umbau (D3D11 kennt keine Punkt-Sprites).

## Texturformate (umgesetzt 2026-12-04)
- `Render/TextureFormat.h/.cpp`: kennt alle 24 WW3D-Formate (= D3D8-Formate), ihren Speicheraufbau und entscheidet, wie eine Textur in D3D11 liegt:
  - **unverändert** (gleiches Format gibt es in DXGI): A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4, A8, DXT1–5 (DXT2/4 = BC2/3, Daten gleich);
  - **X-Formate** (X1R5G5B5, X4R4G4B4): gleiche Bits, die unbenutzten werden beim Hochladen auf 1 gesetzt → Alpha = 1 wie in D3D8;
  - **beim Hochladen umgewandelt** nach B8G8R8A8: R8G8B8, R3G3B2, A8R3G3B2, P8, A8P8 (über Palette), L8 → (L,L,L,1), A8L8, A4L4;
  - **Bump-Formate** V8U8, L6V5U5, X8L8V8U8 → RGBA16F (du, dv vorzeichenrichtig, L).
  - **Ersatzwege:** Treiber ohne 16-Bit-Formate (DXGI 1.2) → B8G8R8A8; DXT-Texturen, deren Größe kein Vielfaches von 4 ist (D3D11 verlangt das) → auf der CPU entpackt.
- Kein Format braucht eigenen Shader-Code: jede Textur liefert beim Abtasten dieselben Werte wie in D3D8.
- **Befunde aus dem Vergleich mit echtem D3D8 (AMD RX 9060 XT):**
  - **V8U8 liefert als Farbe Blau = 1** (D3D11s `R8G8_SNORM` liefert 0) → deshalb nicht mehr R8G8_SNORM, sondern RGBA16F mit Blau = 1.
  - A8 liefert Farbe Schwarz (0,0,0,a) – wie D3D11.
  - Vorzeichen-Werte werden erst gefiltert, dann für die Farbe auf 0…1 begrenzt.
  - Der AMD-D3D8-Treiber kann **nicht anlegen:** R8G8B8, R3G3B2, A8R3G3B2, X4R4G4B4, P8, A8P8, L6V5U5. Das Spiel wandelt solche Texturen ohnehin vorher um (`Get_Valid_Texture_Format`); im Test wird dort gegen eine Referenz verglichen (entpackte Farben; L6V5U5 als X8L8V8U8).
- **Test:** Szene `textureformat`: 32 Kacheln (24 Formate + 8 Ersatzwege), je links deckend, rechts mit Textur-Alpha über Schachbrett; Testmuster mit Müll in den X-Bits, DXT1 in beiden Modi, DXT5 in beiden Alpha-Modi → **höchstens 1/255 Abweichung** (nur Ersatzwege, die vorher auf 8 Bit runden). Bild: [[Messungen/textureformattest-2026-12-04.png]]
- Noch offen (kommt mit den Textur-Klassen): Mip-Ketten, Sperren/Zurücklesen (Spiel schreibt z. B. in Shroud- und Minimap-Texturen), Würfel- und Volumentexturen.

## Textur- und Puffer-Klassen (umgesetzt 2026-12-04)
- **`Render/TextureResource.h/.cpp`** – Textur mit dem Verhalten einer D3D8-Textur:
  - Format, Größe, Mip-Kette (0 = volle Kette bis 1×1 wie D3D8), optional Render-Target, Palette für P8.
  - **Sperren** einer Stufe oder eines Rechtecks (DXT nur auf 4er-Blockgrenzen, sonst abgelehnt – wie D3D8), Zeiger im **D3D8-Format**. Wie der Managed-Pool von D3D8 bleibt eine Kopie im Arbeitsspeicher → Lesen liefert das Geschriebene. Beim Entsperren wird **nur das Rechteck** umgewandelt (TextureFormat) und hochgeladen.
  - **Render-Targets** haben keine Kopie: Sperren liest die Stufe vorher von der GPU zurück (neu in der RHI: `readTexture`), außer bei DISCARD über die ganze Stufe. Render-Targets nur in Formaten, die D3D11 direkt kann (A8R8G8B8, X8R8G8B8, R5G6B5 …).
- **`Render/BufferResource.h/.cpp`** – Vertex-/Index-Puffer (16/32 Bit) mit D3D8-Verhalten:
  - **statisch** (Managed): Sperren eines Bereichs → beim Entsperren wird genau dieser Bereich übertragen;
  - **dynamisch** (Ringpuffer von `DynamicVBAccessClass`, Wasser, Schnee, Schatten): DISCARD beim Neuanfang, NOOVERWRITE für jeden weiteren Bereich – wird 1:1 auf D3D11-Map abgebildet. Sperren ohne beides (D3D8: alter Inhalt bleibt) → vollständige Kopie mit DISCARD, damit nichts verloren geht.
  - Gesperrter Speicher ist immer normaler Arbeitsspeicher → kein D3D-Aufruf bleibt offen, während Spielcode schreibt.
- **Test:**
  - Neue Szene `resources`: 4 Texturen (A8R8G8B8, DXT1, R5G6B5, L8) mit 7 Mip-Stufen (jede Stufe eigene Farbe) + je 3 Teil-Sperren auf verschiedenen Stufen, gezeichnet in 6 Größen mit Mip-Filter, alle Eckpunkte aus **einem statischen Vertex- und Index-Puffer** über Bereichs-Sperren → **pixelgleich mit D3D8 (0 Pixel)**. Bild: [[Messungen/resourcestest-2026-12-04.png]]
  - Dazu 10 Selbstprüfungen (Lesen nach Schreiben, GPU-Inhalt nach Teil-Sperre, DXT-Blockgrenzen, L8-Umwandlung, Render-Target lesen und teilweise beschreiben) → alle OK.
  - Alle übrigen Szenen laufen jetzt über `TextureResource` und den **Ringpuffer** (3–28 Neuanfänge pro Bild) → weiter bestanden. **10 automatische Bildtests.**
- Noch offen: Würfel-/Volumentexturen (Spiel: nur Umgebungs-Würfel im Wasser? prüfen beim Andocken), GPU-erzeugte Mip-Stufen (Spiel erzeugt sie selbst auf der CPU), Render-Target-Formate mit Umwandlung (Spiel nutzt keine).

## Offen fürs Backend
- ~~Vertexformate ohne Normale/Farbe/zweiten UV-Satz~~ ✔ (siehe oben)
- ~~Texturformate~~ ✔ (siehe oben)
- ~~Textur- und Puffer-Klassen (Sperren, Mip-Ketten, Ringpuffer)~~ ✔ (siehe oben)
- Andocken an `Renderer` (TheSuperHackers), siehe [[Entscheidungen]].

## Reihenfolge
1. ~~ShaderBits → Pipeline-Zustände + `Material.hlsl` Stufe 0/1 + Alpha-Test + Nebel.~~ ✔
2. ~~Testbilder für alle Modi, Vergleich mit echtem D3D8.~~ ✔
3. ~~Licht im Vertex-Shader.~~ ✔
4. ~~Mapper / Texturkoordinaten / Bump-Env.~~ ✔
5. Zähl-Lauf im alten Spiel → häufigste Materialien, ggf. feste Varianten (nur wenn Messung es verlangt).
