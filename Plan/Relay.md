# Relay (Online-Spiel ohne VPN, Teil 1)

Weiterleitung für Spielpakete auf einem kostenlosen Oracle-Server (Haupt-PC, 2026-12-22). **Server, Spiel-Anbindung und Online-Lobby im Spiel sind fertig und auf einem PC geprüft (Zweig `haupt/relay`, mit Build 72/73, nicht verteilt, nicht in `dx11`).** Bis zum Verteilen weiter Radmin.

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
- Im Spiel schaltet die Online-Lobby das Relay selbst ein. Für Tests ohne Lobby: `generalszh.exe -relay <ip:port> <Karte>`, zusammen mit `-joinLAN 100.64.77.1` (Platz 0) geht es direkt in die Partie.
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

- **Verliert jemand die Verbindung:** Menü zum Warten oder Übergeben an die KI, siehe [[Plan/Ausfall-Menue]] (Zweig `haupt/ausfall`, nicht verteilt).
- **Nachstellen:** `netztest-apply.py` (Testpatch, nie einchecken) anwenden, mit `-DRTS_DEBUG_MULTI_INSTANCE=ON` bauen, dann `netztest.py`. Es startet die Spiele unsichtbar und stumm und stellt `Network.ini` und letztes Replay danach wieder her. Keine anderen Spiele gleichzeitig laufen lassen, sonst ruckelt es und das Ergebnis täuscht.
- **Noch nicht getestet:** verschiedene PCs an verschiedenen Anschlüssen, 7 und 8 Spieler, lange Partien.

## Online-Lobby im Spiel (2026-12-23, Zweig `haupt/relay`, enthält Build 72/73, nicht verteilt)
- **Für den Spieler:** Mehrspieler → „Online“ öffnet die Netzwerk-Lobby mit der Überschrift „Online-Lobby“: Liste der Partien aus dem Internet, rechts Karte und freie Plätze, „Eröffnen“ und „Beitreten“. Nach der Partie geht es dorthin zurück. Der Launcher hat damit nichts zu tun (Wunsch des Nutzers: der Online-Knopf im Spiel, nicht der Launcher). Der alte GameSpy-Weg (`StartPatchCheck`) hängt nicht mehr am Knopf.
- **Spiel:** `GameNetwork/OnlineLobby.h/.cpp` (Liste, Platz, Meldung der eigenen Partie), `Core/Libraries/Source/LobbyConnection` (WebSocket über WinHTTP in eigenem Thread, eigene Bibliothek, weil sich `winhttp.h` und `wininet.h` nicht vertragen), Oberfläche in `LanLobbyMenu.cpp`. Mit einem Platz schaltet `NetRelay` auf das Relay um, ab da läuft alles über den gewohnten LAN-Weg. `-lobby <ws://…>` nimmt für Tests einen anderen Server. `-hostLAN` gibt es nicht mehr.
- **Server:** eigener Cloudflare Worker `judgement-lobby` (`lobby/worker.js` im Launcher-Repo, Protokoll und Regeln oben in der Datei), getrennt vom Download-Server. Geheimnisse: `GAME_SECRET`, `RELAY_SECRET`, `RELAY_ADDRESS` (neue Relay-Adresse nur dort ändern, kein Update nötig). `GAME_SECRET` ist dasselbe Geheimnis wie das der Startsperre: nur eine Verteil-exe kommt hinein. **Live seit 2026-12-23** (mit Ja des Nutzers hochgeladen), alle Regeln und echte Spiele am Live-Server geprüft. `CLIENT_SECRET` liegt dort noch, wird aber nicht mehr gebraucht.
- **Regeln:** Beitreten nur mit gleicher Version (exe- und INI-Prüfsumme) und vor dem Start. Eine Partie steht in der Liste, solange ein verbundener Spieler sie als Gastgeber meldet, auch nach einem Gastgeber-Wechsel. Bricht die Verbindung ab, läuft die Partie weiter und das Spiel holt sich seinen Platz zurück; der Platz bleibt 1 h reserviert, weil zwei Spieler mit demselben Platz sich am Relay stören würden.
- **Prüfen:** `lobby/test.mjs` gegen `npx wrangler@4 dev` (28 Regeln). Ganzer Weg mit echten Spielen: `netztest.py … ws://127.0.0.1:8787/v1/lobby 600`, dazu `--rueck` (Raum verlassen und wieder rein), `--heim` (zurück in die Lobby und zweite Partie), `--foto 5` (Bilder); weitere Schalter (Gastgeber-Wechsel, Menü-Wechsel, Liste durchklicken) stehen oben in `netztest-apply.py`. Mit echten Launchern: `test/ablauf.py` im Launcher-Repo.
- **Falle im Test:** Knöpfe nie aus einer Menü-Update-Funktion drücken. Nach einer Partie schließen sich Abrechnung und Spielraum zusammen, das verträgt die Schleife in `Shell::update` nicht (Absturz, nur im Test; echte Klicks kommen außerhalb an).

| Test 2026-12-23 (alle Spiele auf einem PC, Lobby-Server lokal, Relay bei Oracle, Regeln von Build 72) | Ergebnis |
|---|---|
| 2, 4 und 6 Spieler über den Online-Knopf | kein Mismatch, Prüfsummen gleich, 54 bis 60 Bilder/s |
| 2 Spieler, 9000 Bilder am Stück | 30 von 30 Prüfsummen gleich, längste Pause 83 ms |
| Raum verlassen und wieder beitreten; nach der Partie zurück in die Lobby und zweite Partie | in Ordnung |
| Gastgeber verlässt den Raum (2 und 3 Spieler) | ein anderer übernimmt, Partie bleibt in der Liste, der alte Gastgeber kommt über die Liste zurück |
| Lobby-Server mitten in der Partie 10 s weg | Partie läuft ohne Pause weiter, beide verbinden sich neu, danach zweite Partie |
| Andere Version, volle, laufende Partie, Gastgeber antwortet nicht | jeweils passende Meldung, kein Beitritt |
| Online-Lobby auf und zu, lokales Netz auf und zu, wieder online | in Ordnung |
| Zwei echte Launcher starten zwei Spiele, die online zusammen spielen | in Ordnung, der Launcher zeigt davon nichts als „Deine Lobby“ |
| Lokales Netz mit 2 Spielern, auch zweite Partie; Relay mit 3 % Verlust | wie vorher |
| 10 Prüf-Replays | 10 von 10 gleich der Referenz |
| **Live-Server** mit der eingebauten Adresse: 2 Spieler mit zweiter Partie, 3 Spieler mit Gastgeber-Wechsel | kein Mismatch, Prüfsummen gleich |

- **Bei diesen Tests fehlten** die drei neuen Modellpakete aus Build 72 (`GlaPanzerZH`, `GlaBautenZH`, `GlaBauten2ZH`), sie liegen nicht auf dem Haupt-PC. Für Netz und Spielregeln spielt das keine Rolle (die Regeln stammen aus `judgement_big.py`), nur fürs Aussehen.
- **Deutsche Texte** der Online-Lobby sind eingebaut, gesehen wurden nur die englischen (englische Spieldaten auf dem Haupt-PC).

## Offen
0. **Gefunden und behoben (2026-12-23, `b98c8c40e`, enthalten ab Build 75, fehlt in Build 74):** Der Spielraum schickte jede Nachricht nur einmal. Ging „Spiel startet“ verloren, blieb der Mitspieler im Raum sitzen und die Partie kam nicht zustande (nachgestellt mit `lokal:typ11`). Jetzt schickt der Relay-Kanal der Lobby alles viermal (0, 100, 200, 400 ms), der Empfänger verwirft Doppelte und hält die Reihenfolge. Geprüft: Verlust von Start, Optionen, Beitritt, Zusage; 4 Spieler mit 20 % Verlust im Raum 3 von 3; 80–120 ms je Richtung mit 2 % Verlust; Gastgeber-Wechsel am Live-Server; lokales Netz; 10 von 10 Prüf-Replays.
   - Vorlauf (Bilder von Befehl bis Ausführung) bei 60 Bildern/s: echtes Relay 6–14, 20–30 ms je Richtung 12, 80–120 ms je Richtung rund 30; er pendelt sich ein.
   - Bekannte Lücke: Wer aus einer laufenden Online-Partie fliegt (Absturz), kommt nicht zurück; die Lobby weist Beitritte zu laufenden Partien ab. Im lokalen Netz geht es.
   - **Zweite Suche (2026-12-23 nachmittags), behoben, enthalten ab Build 76 (fehlt in Build 75), Lobby-Server seit 16:48 live:**
     - Eigene Karte für Mitspieler, die sie nicht haben (Engine `1d13f854b`): Der Gastgeber schickte alle Stücke auf einmal und immer wieder. Bei 125 KB/s Upload kamen 3.000 Pakete an und 20.000 gingen verloren, bei 60 KB/s lief die 2-Minuten-Frist ab. Jetzt ist nur so viel unterwegs, wie die Leitung trägt (nur zerlegte Nachrichten, normale Befehle warten nie), und die Frist zählt ab dem letzten Fortschritt. Nachher: 24 Verlorene bei 125 KB/s, 60 KB/s klappt.
     - Lobby-Server (Launcher-Repo `4a4e52c`): In einem vollen 8er-Raum blieb der Platz eines Abgestürzten eine Stunde reserviert, auch wenn der Gastgeber ihn wieder geöffnet hatte.
     - Ohne Fehler geprüft: 8 Spieler mit längsten Umlaut-Namen, Absturz beim Laden, Absturz von Gastgeber und Mitspieler im Spiel (die anderen warten rund 65 s und spielen weiter), Relay 10 s weg samt Neustart, 30 % doppelte Pakete, Online-Knopf mit 3 Spielern und zwei Partien, lokales Netz, 10 von 10 Prüf-Replays.
1. **Seit 2026-12-23 20:35 für alle: Build 77 (stable) = `0.1.38-1d13f854b`**, gleiche Dateien wie Build 76 (test); der Nutzer hat vorher getestet: „es funktioniert alles“. Vorgeschichte: Spielversion `0.1.38-1d13f854b` ist seit 2026-12-23 16:48 als **Build 76 nur im Test-Kanal** (Ja des Nutzers; ersetzt Build 75, beide Spieler brauchen 76; danach 3 Testspiele über die echten Server, zwei Partien, 6 von 6 Prüfsummen gleich); „stable“ stand da noch auf 72. Alle 20 Dateien vom Server zurückgeladen und geprüft. Der Release-Ordner in ZH-Relay enthält die zwölf `.big` von Build 72. Der Launcher bleibt dabei 0.0.5: zwei echte Launcher 0.0.5 haben mit dem neuen Spiel online gespielt, kein Mismatch.
   - **`JudgementDaten.big` aus der letzten verteilten Version nehmen**, wenn sich `GameData` nicht geändert hat: Auf dem Haupt-PC gebaut fehlt darin `data\german\generals.csf`.
   - Launcher 0.0.7 („Deine Lobby“) ist noch nicht veröffentlicht; fürs Online-Spiel nicht nötig.
2. Offen: Rückkehr in eine laufende Online-Partie nach einem Absturz (Lücke oben).
3. **Oracle darf Gratis-Server abschalten, die 7 Tage kaum genutzt werden** (Prozessor und Netz unter 20 %); das trifft auf uns wahrscheinlich zu. Dann neu anlegen und `einrichten.sh` laufen lassen, die Adresse ändert sich dabei: Das Spiel soll sie deshalb von der Lobby bekommen, nicht fest eingebaut.
4. Erst wenn der Verkehr echter Partien nahe an die gemessene Grenze kommt (dafür müssten sehr viele zugleich laufen): der größere Gratis-Typ `VM.Standard.A1.Flex` (nicht probiert).
