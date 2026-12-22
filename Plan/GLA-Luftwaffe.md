# GLA-Luftwaffe (Kollege)

Wunsch des Nutzers 2026-12-22: Flugzeuge für die GLA im Stil ihrer Fahrzeuge (Luftkampf, Bomber, Selbstmord-Drohne, Hubschrauber), dazu ein Flughafen und **für jede Unterfraktion (Toxin, Stealth, Demolition) ein eigenes Modell**.

**Stand 2026-12-22 abends: spielbar, aber nicht verteilt.** Zweig `kollege/gla-luft`. Modelle: `scripts/models/gla_luft` → `GlaLuftwaffeZH.big` (74 MB). Spieldaten: `GameData/Judgement/gla_luft.py`, `gla_luft_ki.py`, `Texte/GlaLuft.txt`, `Ableitungen/GlaLuft.txt` → `JudgementDaten.big`. Alles aus Code erzeugt, keine Teile aus fremden Mods.

| Einheit | Kosten | Bauzeit | Leben | Bewaffnung |
|---|---|---|---|---|
| Feldflugplatz | 1200 $ | 30 s | 1200 | 4 Stellplätze und Landeplatz; braucht den Waffenhändler |
| Schrottjäger | 1000 $ | 12 s | 130 | 4 Raketen, gut gegen Flugzeuge |
| Fassbomber | 1600 $ | 20 s | 280 | 6 Fässer; Toxin: Gift, Demolition: stärker |
| Kamikaze-Drohne | 450 $ | 7 s | 60 | sprengt sich; Toxin: Gift, Demolition: stärker, Stealth: getarnt |
| Raketenhubschrauber | 1300 $ | 16 s | 200 | Bordgewehr und Raketensalven |

| Modell | Name | Zustände |
|---|---|---|
| Jäger | `JGGJET` | heil, beschädigt |
| Bomber | `JGGBOMB` | heil, beschädigt |
| Selbstmord-Drohne | `JGGDRONE` | heil, beschädigt |
| Hubschrauber | `JGGHELI` | heil, beschädigt |
| Flugplatz GLA | `JGGFLUG` | heil, beschädigt, fast zerstört |
| Flugplatz Toxin | `JGGFLUGT` | wie oben; Gifttanks, Rohre, Becken, grüne Lachen |
| Flugplatz Stealth | `JGGFLUGS` | wie oben; Tarnnetze, flacher Bunker statt Turm |
| Flugplatz Demolition | `JGGFLUGD` | wie oben; Bombenlager, Kran, Sprengstoff |

Jeder Platz hat zwei Pisten, vier Hangars und einen Hubschrauber-Landeplatz. Die Knochen heißen wie beim chinesischen Flugplatz (`RUNWAY1PARK1HAN` usw.).

**Geprüft** (Testeinbau [[Werkzeuge/gla-luft-apply.py]]): Bau durch den Arbeiter, Zerstörung, Loch und Wiederaufbau; Starten, Angreifen, Landen, Parken und Nachladen aller vier; Tag sowie Nacht mit Schnee; Bedienleiste. KI-Partie (5 brutale GLA, alle vier Fraktionen, 10 min): alle bauen Flugplatz und Flugzeuge, Bomber fliegen mehrere Angriffe. Dieselbe KI-Partie zweimal: Prüfsummen gleich. Mit Release-Daten rechnet die neue exe wie die alte ([[Werkzeuge/gla-luft-gleich.py]], tournament-city).
**Nicht geprüft:** Balance gegen Menschen, Mehrspieler zwischen zwei PCs, Klick auf die Knöpfe von Hand, leichte KI (baut keinen Flugplatz, Absicht), Herausforderungs-Generäle (`GC_…`, unverändert).

![[Plan/gla-luft-im-spiel.jpg]]
![[Plan/gla-luft-nacht-schnee.jpg]]
![[Plan/gla-luft-leiste.jpg]]
![[Plan/gla-luft-flugzeuge.jpg]]
![[Plan/gla-luft-flugplaetze.jpg]]
![[Plan/gla-luft-flugplaetze-schaden.jpg]]
![[Plan/gla-luft-flugzeuge-schaden.jpg]]

## Engine
- `JudgementSkirmishScripts.scb`: `SkirmishScripts.scb` liegt beim Spieler lose und geht jeder `.big` vor. Darum nimmt das Spiel unsere Fassung unter eigenem Namen, wenn es sie gibt (`SidesList.cpp`), und rechnet sie in die Prüfsumme ein (`GlobalData.cpp`).
- `AttackLocomotorDistance` (JetAIUpdate): die Drohne fliegt hoch an und stürzt erst auf den letzten 190 Einheiten herab. Ohne das Feld bleibt alles wie bisher.

## Beim Verteilen beachten
- `GlaLuftwaffeZH.big` wird die **achte** Pflicht-`.big` im Release-Ordner. Sie gehört mit `JudgementDaten.big` und der exe zusammen.
- Alle Spieler brauchen dieselbe Version. Alte Replays passen dann nicht mehr.
- Vorher `origin/dx11` einmischen. Hochladen nur mit Ja des Nutzers.
