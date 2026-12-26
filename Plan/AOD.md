# AOD: Wellen-Verteidigung

Auftrag des Nutzers (26.12.2026): eigener Spielmodus „Art of Defense“, modern statt altmodisch, auf einer großen eigenen Karte. **Zuerst die Karte, danach der Modus-Knopf im Menü.** Fremde AOD-Karten sind nur Anschauung, daraus wird nichts übernommen.

## Festgelegt
| Schwierigkeit (Stufe des Computergegners) | Wellen |
|---|---|
| Leicht | 25 |
| Mittel | 45 |
| Schwer | 100 |

- Wellen werden immer mehr und stärker, die Bosse auch.

## So funktionieren die alten Karten (9 Stück ausgewertet)
- Ein flacher, abgesenkter Weg, daneben eine leere Ebene zum Bauen. Truppen erscheinen am Anfang und laufen feste Wegpunkte ab.
- 15 bis 30 Wellen nach Uhr. Schwerer heißt nur: mehr vom Gleichen (bis 120 Flugzeuge auf einmal).
- Verloren, sobald etwas im Zielbereich ankommt.
- Alles steckt in Karten-Skripten.

## Was wir anders machen
1. **Wellensteuerung im Spiel selbst statt in Karten-Skripten.** Eine Karte kann höchstens 16 Seiten beschreiben, wir haben mehr Generäle: Je nach gewähltem Gegner käme sonst keine Welle. Außerdem gehen so Anpassung an die Spielerzahl, Speichern, Beitritt und Anzeigen. Der Modus-Knopf setzt später darauf auf. Die Karte liefert nur Wegpunkte mit festen Namen.
2. **Echtes Gelände** mit drei Tälern, die sich vor dem Ziel vereinen. Es öffnen sich nach und nach mehr Täler.
3. **Ein Ziel mit Lebensbalken** (der „Kern“) statt „eine Einheit kommt durch, verloren“.

## Karte „AOD Eisental“
- 500 × 500 Felder, Alpental mit verschneitem Rand. Skript `scripts/karten/aod_karte.py`, Ergebnis in `GameData/Judgement/Karten`.
- Drei Täler von Norden: West, Mitte, Ost. Sie treffen sich im Süden am Kern.
- Vier Hochebenen als Startplätze: 1 und 2 hinten (leichter), 3 und 4 vorn. Von jeder führen zwei Rampen in die Täler.
- Startplatz 5 (Norden) gehört dem Angreifer.
- Wegpunkte: `AOD_West_01…`, `AOD_Mitte_01…`, `AOD_Ost_01…`, jeweils vom Tor bis `AOD_Kern`; Luft: `AOD_Luft_West/Mitte/Ost`.

![[AOD-Eisental.jpg]]

### Stand 27.12.2026: fertig, in der Testversion, nicht veröffentlicht
- Bauen: `py -3.14 scripts/karten/aod_karte.py "GameData/Judgement/Karten/Sandbox Generaele/Sandbox Generaele.map" "GameData/Judgement/Karten/AOD Eisental"` (4 s, fester Startwert). Bricht ab, wenn ein Tal, eine Hochebene oder ein Vorposten nicht erreichbar oder eine Baufläche uneben ist.
- Bilder ohne Mausklick: `Werkzeuge/aod-foto.py` (Kunst-Replay, unsichtbarer Desktop).
- Geprüft: zwei Computerspiele über 10 Spielminuten auf Schwer, beide bauen, sammeln und kämpfen (48.670 und 57.840 $ verdient), eines mit Sieger.
- Der Kern ist noch ein Platzhalter (Chemiefabrik) und braucht ein eigenes Modell.
- Bis die Wellensteuerung da ist, spielt sie sich wie eine normale Gefechtskarte.
- Falle: Gezeichnet wird nur bis zum Spielrand, der Rand dahinter bleibt schwarz. Felswände gehören deshalb ins Spielfeld.
- Falle: Zufällige Startplätze könnten einem Spieler Platz 5 geben. Das muss die Wellensteuerung verhindern.

## Reihenfolge
1. ~~Karte~~
2. Wellensteuerung im Spiel
3. Wellen und Bosse festlegen und ausmessen
4. Modus-Knopf im Menü
