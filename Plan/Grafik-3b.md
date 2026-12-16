# Etappe 3b — Sichtbare Grafik-Verbesserungen

Teil von [[Plan/Roadmap]] (Etappe 3b). Nutzer 2026-12-15: „Grundlage, dann Glühen“, Schwerpunkt „geile Effekte“.
Zweig `kollege/grafik-3b` (von `dx11` `9768fd094`, `dx11` `8e1b2eb823` eingemischt), Worktree beim Kollegen `D:\ZH-Messung\wt-3b`, Bau `werkzeuge\build-3b-x64.cmd` (x64, Preset `win64`). Geprüft wird mit den Spieldaten des Judgement-Launchers (`-setCwd C:\Users\leonh\Desktop\game`, englisch, ohne Contra) gegen eine reine `dx11`-x64-exe.

## Regeln für jeden Schritt
- **Nur Darstellung.** Die Spiellogik wird nicht berührt; Prüf-Replays laufen ohne Mismatch ([[CLAUDE]]: Determinismus ist heilig).
- **Jeder Effekt einzeln abschaltbar** (`Options.ini` und Kommandozeile). **Alles aus = Bild des DX11-Stands, pixelgleich** (`imagediff --tolerance 0 --max-bad-percent 0` gegen die Basis-exe des Zweigs).
- **Messen:** Bildzeit vorher/nachher mit demselben Replay und denselben Bildern; Vorher-/Nachher-Bilder je Schritt.
- Selbst gebaut, von Contra nur inspiriert, nichts übernommen ([[Entscheidungen]]).

## Schritte
| # | Schritt | Stand |
|---|---|---|
| 1 | **Grundlage:** Nachbearbeitung des Weltbilds im DX11-Backend (nach der 3D-Welt, vor Oberfläche und Maus), Schalter, Prüfung „alles aus = heutiges Bild“ | fertig (`c5f20a8a8a`) |
| 2 | **Glühen (Bloom):** Explosionen, Mündungsfeuer, Laser, Partikelkanone strahlen | erste Fassung (`5e73b39f8a`), Feinschliff offen |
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

## Schritt 2 — Glühen (Stand 2026-12-16, Kollege)
**Ablauf:** Während die Welt gezeichnet wird, schreiben die Material-Zeichenaufrufe zusätzlich in ein zweites Ziel `GlowSource` (RGBA16F, `setRenderTargets2`). Danach: Vorfilter (13 Abgriffe, Karis), bis 7 halbe Stufen, Zelt-Hochrechnen, Zusammensetzen im linearen Licht. Nur Darstellung, die Logik sieht nichts davon.

**Was glüht (Regel im Backend, `Glow_Pixel_Shader`):**
| Zeichenaufruf | Glühen |
|---|---|
| additiv, unbeleuchtet (Partikel, Laser, Streifen) | ganz |
| Atlas-Partikel ONE / INV_SRC_ALPHA (Feuer, Mündungsfeuer, Explosionen) | nur wo Alpha 0 ist (die additiven); Rauch deckt nur ab |
| additiv, beleuchtet (Nachtdurchgänge der Gebäude: `ntwalls*.tga`, `ntpwrplantslab.tga`, Lampen `pmredlight.tga`, `coplight4.tga` …) | nur helle Stellen (Lampen), nicht die Wände |
| additiv ohne Textur (Blitz über den Bildschirm, Wärmesicht) | nicht |
| Alpha-gemischt | deckt Glühen dahinter ab |

**Schalter:** `Options.ini` `Bloom` (yes/no), `BloomStrength` (0–300 %). Kommandozeile `-bloom`, `-noBloom`, `-bloomStrength <pct>`, `-bloomThreshold <pct>` (Standard 5), `-bloomDebug` (zeigt nur, was glüht).

**Befunde auf dem Weg:**
- Schwelle auf das ganze Bild (erste Fassung): Schnee und weiße Wände wurden milchig (lights-out 73 % der Pixel anders) → verworfen, jetzt nur was das Spiel als Licht zeichnet.
- Explosionen glühten erst nicht: der Partikel-Atlas zeichnet vormultipliziert (ONE / INV_SRC_ALPHA).
- Gebäude wurden ganz zum Leuchtkörper: der Nachtdurchgang (`meshmdlio.cpp` „emissive map effect“) liegt additiv über dem ganzen Modell. Ein Protokoll der glühenden Zeichenaufrufe (nur lokal) zeigte die Texturen. Farbigkeit als Maß taugt nicht (Nachtlicht färbt die Wände blau), Helligkeit ab 0,5 schon.
- Blitz in blitze.rep 583: ein untexturierter additiver Durchgang über den ganzen Bildschirm machte das Bild weiß → glüht nicht mehr.

**Prüfungen (x64, Launcher-Daten):**
- `-noBloom` gegen reines `dx11` `8e1b2eb823`: 19 Bilder aus 6 Prüf-Replays pixelgleich. lights-out 2400 flackert auch `dx11` gegen sich selbst (1 Pixel), bei Wiederholung gleich.
- Bildrate 1280×720, RTX 3060, je 2 Läufe an/aus: tournament-city ≈ 310 fps, emp-patriot ≈ 450 fps, Unterschied im Rauschen der Läufe.

**Offen:** Standardstärke und Schwelle festlegen, Nutzer-Urteil im Spiel; Modelle ändern ist erlaubt (Nutzer 2026-12-16), bisher war keines nötig.
