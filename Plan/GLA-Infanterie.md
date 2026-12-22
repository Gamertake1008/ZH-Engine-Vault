# GLA-Infanterie (Kollege)

Wunsch des Nutzers 2026-12-22: neue Infanterie für alle vier GLA-Fraktionen, dazu je ein eigenes Kommando; die vorhandenen Figuren angepasst und größer, „damit man die besser erkennt“.

**Stand 2026-12-22 abends: spielbar, aber nicht verteilt.** Zweig `kollege/gla-infanterie` (`9ee272c46f`, baut auf `kollege/gla-luft` auf). Modelle: `scripts/models/gla_inf` → `GlaInfanterieZH.big` (29 MB, 146 Dateien; braucht auch `GlaLuftwaffeZH.big`). Spieldaten: `GameData/Judgement/gla_infanterie.py`, `gla_luft_ki.py`, `Texte/GlaInfanterie.txt` → `JudgementDaten.big`.

| Fraktion | Einheit | Kosten | Bauzeit | Leben | Wirkung |
|---|---|---|---|---|---|
| GLA | MG-Schütze | 300 $ | 8 s | 150 | Maschinengewehr gegen Infanterie |
| GLA | Mörserschütze | 500 $ | 10 s | 120 | schießt über Mauern, gegen Gebäude |
| GLA | **Wüstenlöwe** | 1500 $ | 20 s | 300 | schweres MG, Salve aus 4 Raketen |
| Toxin | Giftsprüher | 350 $ | 8 s | 160 | Giftstrahl, räumt Gebäude |
| Toxin | Giftwerfer | 450 $ | 10 s | 140 | Kanister verseuchen den Boden |
| Toxin | **Skorpion** | 1500 $ | 20 s | 220 | Giftgewehr, Gasgranate |
| Stealth | Scharfschütze | 600 $ | 12 s | 100 | getarnt, sehr große Reichweite |
| Stealth | Schattenkämpfer | 400 $ | 9 s | 130 | getarnt, entdeckt Getarntes |
| Stealth | **Phantom** | 1500 $ | 20 s | 200 | getarnt, schießt Fahrer heraus, Sprengladungen |
| Demolition | Grenadier | 350 $ | 8 s | 140 | 3 Granaten hintereinander |
| Demolition | Fassläufer | 400 $ | 9 s | 180 | sprengt sich mit großem Fass |
| Demolition | **Sprengmeister** | 1500 $ | 20 s | 260 | Vierfach-Werfer, Zeit- und Fernladung |

Fett = Kommando: braucht den Palast, nur eines zugleich. Mörserschütze, Giftwerfer, Scharfschütze und Fassläufer brauchen den Waffenhändler.

**Vorhandene Infanterie:** alle Figuren neu gebaut (Rebell, Panzerfaust, Terrorist, Jarmen Kell, Entführer, Saboteur, Arbeiter, Stinger, Mob, Motorradfahrer), eigenes Aussehen je Fraktion, 1,2-fach gezeichnet (`Scale`; Werte und Regeln unverändert). Original bleibt der Selbstmord-Motorradfahrer (eigenes Skelett).

**Geprüft** mit [[Werkzeuge/gla-inf-apply.py]] (TEST-ONLY): alle 12 Einheiten baubar, Waffen und Fähigkeiten wirken, Kommando-Grenze, Verbesserungen, Knopfbilder, Fahne hissen und Erobern, alle Motorrad-Fahrer, Stinger-Stellungen, Sterben. KI baut alle Truppen und mehrere Kommandos. Gleichlauf: dieselbe KI-Partie zweimal, alle Prüfsummen gleich.

**Bildrate:** 400 Kämpfer zugleich im Bild 67 → 45 Bilder/s (je zweimal gemessen, 1600×900, RTX 3060). Grund: etwa achtmal so viele Eckpunkte, die der Prozessor biegt. Sparen ginge über gröbere Modelle in der Ferne; die LOD-Auswahl der Engine ist abgeschaltet.

**Offen:** Balance gegen Menschen, Mehrspieler, Bedienung mit der Maus, Raketen gegen Flugzeuge, eigene Stimmen (bisher die vorhandenen), Verteilen.
