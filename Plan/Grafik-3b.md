# Etappe 3b — Sichtbare Grafik-Verbesserungen

Teil von [[Plan/Roadmap]] (Etappe 3b). Nutzer 2026-12-15: „Grundlage, dann Glühen“, Schwerpunkt „geile Effekte“.
Zweig `kollege/grafik-3b` (von `dx11` `9768fd094`), Worktree beim Kollegen `D:\ZH-Messung\wt-3b`, Bau `werkzeuge\build-3b.cmd` (x86, Preset `win32`).

## Regeln für jeden Schritt
- **Nur Darstellung.** Die Spiellogik wird nicht berührt; Prüf-Replays laufen ohne Mismatch ([[CLAUDE]]: Determinismus ist heilig).
- **Jeder Effekt einzeln abschaltbar** (`Options.ini` und Kommandozeile). **Alles aus = Bild des DX11-Stands, pixelgleich** (`imagediff --tolerance 0 --max-bad-percent 0` gegen die Basis-exe des Zweigs).
- **Messen:** Bildzeit vorher/nachher mit demselben Replay und denselben Bildern; Vorher-/Nachher-Bilder je Schritt.
- Selbst gebaut, von Contra nur inspiriert, nichts übernommen ([[Entscheidungen]]).

## Schritte
| # | Schritt | Stand |
|---|---|---|
| 1 | **Grundlage:** Nachbearbeitung des Weltbilds im DX11-Backend (nach der 3D-Welt, vor Oberfläche und Maus), Schalter, Prüfung „alles aus = heutiges Bild“ | läuft |
| 2 | **Glühen (Bloom):** Explosionen, Mündungsfeuer, Laser, Partikelkanone strahlen | geplant |
| 3 | Weiche Partikel (kein harter Schnitt in Boden/Gebäude), Hitzeflimmern, Druckwellen | geplant |
| 4 | Dynamisches Licht pro Pixel (Explosionen und Feuer beleuchten Boden und Einheiten) | geplant |
| 5 | Schattenkarten (weiche Schatten für Einheiten, Gebäude, Bäume) | geplant |
| 6 | Umgebungsverdeckung (SSAO), Farbgebung, Schärfe | geplant |
| 7 | Wasser: Spiegelung, Brechung, Schaum | geplant |
| 8 | Grafikmenü wie in AAA-Spielen (alle Schalter dieser Etappe, Glättung, Aniso, VSync, Bildrate) | geplant |

Weitere Wünsche aus der Roadmap: Kantenglättung und anisotrope Filterung als Standard, **Schuss-Rauch** (Nutzer 2026-12-15).

## Schritt 1 — Grundlage
- Ort im Bild: `W3DDisplay::draw` nach `drawViews()` (die 3D-Welt mit Bildschirmfiltern ist fertig), vor `TheInGameUI`, Maus, Videos, Letterbox. Damit trifft die Nachbearbeitung nie die Oberfläche.
- Das Backend setzt bei jedem Zeichenaufruf Pipeline, Texturen, Sampler, Konstanten und Viewport neu (`D3D11Backend.cpp`, `Set_Stage_Texture`, `Set_Draw_Viewport`); ein eigener Durchgang mitten im Bild muss danach nur die Render-Ziele wieder binden (so auch `Copy_Back_Buffer_Scaled`).
