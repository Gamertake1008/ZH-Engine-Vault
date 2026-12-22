# GLA-Luftwaffe (Kollege)

Wunsch des Nutzers 2026-12-22: Flugzeuge für die GLA im Stil ihrer Fahrzeuge (Luftkampf, Bomber, Selbstmord-Drohne, Hubschrauber), dazu ein Flughafen und **für jede Unterfraktion (Toxin, Stealth, Demolition) ein eigenes Modell**.

**Stand 2026-12-22 abends: spielbar, verteilt als Build 70/71.** Zweig `kollege/gla-luft`. Modelle: `scripts/models/gla_luft` → `GlaLuftwaffeZH.big` (125 MB, 193 Dateien). Spieldaten: `GameData/Judgement/gla_luft.py`, `gla_luft_ki.py`, `Texte/GlaLuft.txt`, `Ableitungen/GlaLuft.txt` → `JudgementDaten.big`. Alles aus Code erzeugt, keine Teile aus fremden Mods.

| Einheit | Kosten | Bauzeit | Leben | Bewaffnung |
|---|---|---|---|---|
| Feldflugplatz | 1200 $ | 30 s | 1200 | 4 Stellplätze und Landeplatz; braucht den Waffenhändler |
| Schrottjäger | 1000 $ | 12 s | 130 | 4 Raketen, gut gegen Flugzeuge |
| Fassbomber | 1600 $ | 20 s | 280 | 6 Fässer; Toxin: Gift, Demolition: stärker |
| Kamikaze-Drohne | 450 $ | 7 s | 60 | sprengt sich; Toxin: Gift, Demolition: stärker, Stealth: getarnt |
| Raketenhubschrauber | 1300 $ | 16 s | 200 | Bordgewehr und Raketensalven; Toxin: 4 Giftraketen, Demolition: stärker |

**Eigene Fassungen (Wunsch des Nutzers: „mehr Varianten, besonders in Bezug auf die Unterfraktionen“):** Toxin, Stealth und Demolition haben von allen vier Fluggeräten ein eigenes Modell mit eigenem Knopfbild. Der Stealth-Jäger ist getarnt, bis er angreift (1150 $).

| Nur diese Fraktion | Gerät | Kosten | Bauzeit | Leben | Wirkung |
|---|---|---|---|---|---|
| GLA | Gyrokopter | 700 $ | 9 s | 110 | Maschinengewehr, 2 Raketen, lädt in der Luft nach |
| GLA | Panzerfaust-Quadrokopter | 500 $ | 7 s | 70 | gegen Fahrzeuge |
| Toxin | Giftsprüher | 1100 $ | 14 s | 180 | 8 Giftwolken über eine große Fläche |
| Toxin | Gift-Quadrokopter | 500 $ | 7 s | 70 | Giftstrahl gegen Infanterie, räumt Gebäude |
| Stealth | Nachtsegler | 1700 $ | 20 s | 140 | getarnt, bis er feuert; 2 schwere Raketen |
| Stealth | Späh-Quadrokopter | 350 $ | 7 s | 60 | getarnt, ohne Waffen, entdeckt Getarntes |
| Demolition | Fliegende Bombe | 1800 $ | 20 s | 320 | stürzt sich ins Ziel, zerstört eine US-Kaserne |
| Demolition | Granaten-Quadrokopter | 600 $ | 7 s | 70 | 6 Granaten, lädt in der Luft nach |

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
**Fassungen und Spezialgeräte geprüft:** alle acht gebaut und im Einsatz (Ziel getroffen, Späher entdeckt getarnten Rebellen, Tarnung an und aus); alle vier KI-Fraktionen bauen Spezialgerät und Quadrokopter; KI-Partie zweimal gleich, alte und neue exe mit Release-Daten gleich.
**Nicht geprüft:** Balance gegen Menschen, Mehrspieler zwischen zwei PCs, Klick auf die Knöpfe von Hand, leichte KI (baut keinen Flugplatz, Absicht), Herausforderungs-Generäle (`GC_…`, unverändert).

![[Plan/gla-luft-fassungen.jpg]]
![[Plan/gla-luft-spezial.jpg]]
![[Plan/gla-luft-fassungen-im-spiel.jpg]]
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

**Fliegende Bombe abgeschwächt (2026-12-22, Wunsch des Nutzers nach dem Testspiel):** Kern 1200 Schaden im Umkreis 22 (vorher 38), Rand 200 bis 65 (vorher 500 bis 85). Szene aus `gla-luft-inf.rep`: 2 statt 14 Battlemaster zerstört, die Kaserne fällt weiter. Commit `7c81d2546b` auf `kollege/gla-infanterie` (nicht auf `kollege/gla-luft`).
