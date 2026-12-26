# Beitritt in laufende Partien (Nutzerwunsch 2026-12-18)

Nutzer: „möglich eine partie zu joinen wenn sie schon gestartet ist?“, dann „ein pause menu wie in redalert 3 … wäre super wenn wir jetzt damit anfangen“. Auf die Frage, wer beitreten soll: „doch ein neuer spieler geht schon wenn die lobby mit ein platz weniger gestartet ist bspw 5/6 spielern“.

## Ziel
Eine LAN-Partie startet mit freien Plätzen (z. B. 5 von 6). Später kommt ein Spieler dazu: **alle halten an**, sehen ein Fenster „Spieler X tritt bei …“ mit Fortschritt, der Neue bekommt den Spielstand, dann laufen alle im selben Logik-Bild weiter. Der Neue spielt den freien Platz mit **eigener Basis** (Start-Einheiten auf der freien Startposition).

## Warum es nicht einfach geht
Zero Hour rechnet auf jedem PC das ganze Spiel (Gleichschritt), über das Netz gehen nur Befehle. Wer später kommt, braucht den kompletten Spielstand und muss danach **Bild für Bild genau gleich** rechnen wie die anderen, sonst sofort Mismatch.

## Etappen
1. **Geladenes Spiel läuft exakt weiter** (ohne Netz messbar, siehe „Messen“). Fast fertig, siehe Stand.
2. **Spielstand übers Netz:** Gastgeber speichert in den Speicher statt in eine Datei, schickt ihn in Stücken (wie die Karten-Übertragung), der Neue lädt aus dem Speicher.
3. **Freier Platz + Pausenfenster:** Beim Start bleibt jeder freie Platz als reservierter, inaktiver Spieler mit Startposition bestehen. Ein neuer Netzwerk-Befehl „Beitritt“ (im selben Logik-Bild auf allen Rechnern) schaltet ihn frei und setzt die Start-Einheiten. Fenster mit Fortschritt bei allen. Alte Replays enthalten den Befehl nie, bleiben also gleich.
4. **Test zu zweit** (LAN/Radmin, Nutzer oder Kollege).

## Stand
**Etappe 1 fast fertig (2026-12-26)** auf `haupt/mercer` in `34811ada0` (die Einzelschritte stehen auf `haupt/beitritt-mercer`). Etappe 2 ist noch nicht begonnen.

**Gemessen:** Computer gegen Computer auf Twilight Flame, je drei Völker, gespeichert zwischen Bild 10.000 und 22.000, danach 2.500 Bilder lang jede Prüfsumme gleich. Auch Winding River und Tournament Desert gleich. Kampagne und Menschen als Spieler sind nicht gemessen.

**Offen, zwei Partien weichen ab** (`weiterlauf-ki.py`, Twilight Flame):
- Saat 43 (GLAStealthGeneral,AmericaAirForceGeneral,JudgementMercer, ab 20000): ab Bild 20017, `AirF_AmericaJetStealthFighter`, Spiel läuft danach auseinander.
- Saat 45 (JudgementMercer,ChinaTankGeneral,GLADemolitionGeneral, ab 11000): ab Bild 11283 für 49 Bilder, `Demo_GLAVehicleTechnicalChassisThree`, danach wieder gleich.

**Was fehlte** (alles auch in den verteilten Fassungen bis Build 81, dort nach dem Laden spürbar):
- **Einheiten:** Ziel und Angriffszustand beim Bewachen (fuhren zur Kartenecke, GLA-Tunnelwachen konnten abstürzen), Ziel gelenkter Bomben, EMP-Wolke wirkte zweimal, Schüsse mit Verzögerung verschwanden, Reparatur-Bagger fuhr zur Kartenecke.
- **Zustände:** Ein Automat speicherte nur den aktuellen Zustand. Andere Zustände merken sich aber etwas bis zum nächsten Mal. `State::remembersLastVisit` meldet das für alle Bewegungszustände, `StateMachine::savesAllStates` speichert bei Angriffen alle.
- **Computerspieler:** wartende Folgebefehle eines Trupps (`m_nextScriptInSequence`), Merkspeicher der Bedingungen (`Condition::m_customData/-Frame`, Bereit-Bild bei `SKIRMISH_SPECIAL_POWER_READY`), eigene Skript-Kopien der Trupp-Vorlagen samt Wartezeit, gewählter Gegner.
- **Spiel:** Siegzustand (Besiegte wurden noch einmal besiegt), nächste Objektnummer, Reihenfolge in den Zellen, anstehende Kollisionen (das Update nach dem Laden führte sie vorzeitig und in anderer Reihenfolge aus).

**Regel für neue Felder:** speichern, Version der Klasse erhöhen, unter `if( version >= N )` lesen. Alte Spielstände laden dann weiter.

## Messen
- `Werkzeuge/spielstand/weiterlauf-ki.py`: Lauf A speichert und spielt weiter, Lauf B lädt; vergleicht die Prüfsumme je Bild und nennt die Teile, die abweichen. Fasst `Options.ini` nicht an.
- `beitritt/zufall-apply.py`: Testpatch mit Protokollen je Bild (Zufall, Zustandswechsel, Wegsuche, Gruppen, Schaden, Nebel), `beitritt/zufall-vergleich.py` und `beitritt/stapel.py` lösen die Aufrufer auf.
- `feld-fehlt.py`, `basis-fehlt.py`: suchen Felder und Basisklassen, die `xfer` auslässt.
