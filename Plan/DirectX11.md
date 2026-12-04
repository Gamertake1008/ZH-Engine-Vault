# DirectX 11 — Umbauplan (Analyse 2026-12-04)

Entscheidung: direkt D3D11, parallel zum alten D3D8, umschaltbar ([[Entscheidungen]]). Danach [[Plan/64-Bit]].

## Was die Analyse ergeben hat
- **89 Dateien** im Code hängen an DirectX 8.
- Die Engine hat zwar eine Zwischenschicht (`DX8Wrapper`, `Core/Libraries/Source/WWVegas/WW3D2/dx8wrapper.cpp`, ~5.800 Zeilen), aber sie ist **undicht**: außerhalb davon gibt es **~1.300 Aufrufe** von `DX8Wrapper::…` (150 verschiedene Funktionen) und **~430 direkte D3D8-Gerätaufrufe**.
- Die direkten Aufrufe ballen sich in wenigen Dateien: `W3DWater.cpp` (143), `W3DShaderManager.cpp` (93), `W3DVolumetricShadow.cpp` (82), `W3DProjectedShadow.cpp` (61), Rest einstellig (Bäume, Smudge, Maus, Heightmap, Schnee …).
- Genutzt werden nur **~50 verschiedene D3D8-Gerätefunktionen**; am häufigsten `SetRenderState` (126), `SetTextureStageState` (86), `SetTexture` (67) → die alte **Fixed-Function-Grafik** (Texturstufen, Licht, Nebel, Alpha-Test), die es in D3D11 nicht gibt.
- **Assembler-Shader** aus D3D8-Zeiten: 13 Dateien `*.nvp` (Gelände, Straßen, Bäume, Wasser, Monochrom, Motion Blur) + Pixel-Shader in `W3DShaderManager.cpp` und `W3DWater.cpp`.
- **D3DX8** (Hilfsbibliothek, nur 32 Bit) in 12 Dateien.

## Gewählter Weg: D3D8-Schnittstelle auf D3D11 nachbauen
Statt 1.700 Aufrufstellen in 89 Dateien einzeln umzuschreiben, bauen wir **eine eigene Schicht, die die ~50 benutzten D3D8-Funktionen auf D3D11 umsetzt** (Prinzip wie bei DXVK/d3d8to9).
- Der Rest der Engine merkt nichts → wenig Risiko, das Spiel bleibt die ganze Zeit spielbar.
- Umschalten per Startoption (z. B. `-d3d11`) → **direkter Bildvergleich** alt/neu.
- Die Schicht wird von Anfang an 64-Bit-fest geschrieben → Grundstein für [[Plan/64-Bit]].
- Danach können einzelne Teile (Schatten, Wasser, Kantenglättung) **nativ** in D3D11 neu gemacht werden, wo es sich lohnt.

## Etappen
| # | Inhalt | Ergebnis |
|---|---|---|
| A | Werkzeug: Bildvergleich D3D8 ↔ D3D11 (Screenshot an gleicher Stelle eines Replays, Differenzbild) | Fehler sofort sichtbar |
| B | Grundgerüst: D3D11-Gerät, Fenster/Vollbild, Swapchain, Present, Auflösungen; leeres Bild | Spiel startet mit `-d3d11` |
| C | Puffer + Texturen: Vertex-/Index-Buffer, Texturen/Surfaces, Formate, Lock/Unlock | Daten kommen auf die GPU |
| D | **Fixed-Function → automatisch erzeugte HLSL-Shader** (Zustandskombination → Shader, mit Cache): Texturstufen, Licht, Nebel, Alpha-Test, Blending | Menü, Einheiten, Gebäude sichtbar |
| E | Assembler-Shader (`*.nvp`, Pixel-Shader) von Hand nach HLSL | Gelände, Wasser, Bäume, Effekte |
| F | Sonderfälle: Schatten (Volumen + projiziert), Render-Targets, Maus-Cursor, Gamma, Screenshots | Bild vollständig |
| G | D3DX8 ersetzen (DirectXMath / eigene Funktionen) | keine 32-Bit-Hilfsbibliothek mehr |
| H | Abgleich: alle Testkarten, Replays, Bildvergleich, Leistung messen | D3D11 = Standard |
| I | Neu: MSAA, bessere Schatten, echte Widescreen-/Hoch-Auflösungen | sichtbarer Gewinn |

## Risiken
- Fixed-Function exakt nachzubilden ist Fleißarbeit (viele Zustandskombinationen) — Etappe D ist der größte Brocken.
- Alte Treiber-Eigenheiten, auf die sich das Spiel verlässt (z. B. Gamma, Nebel-Formeln), fallen erst beim Bildvergleich auf.
- WorldBuilder nutzt ebenfalls D3D8 — zunächst ausgeklammert.
