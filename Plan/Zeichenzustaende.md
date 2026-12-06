# Zeichenzustände: was das Spiel wirklich benutzt

Teil von [[Plan/DirectX11]]. Gemessen am 2026-12-05 mit dem laufenden DX8-Spiel.

## Wozu
Jeder Zeichenaufruf des Spiels hat einen bestimmten Zustand (Texturstufen, Mischen, Stencil, Licht, Shader). Die Liste zeigt, **welche Kombinationen im Spiel wirklich vorkommen**. Sie bestimmt, was in [[Plan/Material-Shader]] und [[Plan/Effekte]] zuerst und am gründlichsten gegen D3D8 geprüft wird. Sie begrenzt **nicht**, was gebaut wird: Alles, was W3D-Daten erreichen können, wird umgesetzt.

## Werkzeug
- **`ZH_DRAWSTATE_LOG=<datei>`** (Umgebungsvariable, `WW3D2/drawstatelog.cpp`, Engine `db6000db4`) schaltet das Protokoll ein.
  - Liest bei jedem Zeichenaufruf den Zustand, den das DX8-Gerät wirklich hat, nicht die Schattenkopie des Wrappers.
  - Gleiche Kombinationen werden gezählt (häufigste zuerst). Die Datei wird alle 300 Bilder und beim Beenden geschrieben.
  - Nur Zustände, die gerade wirken, kommen in den Schlüssel (z. B. Mischfaktoren nur bei eingeschaltetem Blending).
  - ALPHAREF und TEXTUREFACTOR sind Werte, keine Zustände (ausblendende Objekte zählen ALPHAREF herunter). In DX11 sind das Shader-Konstanten.
  - Macht das Spiel stark langsamer, nur für Mess-Läufe.
- **`scripts/renderer/draw-states.ps1 -OutDir <ordner>`** lässt beide Mess-Replays und das Hauptmenü (900 Frames, mit `-nologo`) laufen und schreibt `union.txt` (Standard `%LOCALAPPDATA%\ZH-Engine\drawstates`). Ohne `-nologo` hing es an der Ladezeit, ob Bild 900 noch das Intro-Video oder schon die Hintergrund-Karte zeigt (1.573 statt rund 379.000 Zeichenaufrufe).
- Ergebnis: [[Messungen/zeichenzustaende-2026-12-05.txt]]
- **Vorher/nachher-Vergleich:** Kombinationen ohne Zähler vergleichen, dann Zähler. Das Menü zeichnet nach Uhrzeit, der Ladebalken alle 500 ms: Oberflächen-Zeilen schwanken zwischen zwei Läufen um ein paar Zeichenaufrufe (gesehen: +2 und +4), das ist kein Fehler. Selten zeigt auch das Menü bei Bild 900 schon mehr Oberfläche (gesehen: 388.301 statt 379.074 Aufrufe, nur 2D-Zeilen mit `ZFUNC=ALWAYS`); dann das Menü mit derselben Exe zweimal wiederholen, beide Male gleich = Zeitrauschen.

## Ergebnis 2026-12-05
**96 Kombinationen** bei 3,9 Mio. (`messung1.rep`) + 7,5 Mio. (`messung-wasser.rep`) Zeichenaufrufen + Hauptmenü.
- **Texturstufen** (höchstens 2 Stufen):
  - Farbe und Alpha: `SELECTARG1(TEXTURE)`, `SELECTARG2(DIFFUSE)`, `MODULATE(TEXTURE,DIFFUSE)`, `MODULATE(TEXTURE,CURRENT)`, `SELECTARG2(CURRENT)`. Das sind die W3D-Materialien (Primärverlauf DISABLE/MODULATE, Detail SCALE, Texturierung aus).
  - Einziger Sonderfall: **Graustufen-Bilder der Oberfläche** (`render2d.cpp`, ausgegraute Knöpfe; dasselbe Muster im Schwarz-Weiß-Filter ohne Pixel-Shader): Stufe 0 `MULTIPLYADD(TFACTOR.a, TEXTURE, TFACTOR.a)`, Stufe 1 `DOTPRODUCT3(CURRENT, TFACTOR)`. Wird ein eigener Effekt.
- **Eigene Shader des Spiels:** Pixel-Shader `terrainnoise2.pso` (Gelände), `roadnoise2.pso` (Straßen), `WaterTrapezoid` (Wasser); Vertex-Shader `Trees.vso` (Bäume). Jeder bekommt einen handgeschriebenen HLSL-Effekt ([[Plan/Effekte]]).
- **Erzeugte Texturkoordinaten:** Kameraraum-Position + Texturmatrix (Wolkenschatten, Rauschen, Licht-/Schattenkarten = projizierte Schichten) und Reflexionsvektor (Spiegelung).
- **Mischmodi:** Alpha (`SRCALPHA/INVSRCALPHA`), additiv (`ONE/ONE`), multiplikativ (`ZERO/SRCCOLOR`), vormultipliert (`ONE/INVSRCALPHA`), Ziel-Alpha (`DESTALPHA/INVDESTALPHA`, Wasser), `DESTCOLOR/ZERO` (Schattenfläche).
- **Stencil:** Schattenvolumen `GREATEREQUAL` + `INCR`/`DECRSAT` mit Farbe aus; Abdunkeln `LESSEQUAL` bzw. `EQUAL`; Objekte schreiben `ALWAYS/REPLACE`.
- **Licht:** nur Materialfarben, oder Diffus+Umgebung aus Vertexfarbe 1. Kein Glanzlicht in diesen Läufen, lokaler Betrachter an.
- **Alpha-Test** immer „≥“, Schwelle 0x60 oder beim Ausblenden tiefer.
- **Texturformate:** DXT1, DXT5, A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4.
- **Vertex-Formate (FVF):** `0x2, 0x12, 0x44, 0x112, 0x142, 0x152, 0x242, 0x252`.
- Kein Nebel und kein Schnee in diesen Läufen.

## Was die Läufe nicht abdecken (vor der Abnahme nachholen)
- **Nebel:** Karten mit Nebel, z. B. Nachtkarten.
- **Fallender Schnee** (Punkt-Sprites): In `messung-wasser.rep` fällt keiner.
- **Wasser: Fluss und Gitter** (Gitter nur auf CHI03, GLA01, USA06, siehe [[Plan/DirectX11]]), Bildschirmfilter mit Kantenglättung, Smudge.
- **Kampagne/Zwischenszenen, niedrige Detailstufen:** vorerst zurückgestellt (Kampagne spielt kaum jemand, Wunsch vom 2026-12-05). Kommt zuletzt, das Ziel bleibt das ganze Spiel.
