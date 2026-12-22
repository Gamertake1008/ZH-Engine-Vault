# GLA-Luftwaffe (Kollege)

Wunsch des Nutzers 2026-12-22: Flugzeuge für die GLA im Stil ihrer Fahrzeuge (Luftkampf, Bomber, Selbstmord-Drohne, Hubschrauber), dazu ein Flughafen und **für jede Unterfraktion (Toxin, Stealth, Demolition) ein eigenes Modell**.

**Stand 2026-12-22: nur die Modelle, noch nicht im Spiel benutzbar.** Zweig `kollege/gla-luft` (`scripts/models/gla_luft`), nichts verteilt. Alles aus Code erzeugt, keine Teile aus fremden Mods.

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

Geprüft: im Spiel auf eigenem Desktop aufgenommen (Farben, Spielerfarbe, Schatten, alle Schadenszustände). **Nicht geprüft:** Starten, Landen, Parken, Nacht- und Schneefassung, Aufbau-Zustand.

![[Plan/gla-luft-flugzeuge.jpg]]
![[Plan/gla-luft-flugplaetze.jpg]]
![[Plan/gla-luft-flugplaetze-schaden.jpg]]
![[Plan/gla-luft-flugzeuge-schaden.jpg]]

## Offen, bis man sie spielen kann
Objekte und Waffen, Bau-Knöpfe und Bilder, Texte DE/EN, Kosten und Balance, KI. Danach brauchen alle Spieler dieselbe Version, alte Replays passen nicht mehr.
