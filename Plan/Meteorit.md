# Zufallsereignisse: Meteorit

Nutzer 2026-12-30: „es fällt random irgendwo irgendwann ein riesieges objekt vom himmel was die karte beeinflust“, dann „Meteorit bauen“. Gebaut auf Zweig `haupt/meteorit` (ab `d836f2568`), Ordner `Desktop\ZH-Ausfall`. **Seit 2026-12-30 mit Ja des Nutzers in `dx11` (`7fd32e6b7`), nur lokal, nicht verteilt.**

## Was der Spieler sieht
- Schalter **„Zufallsereignisse“** in der LAN-Lobby und im Gefecht, Vorgabe an, wird gemerkt. In AOD und Kampagne gibt es sie nicht.
- Erster Meteorit zwischen Minute 5 und 12, danach 8 bis 16 Minuten nach dem letzten.
- 24 s vorher: Alarm, Meldung, Balken oben mit Restzeit, Signal auf der Minikarte (Leertaste springt hin), Warnzeichen am Boden (jeder sieht die Stelle). Die letzten 7 s ist der Brocken am Himmel.
- Einschlag: 6000 Schaden bis 95, 600 bis 190 (nicht gegen Flugzeuge), Krater (Radius 120, Tiefe 20), Bäume weg.
- Der Brocken bleibt liegen und versperrt den Weg. Nachschub-Fahrzeuge bauen ihn ab (200 Kisten), dabei verschwinden Erzbrocken. Leer ist er weg.
- Nie in der Nähe eines Startplatzes (600) oder eines Gebäudes (210), nur auf ebenem Boden, der erreichbar ist.

## Wie es gebaut ist
- `RandomEventManager` (`GameLogic/System/RandomEvents.cpp`) rechnet in der Spiellogik mit dem Logik-Zufall, also bei allen gleich, auch in Replays. **Zufallszahlen werden nur gezogen, wenn die Option an ist**, deshalb bleiben alte Replays gleich.
- Option als `RE=1;` im Text der Spieloptionen, fehlt sie, ist sie aus. Zeitpunkte und Abstände stehen als Konstanten oben in der Datei.
- Spielstand: eigener Block `CHUNK_RandomEvents`. Das Warnzeichen am Boden wird nach dem Laden neu gezeichnet.
- Warnung nutzt `RADAR_EVENT_INFORMATION`; `UNDER_ATTACK` würde echte Angriffsmeldungen unterdrücken.
- Daten: `GameData/Judgement/**/Meteorit.ini`, `Texte/Meteorit.txt`, `Modelle/Meteorit`, Häkchen fügt `judgement_big.py` in die Fensterdateien ein. Modell, Zeichen und Töne aus `scripts/models/meteorit*.py`.
- **Braucht die neue `JudgementDaten.big`.** Neue exe mit alten Daten: kein Häkchen, also aus.

## Testen
`Werkzeuge/relay/meteorit-apply.py` nach `netztest-apply.py` (Testpatch, nie einchecken): `ZH_METEORIT=300` lässt ihn bei Bild 300 kommen. Mit `ki` nach `aod-menue-apply.py`: Gefecht gegen Computer, schreibt den Vorrat des Brockens mit.

## Geprüft
(2026-12-30, `7fd32e6b7`)

| Fall | Ergebnis |
|---|---|
| LAN, 2 Spieler, Warnung bis Einschlag | Prüfsummen gleich, kein Mismatch |
| Spielstand mitten in der Warnung geladen | 800 von 800 Bildern gleich, Einschlag inbegriffen |
| Spielstand nach dem Einschlag geladen | 600 von 600 Bildern gleich |
| Abbau mit Lastern, Chinook und Arbeitern | 200 Kisten, rund 15.000 $, Brocken verschwindet, Laster fahren zum nächsten Lager |
| Echte Auslosung im Gefecht | erster Einschlag nach 11:40 Minuten, der Computergegner baut mit ab |
| Mehrere hintereinander (Alpine Assault) | jedes Mal ein anderer Ort, kein Absturz |
| 10 Prüf-Replays ohne Zusatzdaten | 10 von 10 gleich der Referenz |
| 10 Prüf-Replays mit alten und mit neuen Daten | gleich der Fassung vor dem Meteoriten |

Mit `-Mod` meldet `pruef-replays.ps1` immer 0 von 10, denn die Referenz gilt ohne Zusatzdaten. Dann die `InGame:`-Werte der Ausgaben gegen die Fassung davor vergleichen.

Nicht geprüft: Rückkehr nach Verbindungsabbruch während der Warnung (nutzt denselben Spielstand), Spiel übers Relay.
