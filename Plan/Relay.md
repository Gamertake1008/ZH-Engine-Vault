# Relay (Online-Spiel ohne VPN, Teil 1)

Weiterleitung für Spielpakete auf einem kostenlosen Oracle-Server (Haupt-PC, 2026-12-22). **Server und Spiel-Anbindung sind fertig und geprüft (Zweig `haupt/relay`, auf Build 70 aufgesetzt, nicht verteilt, nicht in `dx11`).** Es fehlt die Lobby, die Eintrittskarten ausgibt; bis dahin weiter Radmin.

- **Server:** Oracle Cloud Always Free, Frankfurt, `VM.Standard.E2.1.Micro` (1 GB), Ubuntu 24.04. Offen nur TCP 22 (nur Schlüssel) und UDP 8090. Sicherheitsupdates automatisch, Neustart bei Bedarf 04:00 UTC.
- **Nicht hier (Vault ist öffentlich):** Adresse, SSH-Schlüssel und `relay.secret` liegen nur auf dem Haupt-PC in `C:\Users\tanki\judgement-schluessel`.
- **Code:** `Werkzeuge/relay/`: `relay.py` (Protokoll steht oben in der Datei), `judgement-relay.service`, `einrichten.sh` (baut einen neuen Server komplett auf), `relay-test.py` (Richtigkeit), `relay-stress.py` (Last, zählt jedes Paket).
- **Zugang zum Relay:** Eintrittskarte für genau einen Raum und Platz, höchstens 24 h gültig, unterschrieben mit `relay.secret` (`karte.py`). Der Spieler bekommt nie das Geheimnis. Unbekanntes wird ohne Antwort verworfen. Räume zu 8 Plätzen, höchstens 128 (eine Partie braucht zwei: Lobby und Spiel).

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
- Der Test ist **viel** härter als das Spiel: Eine echte Partie braucht rund 85 Pakete/s und 0,2 Mbit/s vom Server (6 Spieler, gemessen über eine ganze Partie samt Lobby und Laden, wenige Befehle).

## Anbindung im Spiel (Zweig `haupt/relay`)
- Start: `generalszh.exe -relay <ip:port> <Karte>`; die LAN-Lobby zeigt dann die Spieler des Raums. Zusammen mit `-joinLAN 100.64.77.1` (Platz 0) geht es direkt in die Partie.
- `NetRelay.h/.cpp`, eingehängt in `udp.cpp`: Jeder Spieler hat im Raum die erfundene Adresse `100.64.77.<Platz + 1>`, Lobby und Spiel merken nichts davon. Alle 5 s neuer JOIN, damit überlebt eine Partie auch einen Neustart des Relays.
- **Nachschicken (`Connection.cpp`, gilt auch im LAN):** Wartezeit richtet sich nach der gemessenen Laufzeit (200 ms bis 2 s, verdoppelt sich bei jedem weiteren Versuch), vorher fest 2 s.

| Test (Haupt-PC, alle Spiele auf einem PC) | Ergebnis |
|---|---|
| 2, 4 und 6 Spieler über Oracle, 1800 Bilder | kein Mismatch, Prüfsummen gleich, 57 bis 60 Bilder/s |
| 3 % der Pakete absichtlich verworfen, altes Nachschicken | kein Mismatch, 27 Bilder/s, 13 Pausen über 1 s, längste 4,2 s |
| 3 % verworfen, neues Nachschicken | kein Mismatch, 48 Bilder/s, keine Pause über 1 s, längste 0,65 s |
| Relay mitten in der Partie neu gestartet | Pause von 5 bis 6 s, danach weiter, kein Mismatch |
| LAN ohne Relay, 2 und 4 Spieler | wie vorher |
| 10 Prüf-Replays gegen Build 70 ohne die Änderung | 10 von 10 gleich |

- **Nachstellen:** `netztest-apply.py` (Testpatch, nie einchecken) anwenden, mit `-DRTS_DEBUG_MULTI_INSTANCE=ON` bauen, dann `netztest.py`. Es startet die Spiele unsichtbar und stumm und stellt `Network.ini` und letztes Replay danach wieder her. Keine anderen Spiele gleichzeitig laufen lassen, sonst ruckelt es und das Ergebnis täuscht.
- **Noch nicht getestet:** verschiedene PCs an verschiedenen Anschlüssen, 7 und 8 Spieler, lange Partien.

## Offen
1. Lobby (Cloudflare-Worker + Launcher): Partien listen, Raum und Karte vergeben (Format in `karte.py`), Spiel mit `-relay` starten.
2. Echter Test zwischen zwei Haushalten.
3. **Oracle darf Gratis-Server abschalten, die 7 Tage kaum genutzt werden** (Prozessor und Netz unter 20 %); das trifft auf uns wahrscheinlich zu. Dann neu anlegen und `einrichten.sh` laufen lassen, die Adresse ändert sich dabei: Das Spiel soll sie deshalb von der Lobby bekommen, nicht fest eingebaut.
4. Erst wenn der Verkehr echter Partien nahe an die gemessene Grenze kommt (dafür müssten sehr viele zugleich laufen): der größere Gratis-Typ `VM.Standard.A1.Flex` (nicht probiert).
