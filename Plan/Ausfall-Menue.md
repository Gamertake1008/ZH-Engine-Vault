# Ausfall-Menü (Mitspieler verliert die Verbindung)

Nutzer 2026-12-30: „ein Menü, das angezeigt wird, sobald jemand raus ist … und man kann entscheiden, ob die KI übernimmt oder nicht“, danach „mach wie du das am bestens findest“. Gebaut auf Zweig `haupt/ausfall` (ab `be6cbc9bb`, dem Stand von Build 98/99), Ordner `Desktop\ZH-Ausfall`. **Seit 2026-12-30 in `dx11` (`31402a0bd`), nur lokal: nicht gepusht, nicht verteilt**, das entscheidet der Nutzer. Alle Mitspieler brauchen dieselbe Version (neue Felder in zwei Netznachrichten).

## Was der Spieler sieht
- Nach 5 s ohne neues Bild steht das Spiel und das Menü öffnet sich: wer fehlt, wie viele Sekunden bleiben, wer was gewählt hat, dazu Chat und „Spiel verlassen“.
- **60 Sekunden warten** (beliebig oft), **KI übernimmt**, **Armee bleibt stehen** (niemand steuert sie, sie geht nicht an Verbündete).
- Mehr als die Hälfte der Anwesenden entscheidet sofort. Sonst zählt die größte Gruppe, sobald alle gewählt haben oder die Zeit um ist; bei Gleichstand der Gastgeber, ist er weg, der erste noch anwesende Spieler. Wählt niemand, übernimmt nach 60 s die KI.
- Kommt der Spieler vorher zurück, schließt sich das Menü und es geht weiter. Kommt er später, holt er alles nach und bekommt seine Armee zurück, egal ob KI oder stehen gelassen.
- Der Betroffene sieht online „Deine Verbindung ist weg“ und kann nichts über die anderen entscheiden.

## Wie es gebaut ist
- `DisconnectManager` (Core, GameNetwork): Jeder zählt die Stimmen selbst, **ausführen darf nur einer**, der nächste Paket-Router. Er schickt `DISCONNECTPLAYER` und `DESTROYPLAYER` mit der Wahl; daraus wird bei allen im selben Bild `MSG_SELF_DESTRUCT`. Deshalb kein Mismatch, auch wenn zwei Spieler kurz verschieden zählen.
- `MSG_SELF_DESTRUCT` hat ein drittes Argument (Armee stehen lassen: `Player::leaveWithoutControl`). Ältere Replays haben es nicht und laufen unverändert.
- **Eigene Leitung:** Das Relay antwortet auf jedes JOIN, auch wenn sonst niemand da ist. Steht das Spiel, fragt es jede Sekunde; 3,5 s Stille heißt: Die eigene Leitung ist weg (`NetRelay::getSilence`). Am Server ist nichts geändert. Im lokalen Netz geht das nicht: Wer dort die Mehrheit verliert, bekommt die Knöpfe mit dem Hinweis, dass es an ihm liegen kann, und die KI übernimmt nicht von allein (Ausnahme: zu zweit, da spielen wie bisher beide weiter).
- **Rückkehr:** Wer niemanden mehr hört, fragt jede Sekunde nach, ob die anderen ohne ihn weiterspielen, und gibt dabei nichts auf. Erst eine Antwort startet die Rückkehr. Vorher hat der Letzte endlos gewartet, wenn zwei von dreien ausfielen (am alten Stand nachgestellt).
- **Aussehen (Nutzer „menü verbessern“, `d836f2568` auf `haupt/ausfall`, noch nicht in `dx11`):** Zeitbalken (grün, ab der Hälfte orange, letzte 10 s rot), je Entscheidung eine Farbe (warten grün, KI blau, stehen lassen orange, auch in der Liste der Stimmen), Rahmen um die eigene Wahl, der Chat füllt den freien Platz. Alles in `DisconnectWindow.cpp`.
- Menü: benutzt die Bedienelemente aus `DisconnectScreen.wnd` des Originals und ordnet sie im Code um, also **keine neue .big**. Texte im Code, Deutsch und Englisch (`getDisconnectText`).

## Geprüft (2026-12-30, `31402a0bd`)
Prüfsummen überall gleich, kein Mismatch. „Relay“ = `relay.py` auf demselben PC. Läufe vor den beiden Korrekturen unten sind mit * markiert.

| Fall | Ergebnis |
|---|---|
| LAN, 3 Spieler: einer weg, KI* | geht für alle weiter |
| LAN, 3 Spieler: Gastgeber und ein Mitspieler zugleich weg* | der Letzte spielt weiter (alter Stand: hing endlos) |
| LAN, 3 Spieler: 14 s weg, niemand drückt* | Menü schließt sich, normal weiter |
| LAN, 3 Spieler: 40 s weg, „Armee bleibt stehen“* | kommt zurück und hat seine Armee |
| LAN, 4 Spieler: Gastgeber 40 s weg, KI | kommt zurück |
| Relay, 2 Spieler: 30 s weg, KI* | kommt zurück (alter Stand: beide spielten getrennt weiter) |
| Relay, 2 Spieler: Gastgeber für immer weg, niemand drückt | KI übernimmt nach 60 s |
| Relay, 3 Spieler: Gastgeber 30 s weg, KI (2 Läufe) | kommt ohne Stockung zurück |
| Relay, 3 Spieler: Gleichstand Armee stehen / KI | die Stimme des ersten Anwesenden gilt |
| Relay, 3 Spieler: 80 s weg, beide „Warten“* | alle warten, dann normal weiter |
| Relay, 4 Spieler: Gastgeber und ein Mitspieler für immer weg* | KI übernimmt beide |
| Relay, 4 Spieler: 2 Stimmen KI gegen 1 Stimme stehen lassen | KI |
| Relay, 3 Spieler: Fraktion ohne KI, mit Knopf und ohne | Armee bleibt stehen, Rückkehr geht |
| 10 Prüf-Replays | 10 von 10 gleich der Referenz |

## Dabei gefunden und behoben
- **Fraktion ohne KI wurde gelöscht (auch in Build 98/99):** Für `GLASchrottbaronGeneral` und `ChinaDonnerGeneral` gibt es keine Gefechts-KI. „KI übernimmt“ scheiterte still, die ganze Armee wurde zerstört und eine Rückkehr war unmöglich. Jetzt bleibt sie stehen, der KI-Knopf ist grau und das Menü sagt warum (`Player::hasSkirmishAI`).
- **20 Sekunden Stillstand nach der Rückkehr** (ab drei Spielern, in 3 von 3 Läufen mit alter Fassung): Der Router liefert Bildzähler im Namen anderer Spieler nach und gab ihnen Nummern aus dem eigenen Zähler. Hatte eine echte Nachricht dieses Spielers dieselbe Nummer, wurde eine von beiden als doppelt verworfen. Jetzt liegen die Nummern weit weg (`ConnectionManager::getFrameInfoID`).

## Offen
- Eine Gefechts-KI für Schrottbaron und Donner gibt es noch nicht; dann würde auch der KI-Knopf dort gehen.
- Wer im Menü selbst „Spiel verlassen“ drückt, wird nur getrennt: Seine Armee bleibt ohne KI stehen (wie vorher).
- Rückkehr in eine Online-Partie nach einem Programmabsturz geht weiterhin nicht ([[Plan/Relay]]).
- Überschrift und Verlassen-Knopf kommen aus den Spieldaten, auf dem Haupt-PC also englisch.
- Noch kein Test über den echten Server und zwischen zwei PCs (geprüft mit lokalem Relay, alle Spiele auf einem PC).

## Nachstellen
Testpatches (nie einchecken): `netztest-apply.py`, danach `ausfall-apply.py`, bauen wie in [[Plan/Relay]], hinterher `git checkout -- GeneralsMD Core`. Dann `netztest.py … --weg "0:300:30;1:300:0" --knopf "1=AI:3,Idle:2;2=Wait:1"`: Spieler 0 ist ab Bild 300 für 30 s weg, Spieler 1 für immer; die Knöpfe werden so viele Sekunden nach dem Öffnen gedrückt. Umgebung: `ZH_AUSFALL_DEUTSCH=1` für deutsche Texte, `ZH_NETZTEST_VOELKER=China,America,…` für feste Fraktionen (**immer setzen**, sonst wählt der Zufall eine ohne KI). Protokolle `ausfall<n>.txt` im Ausgabeordner.
