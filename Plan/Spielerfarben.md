# Mehr Spielerfarben (2026-12-30)

Nutzer: „mehr farben hinzufügen“, gemeint sind die Spielerfarben beim Auswählen in der Lobby. Fertig auf `haupt/ausfall` (`d836f2568`), **nur lokal, nicht in `dx11`, nicht verteilt**. Verteilen heißt: neue exe **und** neue `JudgementDaten.big`.

- 16 statt 8 Farben: dazu Weiß, Grau, Braun, Oliv, Türkis, Magenta, Weinrot, Beige (Nummern 8 bis 15). Daten: `GameData/Judgement/Multiplayer/Spielerfarben.ini`, Namen in `Texte/Spielerfarben.txt`. Gilt für Gefecht, LAN und Online.
- **Reihenfolge nie ändern**, neue Farben nur hinten anhängen: Lobby und Replays speichern die Nummer.
- **„???“ lost nur unter den ersten acht** (`MultiplayerSettings::getNumRandomColors`). Die Auslosung läuft über den Logik-Zufall und würfelt bei belegter Farbe neu; mit 16 Farben würden alte Replays anders laufen.
- Ladebalken: Das Original hat nur für acht Farben Bilder (`LoadingBar_ProgressCenter0` bis `7`). Ohne Bild zeichnet `W3DGadgetProgressBarImageDraw` die Stücke in der Spielerfarbe.
- Beim Aussuchen: Namen stehen in der Spielerfarbe auf dunklem Grund, deshalb keine dunklen Farben (Dunkelgrün war unlesbar). Farbnamen in der Lobby höchstens etwa 8 Buchstaben.

Geprüft: zwei Partien mit je vier Spielern und allen acht neuen Farben (lokales Relay, eine davon mit Ausfall und Rückkehr), Prüfsummen gleich, kein Mismatch. 10 Prüf-Replays gleich der Referenz; mit `-Mod` geben Daten aus Build 98 und neue Daten bei allen zehn dieselben Schlüssel.

Nachstellen: nach `netztest-apply.py` und `ausfall-apply.py` noch `Werkzeuge/relay/farben-apply.py` im Engine-Ordner (nie einchecken), dann `ZH_NETZTEST_FARBEN=8,10,11,14` (Farbe je Spieler, öffnet beim Gastgeber die Farbliste) und `ZH_NETZTEST_UNTEN=1` (Liste nach unten geblättert).
