# AOD: Wellen-Verteidigung

Auftrag des Nutzers (26.12.2026): eigener Spielmodus „Art of Defense“, modern statt altmodisch, auf einer großen eigenen Karte. Fremde AOD-Karten sind nur Anschauung, daraus wird nichts übernommen.

## Festgelegt vom Nutzer
| Schwierigkeit (Stufe des Computergegners) | Wellen |
|---|---|
| Leicht | 25 |
| Mittel | 45 |
| Schwer | 100 |

- Ein einziger Weg. Stärke fest für 4 Spieler, auch wenn man allein spielt: Das ist die Herausforderung.
- Jede Welle hat einen Boss. Wellen und Bosse werden immer stärker.
- Fahrzeuge und Bosse greifen keine Gebäude und Bodentruppen an, sie fahren nur zum Ziel. In jeder Welle fährt Flugabwehr mit, die auf Flugzeuge schießt.
- **Die nächste Welle kommt erst, wenn die vorige ganz vernichtet ist.**
- Bosse haben die zehnfachen Trefferpunkte und leuchten dezent am Boden in der Farbe des Angreifers.
- Der EMP-Turm des Superwaffengenerals ist auf dieser Karte gesperrt (zu leicht damit). In normalen Partien bleibt er.
- **Kommt ein einziger durch, ist die Partie verloren.** Keine Leben.
- Die Mengen sollen übertrieben groß sein („40 enemys in welle 9 ist ja garnichts“).

## So funktionieren die alten Karten (Skripte von acht Karten nachgezählt)
- Abgesenkter Weg, daneben Ebenen zum Bauen; 15 bis 30 Wellen nach Uhr; verloren, sobald etwas ankommt; alles in Karten-Skripten.
- Einheiten je Welle und Weg: Boss Battle 6–24, Extreme Spiral 15–80, Art of Defense v02 40, Valkyrie 20–165, General & his Army 100, Air AOD 50–665, We against the World 55–700. Meist 3 bis 4 Wege zugleich.
- „Volcanic Winter AOD“ von NeoMaurice nicht anfassen: Der Nutzer warnt, dass sie das Spiel abstürzen lässt.

## Wellensteuerung (Engine, `GameLogic/AodWaves.h/.cpp`, `TheAodWaves`)
Im Spiel statt in Karten-Skripten: Eine Karte kennt höchstens 16 Seiten, wir haben mehr Generäle. Außerdem gehen so Speichern, Netzwerk und Anzeige.

- **Eine Karte wird zur AOD-Karte** durch Blöcke `AodWaves EASY|MEDIUM|HARD` in ihrer `map.ini` und die verketteten Wegpunkte `AOD_Weg_01` … `AOD_Kern`. Ohne Computergegner bleibt sie eine normale Karte.
- **Angreifer** ist der Computer auf Startplatz 5, sonst der erste. Er bekommt Platz 5; wer dort saß, bekommt seinen. Alle anderen sind ein Team, auch weitere Computer (die bauen normal mit). Der Angreifer hat keine Basis, keine Skripte und keine KI.
- **Fahren:** genau auf dem Weg, sieben nebeneinander, durch einander hindurch. So staut sich nichts, und es braucht keine Wegsuche. Bleibt einer stehen (EMP, Übernahme), fährt er weiter, sobald er kann.
- Auf dem Weg darf niemand bauen (100 Einheiten links und rechts), nur Sprengfallen.
- Die Verteidiger sehen die ganze Karte. Geld: fester Betrag je Welle für jeden, dazu Kopfgeld in Prozent des Preises.
- **Tor:** Die nächste Reihe kommt, sobald die vorige weit genug weg ist (nach Länge der Fahrzeuge, höchstens 6 s).
- Ist das Feld leer, kommt die nächste Welle nach 12 Sekunden. Eine Uhr gibt es nur vor der ersten Welle.
- **Flugabwehr:** Gruppen mit `AntiAir` fahren mit und schießen nur auf Fliegendes (`mayAttack` in `WeaponSet.cpp`). Sie steht vor jeder Fahrzeugart, sonst kommt sie nicht zum Schuss.
- **Leuchten der Bosse:** `W3DModelDraw::updateBossGlow`. Dabei Fehler im Original behoben: Leuchtende Bodenmarken waren immer blau (`Shadow.h`).
- Heilung in Prozent (Propaganda, Selbstheilung) rechnet mit den normalen Trefferpunkten des Fahrzeugs. Sonst war der Kaiser-Boss unbesiegbar.
- Anzeige oben: Welle, Gegner, Zeit, Boss mit Lebensbalken (`InGameUI::drawAodWaves`, Texte `Texte/Aod.txt`).
- Modelle aller Wellen werden beim Laden vorbereitet (`SidePreload`).

## Wellen
- `scripts/karten/aod_wellen.py <Kartenordner>` schreibt die `map.ini`. Jede Welle hat eine Anzahl Fahrzeuge und ein Budget an Trefferpunkten: 35 % Boss (jede 25. und die letzte 45 %), der Boss danach mal zehn, der Rest gleichmäßig auf bis zu drei Fahrzeugarten. Wenige Trefferpunkte je Fahrzeug (mindestens 30 %) sind gewollt: Masse, die umfällt.

| Stufe | Fahrzeuge erste → letzte Welle | Erste Welle nach | Geld je Welle | Kopfgeld |
|---|---|---|---|---|
| Leicht | 84 → 280 | 150 s | 1500 $ | 3 % |
| Mittel | 126 → 420 | 120 s | 1500 $ | 3 % |
| Schwer | 168 → 560 | 90 s | 1500 $ | 2,5 % |

Dazu Flugabwehr: 12 % der Menge jeder Fahrzeugart.

- Welle 7, 17, 27 … kommt aus der Luft mit einem Luftschiff: ein Drittel der Menge und 80 % des Budgets, weil Flieger viel schneller am Ziel sind. Der letzte Boss ist der Super-Mech.
- Schwere Kolonnen brauchen bis zu 100 s durch das Tor. Mehr Fahrzeuge verlängern also nur die Partie.
- Messen: `Werkzeuge/aod-test-apply.py` stellt für festes Geld je Minute Türme gleichmäßig an den Weg und schreibt je Welle mit, wie weit der vorderste Gegner kam. `ZH_AOD_WELLE` beginnt bei einer späten Welle.

**Gemessen (27.12.2026), nur Türme, kein einziges Fahrzeug, kein Flugzeug.** „Weg“ = wie weit der vorderste Gegner kam:

| Stufe | Geld für Türme | Welle 1 | Danach | Späte Wellen |
|---|---|---|---|---|
| Leicht | 7.000 $ je Minute | 73 % | 44–56 % (bis 6) | 53–66 % (23 und 24, Türme für 950.000 $) |
| Leicht | 12.000 $ je Minute | 58 % | 31–46 % (bis 7) | |
| Mittel | 14.000 $ je Minute | 73 % | 37–46 % (bis 5) | |
| Schwer | 30.000 $ je Minute | | | 64 % (95, Türme für 20 Mio. $) |

- Eine Welle dauert 4 bis 11 Minuten. Ganze Partie grob: Leicht über 2 Stunden, Mittel über 4, Schwer über 12. Speichern und Laden geht, das geladene Spiel läuft exakt gleich weiter.
- Bildrate: Leicht, Welle 23 mit 316 Gegnern und 288 Türmen, höchstens 6,2 ms je Bild (1600 × 900).
- Flugabwehr: 8 schwebende Comanches fallen in 20 bis 30 Sekunden, Gebäude bleiben bei 100 %.

## Karte „AOD Eisental“
- 500 × 500 Felder, Alpental mit verschneitem Rand. Skript `scripts/karten/aod_karte.py`, Ergebnis in `GameData/Judgement/Karten`.
- Ein Weg (12.760 Einheiten) in Schlangenlinie: Tor oben links, drei Bahnen, Kern unten rechts.
- Vier Hochebenen zwischen den Bahnen als Startplätze: 1 und 2 hinten, 3 und 4 vorn. Zehn Rampen, Dorf und neutrale Gebäude im Süden.
- 7 Zellen links und rechts der Wegmitte bleiben frei von Trümmern.
- **Kern:** Reaktor mit blauer Energiekugel und zwei drehenden Ringen, unzerstörbar (`Object/AodKern.ini`, Modell `scripts/models/aod/kern.py` = `JGXKRN` in `SuperwaffenZH.big`). Sein Licht ist fest blau, weil er keinem Spieler gehört.
- Bauen: `python scripts/karten/aod_karte.py "GameData/Judgement/Karten/Sandbox Generaele/Sandbox Generaele.map" "GameData/Judgement/Karten/AOD Eisental"` (fester Startwert). Bricht ab, wenn Tor, Hochebene oder Hinterland nicht erreichbar oder eine Baufläche uneben ist.
- Bilder ohne Mausklick: `Werkzeuge/aod-foto.py` (Kunst-Replay, unsichtbarer Desktop).
- Falle: Gezeichnet wird nur bis zum Spielrand, der Rand dahinter bleibt schwarz. Felswände gehören deshalb ins Spielfeld.

![[AOD-Eisental.jpg]]

## Menü
Einzelspieler → „ART OF DEFENSE“ (unter „Gefecht“). Der Knopf öffnet die Gefechtsseite mit fester AOD-Karte und einem leichten Gegner; dessen Stufe bestimmt die Zahl der Wellen. Die Einstellungen liegen getrennt in `Skirmish_AOD.ini`, das normale Gefecht bleibt unberührt. Startgeld beim ersten Mal 10.000 $.
- Knopf: `GameData/Judgement/aod_menue.py` (leitet `MainMenu.wnd` und `WindowTransitions.ini` vom Original ab). Engine: `SkirmishPreferences::setAodMode`.
- Prüfen ohne Maus: `Werkzeuge/aod-menue-apply.py`.
- **Falle beim Testen:** Das Gefecht des Nutzers stand auf 1.000.000 $ Startgeld. Damit ist jede Welle zu leicht.

![[AOD-Kern-und-Knopf.jpg]]

**Stand 27.12.2026:** Karte, Wellen, Kern und Knopf sind verteilt ([[Plan/Roadmap]]).

## Reihenfolge
1. ~~Karte~~
2. ~~Wellensteuerung im Spiel~~
3. ~~Wellen und Bosse ausmessen~~ (mit Türmen; mit echter Armee muss der Nutzer urteilen)
4. ~~Eigenes Modell für den Kern~~
5. ~~Knopf im Menü~~
6. Test durch den Nutzer, Mehrspieler, danach Balance
