# Replays für die Prüflücken

Aufgenommen mit der selbst gebauten `generalszh.exe` vom Zweig `dx11` (Commit steht je Zeile dabei). Jedes Replay ist mit derselben exe bis zum Ende abgelaufen, ohne Meldung über eine Abweichung (`generalszh.exe -headless -replay <name>.rep`, Exitcode 0). Wozu: [[Plan/DirectX11]], „Bekannte Prüflücken“. Zum Abspielen die Datei in den Replay-Ordner der Nutzerdaten kopieren (`-replay` sucht nur dort, Unterordner gehen: `-replay pruefluecken\lights-out.rep`).

| Datei | Karte | exe (Commit) | Länge (Frames) | Was zu sehen ist |
|---|---|---|---|---|
| `lights-out.rep` | Lights Out | `bddba6f8` | 6.400 (3:33) | Nacht, fallender Schnee in jedem Bild, Schnee-Modelle, Scheinwerfer; 1 Spieler gegen 3 KI (leicht) |
| `bitter-winter.rep` | Bitter Winter | `bddba6f8` | 2.103 (1:10) | Fallender Schnee bei Tag in jedem Bild, Schnee-Modelle, Kartenrand (Frame 900); 1 gegen 1 KI (schwer) |
| `winding-river.rep` | Winding River | `bddba6f8` | 2.584 (1:26) | Fluss in jedem Bild, Regen (Striche über dem Wasser), Brücke (Frame 900); 1 gegen 1 KI (schwer) |
| `tournament-city.rep` | Tournament City | `bddba6f8` | 18.042 (10:01) | Nacht, viele Einheiten und Fraktionen, Explosionen, Laser, Partikelkanone; 1 Spieler gegen 5 KI (schwer). Die Kamera bleibt in der Nähe der eigenen Basis: **kein Fluss im Bild** (Fluss: Winding River) |
| `emp-patriot.rep` | Tournament Desert | `bddba6f8` | 12.732 (7:04) | EMP-Kugeln (Texture-Mapper **Grid**, Modell `EXEMPSPHERE`) bei jedem Treffer der EMP-Patriot-Batterien; Superwaffen-General gegen 1 KI China (schwer). Aufgenommen 2026-12-07 vom Nutzer für die Prüflücke „Texture-Mapper“ |

## Frames für den Bildvergleich
Ausgesucht 2026-12-07 aus Bildern alle 300 Frames. Jede Liste wurde zweimal mit derselben exe aufgenommen und mit `imagediff --tolerance 0 --max-bad-percent 0` verglichen: alle 37 Bilder pixelgleich (0 abweichende Pixel). Bildgröße 1280 × 720.

| Datei | Frames (`-captureFrames`) | Beispielbild |
|---|---|---|
| `lights-out.rep` | `300,2100,2400,4200,5400,5700,6000` | ![[lights-out-frame2400.jpg]] |
| `bitter-winter.rep` | `300,900,1200,1800,2100` | ![[bitter-winter-frame2100.jpg]] |
| `winding-river.rep` | `600,900,1500,2100,2400` | ![[winding-river-frame600.jpg]] |
| `tournament-city.rep` | `2100,3300,5100,5400,6900,9900,10200,11400,12600,13500` | ![[tournament-city-frame5400.jpg]] |
| `emp-patriot.rep` | `3600,3750,5850,6000,6750,7050,7800,11100,11250,11400` | ![[emp-patriot-frame3750.jpg]] |

- **Tournament City ab Frame 13.800 nicht verwenden:** Dort weichen zwei Läufe derselben exe in Explosionen und Rauch ab (dynamische Detailstufe hängt an der echten Bildrate, [[Technik-Fallen]]). Bis Frame 13.500 waren alle 45 Bilder (alle 300 Frames) in zwei Läufen gleich.
- Lights Out, Bitter Winter, Winding River: alle Bilder alle 300 Frames waren in zwei Läufen gleich; die Auswahl nimmt die mit Gebäuden, Einheiten oder Fluss im Bild.
- EMP-Patriot: alle 84 Bilder alle 150 Frames waren in zwei Läufen gleich. Die Auswahl nimmt die Bilder, in denen eine EMP-Kugel groß im Bild ist; vor Frame 3.600 gibt es noch keine Treffer.
- Bitter Winter und Winding River sind kurz (1:10, 1:26), zeigen das Gesuchte aber in jedem Bild; neu aufnehmen ist nicht nötig.

## Noch offen
- Wasser-Gitter: nur auf Generals-Kampagnenkarten (CHI03, GLA01, USA06), siehe [[Plan/DirectX11]].
