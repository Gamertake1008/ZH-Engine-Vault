# Relay (Online-Spiel ohne VPN, Teil 1)

Weiterleitung für Spielpakete auf einem kostenlosen Oracle-Server (Haupt-PC, 2026-12-22). **Der Server läuft und ist geprüft; das Spiel benutzt ihn noch nicht.** Bis dahin weiter Radmin.

- **Server:** Oracle Cloud Always Free, Frankfurt, `VM.Standard.E2.1.Micro` (1 GB), Ubuntu 24.04. Offen nur TCP 22 (nur Schlüssel) und UDP 8090. Sicherheitsupdates automatisch, Neustart bei Bedarf 04:00 UTC.
- **Nicht hier (Vault ist öffentlich):** Adresse, SSH-Schlüssel und `relay.secret` liegen nur auf dem Haupt-PC in `C:\Users\tanki\judgement-schluessel`.
- **Code:** `Werkzeuge/relay/`: `relay.py` (Protokoll steht oben in der Datei), `judgement-relay.service`, `einrichten.sh` (baut einen neuen Server komplett auf), `relay-test.py` (Richtigkeit), `relay-stress.py` (Last, zählt jedes Paket).
- **Zugang zum Relay:** Beitritt nur mit HMAC aus `relay.secret`; Unbekanntes wird ohne Antwort verworfen. Räume zu 8 Plätzen, höchstens 64.

## Gemessen (vom Haupt-PC übers Internet, jeder Spieler 30 Pakete/s an alle 7 anderen)
| Last | Verlust | Laufzeit Spieler → Server → Spieler |
|---|---|---|
| 1 Partie mit 8, 300 B, 45 s | 0 von 75.600 | 16 ms, 99 % 20 ms |
| 1 Partie mit 8, 1105 B (größtes Spielpaket), 45 s | 0 von 75.600 | 15 ms, 99 % 20 ms |
| 2 Partien mit 8, 300 B, 30 s | 0 von 100.800 | 16 ms, 99 % 20 ms |
| 2 Partien, 1105 B | schwankt, 0 bis 20 % | |
| 4 Partien, 160 B | schwankt, 0 bis 4 % | |
| 8 Partien, 160 B | 23 % | |

- **Grenze:** Der Server empfängt und verschickt nachweislich jedes Paket (Zähler in `/proc/net/snmp`), der Verlust entsteht dahinter am Ausgang bei Oracle (laut Doku höchstens 50 Mbit/s). Der Anschluss des Haupt-PCs war es nicht (257 Mbit/s, gleichzeitiger Ping zu 1.1.1.1 ruhig).
- **Bündeln** (3 ms, Pakete an denselben Spieler zusammen) senkt den Verlust deutlich (8 Partien 77 → 23 %). **Glätten mit `tc tbf` machte es schlimmer**, verworfen.
- Der Test ist härter als das Spiel: dort schickt jeder an einen Verteiler-Spieler, nicht an alle. Wie viel das Spiel wirklich sendet, ist noch nicht gemessen.

## Was ein verlorenes Paket im Spiel bewirkt
Kein Mismatch: Befehle mit Bestätigung werden nachgeschickt (`Connection.cpp`, `m_retryTime`), das Spiel wartet solange. Die Wartezeit ist aber fest **2000 ms**, ein Verlust kann also bis zu 2 s Stillstand bedeuten. Fürs Online-Spiel kürzer machen (an der Laufzeit ausrichten).

## Offen
1. Spiel: `Transport` über das Relay schicken (Raum, Platz statt Adresse), JOIN alle 10 s, Bündel lesen; Wartezeit fürs Nachschicken senken. Paketgröße: 5 Byte Kopf zusätzlich, bis 1464 B kommt alles heil an.
2. Lobby (Cloudflare-Worker): Partien listen, Raum und Zugang vergeben.
3. **Oracle darf Gratis-Server abschalten, die 7 Tage kaum genutzt werden** (Prozessor und Netz unter 20 %); das trifft auf uns wahrscheinlich zu. Dann neu anlegen und `einrichten.sh` laufen lassen, die Adresse ändert sich dabei: Das Spiel soll sie deshalb von der Lobby bekommen, nicht fest eingebaut.
4. Bei mehr als 2 Partien zugleich: der größere Gratis-Typ `VM.Standard.A1.Flex` (nicht probiert).
