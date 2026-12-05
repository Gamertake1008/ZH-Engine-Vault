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
- **Kampagne/Zwischenszenen, niedrige Detailstufen:** Ohne Pixel-Shader nimmt das Gelände mehrere Durchgänge mit Festfunktion.
- **Grundsatz:** Der DX11-Renderer setzt die Festfunktion **vollständig** um (alle Operationen und Argumente, 8 Stufen). Die Liste bestimmt, **was zuerst und am gründlichsten gegen DirectX 8 geprüft wird**. Sie begrenzt nicht, was gebaut wird.

## Nächster Schritt
- **Übersetzer „DX8-Zustand → DX11“** (`core_render`):
  - Er liest dieselben Werte, die der DX8Wrapper hält (Render-States, Texturstufen-States, Texturen, Transformationen, Licht, Material) und macht daraus Pipeline-Zustand und Shader-Konstanten.
  - Heute geht `Material.hlsl` von `ShaderBits` aus. Handgeschriebene Effekte setzen aber Texturstufen direkt, deshalb muss der Übersetzer vom **rohen Zustand** ausgehen.
- **Prüfung:** `materialtest` bekommt die 96 Kombinationen aus `union.txt` als Testfälle. Jede wird mit echtem DX8 und mit DX11 gezeichnet und muss pixelgleich sein.
