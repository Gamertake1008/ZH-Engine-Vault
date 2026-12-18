# Beitritt in laufende Partien (Nutzerwunsch 2026-12-18)

Nutzer: „möglich eine partie zu joinen wenn sie schon gestartet ist?“, dann „ein pause menu wie in redalert 3 … wäre super wenn wir jetzt damit anfangen“. Auf die Frage, wer beitreten soll: „doch ein neuer spieler geht schon wenn die lobby mit ein platz weniger gestartet ist bspw 5/6 spielern“.

## Ziel
Eine LAN-Partie startet mit freien Plätzen (z. B. 5 von 6). Später kommt ein Spieler dazu: **alle halten an**, sehen ein Fenster „Spieler X tritt bei …“ mit Fortschritt, der Neue bekommt den Spielstand, dann laufen alle im selben Logik-Bild weiter. Der Neue spielt den freien Platz mit **eigener Basis** (Start-Einheiten auf der freien Startposition).

## Warum es nicht einfach geht
Zero Hour rechnet auf jedem PC das ganze Spiel (Gleichschritt), über das Netz gehen nur Befehle. Wer später kommt, braucht den kompletten Spielstand und muss danach **Bild für Bild genau gleich** rechnen wie die anderen, sonst sofort Mismatch.

## Etappen
1. **Geladenes Spiel läuft exakt weiter** (ohne Netz, mit Replays messbar: `Werkzeuge/spielstand/weiterlauf.ps1`). Stand 2026-12-11: weicht schon nach **einem** Bild ab ([[Plan/64-Bit]] „Spielstand aus dem Replay“). Bekannte Lücken: Logik-Zufall und `m_frameObjectsChangedTriggerAreas` nicht im Spielstand (geparkter Patch `Werkzeuge/spielstand/geparkt/format-zufall-wachframe.py`), dazu unbekannte weitere. Das Format darf sich ändern (Retail-Schalter ist umgelegt, `823bf63ae`).
2. **Spielstand übers Netz:** Gastgeber speichert in den Speicher statt in eine Datei, schickt ihn in Stücken (wie die Karten-Übertragung), der Neue lädt aus dem Speicher.
3. **Freier Platz + Pausenfenster:** Beim Start bleibt jeder freie Platz als reservierter, inaktiver Spieler mit Startposition bestehen. Ein neuer Netzwerk-Befehl „Beitritt“ (im selben Logik-Bild auf allen Rechnern) schaltet ihn frei und setzt die Start-Einheiten. Fenster mit Fortschritt bei allen. Alte Replays enthalten den Befehl nie, bleiben also gleich.
4. **Test zu zweit** (LAN/Radmin, Nutzer oder Kollege).

## Stand
- 2026-12-18: Plan angelegt, Etappe 1 begonnen (Haupt-PC).
