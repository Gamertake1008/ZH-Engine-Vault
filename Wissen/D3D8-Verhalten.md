# D3D8-Verhalten: am Original gemessen

Alles hier ist **gegen echtes Direct3D 8 / D3DX 8 auf diesem PC gemessen** (AMD RX 9060 XT, Windows 10), nicht aus der Doku übernommen. Unsere DX11-Shader müssen genau dieses Bild liefern. Gemessen mit `materialtest`, `surfaceopstest` und dem Replay-Vergleich ([[Plan/DirectX11]], Werkzeuge).

Die Eigenheiten der W3D-Klassen selbst (`ShaderClass`, Mapper, Licht) stehen in [[Plan/Material-Shader]]. Fallen beim Arbeiten stehen in [[Technik-Fallen]].

## Rasterung und Tiefe
- **Pixelmitten:** D3D8 legt sie auf ganze Koordinaten, D3D11 auf x,5. Ein Viewport mit Ursprung (0,5 / 0,5) in D3D11 ergibt dasselbe Bild wie die Verschiebung im Shader (`d3d8PixelCenters` des Prüfwerkzeugs): gemessen bitgleich ([[Entscheidungen]], halber Pixel).
- **ZBIAS (je Grafikkarte verschieden, `render::zbiasAsOnAmd`):** **AMD:** je Stufe **2 Einheiten des D24-Tiefenpuffers + (0,25 + ZBIAS/8) × Tiefensteigung**, bei ZBIAS 0 gar keine Verschiebung; in DX11 `DepthBias = -2·ZBIAS`, `SlopeScaledDepthBias = -(0,25 + ZBIAS/8)`. **NVIDIA** (Kollege, RTX 3060, Aufgabe 35): je Stufe **1 Einheit + ZBIAS/4 × Steigung**; in DX11 `DepthBias = -ZBIAS`, `SlopeScaledDepthBias = -ZBIAS/4` (damit `zbias` 0 Pixel). Andere Hersteller ungemessen, nehmen die NVIDIA-Regel. Umgesetzt in `render::zbiasDepthBias`/`zbiasSlopeScale` (`W3DMaterial.h`). AMD: Gemessen 2026-12-11 mit `materialtest --scene zbias` (64 Kacheln: ZBIAS 0, 1, 2, 4, 7, 8, 12, 16 × Steigung 0,25 bis 4096 Einheiten je Pixel; jede Pixelzeile 1/Höhe Spalte versetzt, also Auflösung in Bruchteilen einer Spalte): D3D8 und D3D11 pixelgleich; schon 0,2/0,3 statt 0,25 oder 0,12/0,13 statt 1/8 weichen messbar ab. Das frühere Modell „0,15 × ZBIAS“ war nur bei Steigungen bis 16 gemessen und gab an steilen Schnittkanten einzelne falsche Pixel (Uferwellen in md_gla03_cine). Das Spiel benutzt ZBIAS 8 (Wasserspuren, Abziehbilder) und 7 (Drahtgitter in `W3DScene`). Achtung: hängt in D3D8 vom Treiber ab. Ziel ist „gleich wie das Original auf diesem Rechner“ (AMD); auf NVIDIA nachmessen.
- **MIN/MAG-Filter ohne Mip** und **Punktfilter auf exakter Texelgrenze:** siehe [[Technik-Fallen]].

## Texturfilter
- **Trilinear (MIPFILTER LINEAR) mischt D3D8 linear:** Anteil der zweiten Stufe = Bruchteil des LOD (`materialtest --scene mipfilter`, Mess-Kacheln mit einfarbigen Stufen schwarz/weiß: LOD 0,245 → 63, 0,508 → 129, 0,752 → 191). **D3D11 auf demselben AMD-Treiber kürzt die Mischung:** bis LOD ≈ 0,09 nur Stufe 0, ab ≈ 0,91 nur Stufe 1, dazwischen steiler (LOD 0,245 → 46, 0,752 → 207). Mit anisotropem Sampler (Faktor 1, 2 oder 16) nicht besser. Gelöst im Shader ([[Entscheidungen]]): beide Stufen bilinear lesen und mit `CalculateLevelOfDetailUnclamped` mischen → alle 48 Mess-Kacheln exakt gleich.
- **Rest bei 16-Bit-Texturen:** In der Szene `mipfilter` bleiben 202 Pixel um 1 Stufe, nur bei R5G6B5 und A1R5G5B5, fast immer eine Stufe zu hell. Kein Gleichstand beim Runden (ein Abzug von 1e-4 ändert nichts), kein gröberer Anteil (auf 1/256 gerundet ändert nichts). Woher genau, ist offen. Im Spiel: das Gelände (A1R5G5B5), 0,1–0,3 % der Pixel um 1. Ausgeschlossen (2026-12-10, Test-Patches in `sampleStage` bzw. beim Hochladen, Szene `mipfilter`, Basis 202 Pixel): 16-Bit-Texturen als 8 Bit hochladen (gerundet 21.165, Bit-Wiederholung 22.584), jede Mip-Stufe vor dem Mischen auf 8 Bit runden (31.648) oder auf 10 Bit abschneiden (23.602), Mischergebnis abrunden (62.649). Der Fehler liegt nur in den Zeilen R5G6B5 (92) und A1R5G5B5 (108), fast immer DX11 eine Stufe heller.
- **Bilinear vergrößert** ist bei allen nativen Formaten gleich (Szene `textureformat`), **Mip-Filter POINT** auch (Szene `resources`).

## Feste Grafik-Pipeline (Festfunktion)
- **Stufe ohne Textur:** Liest die **Farb**-Rechnung die Textur, ist die ganze Stufe aus. Auf Stufe 0 heißt das: nur Vertexfarbe, alles danach entfällt. Liest nur die **Alpha**-Rechnung die Textur, liest sie Farbe 0 und **Alpha 0 auf AMD, Alpha 1 auf NVIDIA** (Kollege, `drawstates` Kacheln 41/42; `render::missingTextureAlpha`, andere Hersteller wie NVIDIA). Argumente, die die Rechnung nicht benutzt, zählen nicht. Das Spiel hat beide Fälle.
  - **Ausnahme Bump (BUMPENVMAP…) ohne Textur:** Die Stufe bleibt an, die fehlende du/dv-Textur liest 0 (keine Verschiebung), die nächste Stufe läuft normal.
  - **Bump-Stufe und danach Stufe ohne Textur:** Der AMD-Treiber liefert Werte ohne Muster (undefiniert, auf anderen Karten vermutlich anders). In den gemessenen Replays kommt kein Bump-Zeichenaufruf vor ([[Plan/Zeichenzustaende]]); `W3DMaterial` lässt das Detail weg wie bei jeder fehlenden Detailtextur.
- **Alpha aus, Farbe an:** Stufe 0 ergibt Alpha 1, spätere Stufen reichen das bisherige Alpha weiter.
- **Texturkoordinaten auffüllen:** nach der letzten vorhandenen Komponente eine 1, dann Nullen: (u,1,0,0), (u,v,1,0), (u,v,w,1). Darum steht der Versatz der W3D-Mapper in der dritten Spalte.
- **NaN in Texturkoordinaten** (gemessen AMD, materialtest Szene `nanuv`): Ohne Texturtransformation bleibt ein NaN in seiner Koordinate, sie liest wie 0, die andere Koordinate bleibt richtig; ±unendlich liest ebenso wie 0. Eine Multiplikation mit der Einheitsmatrix wäre nicht dasselbe (NaN × 0 = NaN steckt die andere an). Kommt im Spiel vor: `ZBValvStat.W3D` (Geländer, thefrontline).
- **Fehlende Vertexfarbe:** Diffus weiß, Glanz schwarz. Soll das Licht eine fehlende Vertexfarbe als Quelle nehmen, nimmt D3D die **Materialfarbe**.
- **Bildschirm-Eckpunkte (XYZRHW):** keine Texturmatrix, Projektion nur bei 3 oder 4 Komponenten, Nebel aus dem Alpha der Glanzfarbe.
- **Entfernungs-Nebel:** Das Spiel schaltet ihn ein, wenn die Karte es kann. Die AMD-Karte kann es, also Abstand zur Kamera statt Tiefe.
- **Bump-Luminanz** (`BUMPENVLSCALE`/`LOFFSET`) liest D3D8 von der Stufe mit der Bump-Rechnung (Stufe 0). Die Engine setzt 1/0 auf Stufe 1, Stufe 0 bleibt 0/0: Im Original ist das Detail bei `GRADIENT_BUMPENVMAPLUMINANCE` darum **immer schwarz** (gemessen, `materialtest --scene w3d`).
- **Spot-Licht:** Der AMD-Treiber begrenzt den Spot-Faktor im inneren Kegel nicht auf 1 (die Spezifikation sagt 1). Das Spiel schickt nie Spot-Lichter an das Gerät, wir folgen der Spezifikation.
- **FLAT-Schattierung:** Farbe der ersten Ecke des Dreiecks (wie D3D11 `nointerpolation`).

## Texturformate
- **V8U8 liefert Blau = 1** (D3D11 `R8G8_SNORM` liefert 0). Bump-Formate liegen deshalb als RGBA16F mit Blau = 1.
- A8 liefert Farbe Schwarz (0,0,0,a), wie D3D11.
- Vorzeichen-Werte werden erst gefiltert, dann für die Farbe auf 0…1 begrenzt.
- X-Formate (X1R5G5B5, X4R4G4B4): Alpha = 1. Wir setzen die freien Bits beim Hochladen auf 1.
- Der AMD-D3D8-Treiber kann **nicht anlegen:** R8G8B8, R3G3B2, A8R3G3B2, X4R4G4B4, P8, A8P8, L6V5U5. Das Spiel wandelt solche Texturen vorher um (`Get_Valid_Texture_Format`).
- Wie jedes der 24 Formate in DX11 liegt, steht in `Render/TextureFormat.h`.

## Pixel- und Vertex-Shader (ps.1.x / vs.1.1)
- **texbem tN** nimmt die Bump-Matrix der Stufe N, aber **transponiert** gegenüber der Festfunktion: u' = u + M00·du + M01·dv, v' = v + M10·du + M11·dv.
- **oFog**, das ein Vertex-Shader nicht schreibt, ist 0: Bei eingeschaltetem Nebel wird alles voll eingenebelt.
- **texcoord:** Komponenten, die die Stufe nicht ausgibt, sind 0 (Blau ist 0, nicht 1).
- **Zwischenwerte** werden nicht auf [−1, 1] begrenzt (`MaxPixelShaderValue` = FLT_MAX).
- **mov a0.x** rundet ab: 0,6 → 0, 2,5 → 2.
- **dp3** darf in ps.1.1 nicht nur Alpha schreiben, sonst lehnt D3D8 den Shader ab.
- Der Treiber meldet Pixel-Shader-Version 1.4.

## D3DX 8 (Textur- und Surface-Funktionen)
Nachgebaut in `Render/SurfaceOps`, Byte für Byte geprüft (`surfaceopstest`, 431 Fälle gleich, 24 offen: nur DXT2/DXT4, nutzt das Spiel nicht).
- **Kanal lesen:** `float(v) * (1.0f/float(max))`, ohne Bit-Wiederholung.
- **Kanal schreiben:** `floor(double(f)*max + 0.5)`, das Produkt wird **nicht** auf float gerundet.
- **Freie Bits:** In X-Formaten als 0 geschrieben. Gleiches Format, gleiche Größe = reine Bytekopie (freie Bits bleiben).
- **DXT-Farbe:** Alle DXT1–5 werden wie DXT1 dekodiert (bei c0 ≤ c1 drei Farben, vierte Schwarz). Zwischenfarben als float `x + (y−x)·t` (t = 1/3, 2/3, 0,5), ohne Zwischenrundung.
- **DXT-Alpha:** DXT3 `v·(1/15)`, DXT5 `a0 + (a1−a0)·(i/7 bzw. i/5)`.
- **Gleiches DXT-Format, gleiche Größe und gleiches Blockraster:** Blöcke werden unverändert kopiert.
- **Luminanz schreiben:** Gewichte 0,2125 / 0,7154 / 0,0721.
- **Box 2:1 im gleichen Format** (auch `D3DXFilterTexture`): ganzzahlig je Kanal in seiner Bittiefe, `(a+b+c+d+2)>>2`. Bei X8R8G8B8 wird das X-Byte mitgemittelt, bei X1/X4 kommen die freien Bits als 0 heraus. Gilt **nur**, wenn beide Richtungen halbiert werden; Stufen mit 1 Texel Breite oder Höhe laufen über den float-Weg (X = 0).
- **Dreiecksfilter 2:1:** trennbare Gewichte `1,7,7,1 /16` als float-Produkte, am Rand umgebrochen (Wrap), Summe in Speicherreihenfolge der Quelle, in float summiert, mit dem double-Weg kodiert.
- **Lücke:** Bei DXT erzeugt `D3DXFilterTexture` die unteren Stufen mit eigenem DXT-Kompressor. Den haben wir nicht. Das Spiel braucht es nicht (Textur aus Surface nur für umgefärbte 16/32-Bit-Kopien).

## D3DX 8 (Matrizen)
Gemessen auf AMD Ryzen 5 9600X mit `d3dx8.lib` aus dem Engine-Build (Disassembly und `d3dxmathtest`).
- **D3DX 8 wählt seinen Rechenweg je CPU**, beim ersten Aufruf (`D3DXCpuOptimizations`, Wert `g_CpuOptimization`): Registry `HKLM\Software\Microsoft\Direct3D\DisableD3DXPSGP` gesetzt → C/x87; sonst 3DNow! vorhanden → AMD-3DNow!-Weg (1); sonst SSE2 → SSE2-Weg (2); sonst SSE (3); sonst x87 (0). Heutige CPUs (alle Intel, AMD seit vielen Jahren) haben kein 3DNow! → **immer SSE2**. Nur sehr alte AMD-CPUs rechneten anders.
- Betrifft `D3DXMatrixMultiply`, `…Inverse`, `…MultiplyTranspose`, `D3DXVec4Transform` u. a. Skalierung, Verschiebung, Transponieren haben nur C/3DNow!-Fassungen (rechnen aber nichts).
- **SSE und SSE2 rechnen Multiplikation und Inverse bitgleich**, der C- und x87-Weg weichen bei fast jeder Matrix in den letzten Bits ab. Die x87-Genauigkeit (D3D8 stellt ohne `FPU_PRESERVE` auf 24 Bit) ändert am SSE-Weg nichts.
- **Multiplikation (SSE2):** jede Ergebniszeile `((a0·B0 + a1·B1) + a2·B2) + a3·B3`, einfache Genauigkeit, erst alles lesen, dann schreiben (Ausgabe darf Eingabe sein).
- **Inverse (SSE2):** Intels Verfahren AP-928 (Cramersche Regel), `1/det` = `rcpss` + ein Newton-Schritt `2r − det·r²`. Determinante 0 **oder NaN** → gibt `NULL` zurück, Ausgabe und Determinante bleiben unverändert. `rcpss` ist eine Näherung, die **je CPU-Hersteller verschieden** ausfällt: Das Original rechnet die Inverse auf Intel und AMD in den letzten Bits verschieden. Unsere Nachbildung benutzt denselben Befehl und ist damit auf jeder CPU gleich wie das Original auf derselben CPU.
- Folge für die Spiellogik: Die Bezier-Flugbahn ruft `D3DXVec4Transform`; auf 3DNow!-CPUs rechnete das Original sie anders als auf SSE-CPUs.

## Gerät
- `D3DSURFACE_DESC::Size` rechnet mit auf 4 Bytes aufgefüllten Zeilen (1×1 R5G6B5 = 4). Back- und Auto-Tiefenpuffer melden **Size 0**.
- Das D3D8 von Windows 10 läuft intern über D3D9. Unbekannte Zustandsnummern beantwortet es mit `0xBAADCAFE` statt mit einem Fehler.
- `SetRenderTarget` setzt den Viewport auf das ganze neue Ziel.
- **Render-Ziel ohne eigene Tiefe** (das Spiel gibt den Standard-Tiefenpuffer mit): D3D8 nimmt den Tiefenpuffer auch, wenn er **größer** ist, und benutzt dessen obere linke Ecke. Ein Ziel, das größer ist als der Tiefenpuffer, lehnt es ab (`D3DERR_INVALIDCALL`). D3D11 verlangt gleich große Ziele. Einziger Nutzer: das 512×512-Ziel der Textur-Schatten (nur über Mods), gezeichnet vor dem Löschen der Tiefe im Frame. Nachbau im DX11-Backend: [[Plan/DirectX11]], 6e.
- **Back-Buffer** lässt sich nicht sperren (`LockRect` schlägt fehl). Die Bildaufnahme kopiert ihn mit `CopyRects` in ein Bild im Speicher.
- `Reset` setzt alle Render-, Stufen- und Transformzustände auf die Grundwerte zurück.
- `GetDepthStencilSurface` ohne Tiefenpuffer liefert `D3DERR_NOTFOUND`.
- Im 32-Bit-Prozess meldet DXGI nur 3072 MB Grafikspeicher (ein Grund mehr für [[Plan/64-Bit]]).
- **Kantenglättung auf AMD wird gammakorrekt aufgelöst:** Der Treiber mittelt die Abtastungen im linearen Licht (wie ein sRGB-Auflösen), nicht die gespeicherten Werte. Gemessen am Hauptmenü mit 8 Abtastungen (RX 9060 XT): mit sRGB-Auflösen 0 Pixel anders, linear 2.636 Pixel (Blau 103 statt 125 an Kanten). NVIDIA löst nicht wiederholbar auf (siehe Prüflücke MSAA in [[Plan/DirectX11]]), dort ungeprüft.
- **Geräte-Cursor** (`SetCursorProperties`/`ShowCursor`): D3D8 auf Windows 10 macht daraus einen echten Windows-Mauszeiger, er ist nicht im Back-Buffer und nicht in Aufnahmen. `SetCursorPosition` ändert nichts Sichtbares (der System-Zeiger steht schon dort).
- **Transformation:** D3D8 bringt die Position mit **einer** Matrix `(Welt·Ansicht)·Projektion` auf den Bildschirm, in float auf der CPU gerechnet. Rechnet man Welt·Ansicht und dann Projektion getrennt (zwei Schritte im Shader), weichen einzelne Kantenpixel ab. Licht und Nebel rechnen im Kameraraum (Welt·Ansicht).
- **Gamma-Rampe** (`SetGammaRamp`): wirkt nur im Vollbild und nur in der Anzeige. Back-Buffer, `CopyRects`-Aufnahmen und Spiel-Screenshots sehen sie nicht, ein Bildschirmfoto schon. Das Spiel setzt sie nur im Vollbild und nur bei Gamma ≠ 1 (Regler 0..100 → 0,6..2,0, 50 = 1,0). Gemessen (Gamma 80, Bildschirmfoto): Die Anzeige nimmt die oberen 8 Bit jedes Rampenwerts.
