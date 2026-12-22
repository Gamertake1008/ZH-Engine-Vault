# Relay (Online-Spiel ohne VPN, Teil 1)

Weiterleitung für Spielpakete auf einem kostenlosen Oracle-Server (Haupt-PC, 2026-12-22). **Server und Spiel-Anbindung sind fertig und geprüft (Zweig `haupt/relay`, auf Build 70 aufgesetzt, nicht verteilt, nicht in `dx11`).** Die Lobby, die Eintrittskarten ausgibt, läuft seit 2026-12-22 live bei Cloudflare (unten). Spiel und Launcher dazu sind noch nicht verteilt; bis dahin weiter Radmin.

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

## Online-Lobby (2026-12-22, Launcher-Repo Zweig `online-lobby` `b5ab9d0`, Spiel `haupt/relay` `b74d33fef`, nicht verteilt)
- **Für den Spieler:** Launcher → Netzwerk → „Online“: „Eröffnen“ startet das Spiel, das die Partie selbst öffnet; andere sehen sie in der Liste und klicken „Beitreten“.
- **Server:** eigener Cloudflare Worker `judgement-lobby` (`lobby/worker.js` im Launcher-Repo, Protokoll oben in der Datei), getrennt vom Download-Server. Ein Durable Object, WebSocket, Zugang mit derselben Signatur wie der Download. Geheimnisse: `CLIENT_SECRET`, `RELAY_SECRET`, `RELAY_ADDRESS` (neue Relay-Adresse nur dort ändern, kein Launcher-Update nötig).
- **Regeln:** Der Gastgeber hat Platz 0. Beitritt erst, wenn sein Spiel die Partie meldet, nicht mehr nach dem Start, nur mit gleichen Spieldateien (Fingerabdruck aus dem Manifest ohne Launcher, Build-Nummer und Kanal). Der Raum steht in der Liste, solange der Launcher des Gastgebers offen ist; die laufende Partie hängt nicht daran. Nach einem Abbruch holt sich der Launcher seinen Platz zurück; sonst bleibt der Platz 1 h reserviert, weil zwei Spieler mit demselben Platz sich am Relay stören würden.
- **Spiel:** `-hostLAN` öffnet eine Netzwerk-Partie, sobald das Menü steht. Mit Relay geht die Ankündigung an `127.0.0.1:8087` (die eigene Relay-Adresse gibt es in Windows nicht).
- **Prüfen:** `lobby/test.mjs` gegen `npx wrangler@4 dev` (Regeln, Rechte, Karten); `lobby/ablauf.py` spielt den ganzen Weg mit zwei echten Launchern und zwei echten Spielen. Falle: `cargo test` überschreibt die Launcher-exe mit einer, die den Vite-Server braucht; danach `npx tauri build --debug --no-bundle`.
- **Geprüft:** ganzer Weg über den Oracle-Server auf einem PC, mit Verbindungsabbruch beider Launcher mitten in der Partie, 600 Bilder, Prüfsummen gleich, kein Mismatch. Erst mit lokalem, dann mit dem Live-Server (`wss://judgement-lobby.orbit-launcher.workers.dev/v1/lobby`, im Launcher eingebaut).
- **Vor dem Verteilen:** Launcher 0.0.6 des Kollegen („Deine Lobby“, hört ebenfalls auf 8087) zusammenführen; Spielversion mit `haupt/relay` und Launcher zusammen verteilen, eine ältere exe kennt `-relay` nicht und bliebe im Hauptmenü.

## Offen
1. Spielversion und Launcher verteilen (nur mit Ja des Nutzers).
2. Echter Test zwischen zwei Haushalten.
3. **Oracle darf Gratis-Server abschalten, die 7 Tage kaum genutzt werden** (Prozessor und Netz unter 20 %); das trifft auf uns wahrscheinlich zu. Dann neu anlegen und `einrichten.sh` laufen lassen, die Adresse ändert sich dabei: Das Spiel soll sie deshalb von der Lobby bekommen, nicht fest eingebaut.
4. Erst wenn der Verkehr echter Partien nahe an die gemessene Grenze kommt (dafür müssten sehr viele zugleich laufen): der größere Gratis-Typ `VM.Standard.A1.Flex` (nicht probiert).
