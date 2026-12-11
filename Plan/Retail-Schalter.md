# Retail-Schalter (`RETAIL_COMPATIBLE_GAME=OFF`)

Was der Build-Schalter `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF` (`cmake/config-retail.cmake`) im Code umschaltet. Er setzt alle `RETAIL_COMPATIBLE_*`-Schalter aus `GameDefines.h` und `BaseDefines.h` auf 0. Gezählt am Engine-Stand `155927508` (2026-12-11). Entscheidung zum Umlegen: [[Entscheidungen]] (Zeile zur Wegfindung). Wann: Weg Schritt 9 ([[Plan/DirectX11]]).

## Was jetzt schon gilt, egal wie der Schalter steht

- **Mehrspieler mit dem Original geht mit unserer exe ohnehin nicht.** CMake meldet es selbst: Nur der VC6-Compiler (12.00.8804) rechnet CRC-gleich zum Original, wir bauen mit Visual Studio 2022. Die Retail-Kompatibilität bewahrt bei uns also nur, dass unsere eigene exe mit sich selbst und mit unseren bisherigen Replays gleich rechnet.
- **Die bisherigen Mess-Replays** (`messung1`, `messung-wasser`, `lights-out`, Prüflücken-Replays) sind mit eingeschaltetem Schalter aufgenommen. Nach dem Umlegen laufen sie anders ab und müssen neu aufgenommen werden, die Referenzbilder ebenso.

## Gemessen (Probebau, Haupt-PC, 2026-12-11)

- Ein eigener Bauordner mit `-DRTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF` baut DX8- und DX11-Spiel ohne Fehler. Alle acht Schalter stehen dann auf 0.
- Alte Replays (`messung1`, `lights-out`) melden mit dieser exe schon in **Bild 0 einen Mismatch** und laufen danach weiter, bis zur Zeitgrenze des Vergleichsskripts. Also gleich nach dem Umlegen neue Mess-Replays aufnehmen; für Vergleiche mit alten Replays taugt die exe nicht.

## Die Teilschalter

| Schalter | Stellen | Was er umschaltet |
|---|---|---|
| `CRC` | 287 Bedingungen in über 170 Dateien, davon 158 in `GameLogic/Object` | Der große Teil: Spielverhalten, Absturz-Schutz, Speicherfehler (siehe unten) |
| `AIGROUP` | 137 Stellen, vor allem `ScriptActions.cpp` (34), `GameLogicDispatch.cpp` (17) | Die KI-Gruppen (Auswahl, Befehle an mehrere Einheiten) haben laut Code-Kommentar viele Speicherfehler (Zugriff nach Freigabe, doppelte Freigabe, Lecks). Aus = die reparierte Fassung |
| `PATHFINDING` | 114 Stellen, 79 in `AIPathfind.cpp` | Die reparierte Wegfindung. An: Das Original stürzt an bekannten Stellen ab, der Code fängt das ab, räumt auf und schaltet dann selbst auf den reparierten Weg um. Aus: gleich der reparierte Weg |
| `PATHFINDING_ALLOCATION` | 16 | Nur zusammen mit `PATHFINDING` an: Speicherverwaltung der Wegfindungs-Zellen wie im Original. Aus = schnellere Verwaltung (die „schnellere Wegfindung“ aus [[Entscheidungen]]) |
| `XFER_SAVE` | 76 Stellen in 51 Dateien | Spielstand-Format: neuere Versionen einzelner Teile (z. B. `JetAIUpdate`, `Drawable`), Objekte in umgekehrter Reihenfolge gespeichert. Aus = Spielstände sind nicht mehr mit dem Original austauschbar |
| `NETWORKING` | 8 | Größere Netzwerkpakete (volle UDP-Größe statt 476 Byte), Befehlsnummern mit Überlauf richtig sortiert. Aus = kein Netzspiel mit Original-Clients (geht ohnehin nicht, siehe oben) |
| `CIRCLE_FILL` | 1 wirksame | Genauere Kreisfüllung für Zusammenstöße (vor allem Objekte mit Radius 20–40). Hängt zusätzlich an `CRC` |
| `DATA` | 14 | Wirkt nur bei Generals (`RTS_GENERALS`), für Zero Hour ohne Wirkung |

## Was `CRC` aus im Spiel ändert (Auswahl, nach Code-Kommentaren)

Gezählt: 83 Stellen als Fehlerbehebung markiert, 19 als Korrektur, 3 als Abstimmung, 23 als Hinweis, 159 ohne Markierung.

- **Spürbar für Spieler (Spielregeln, Balance):**
  - Nachschub-Bonus anteilig zur gelieferten Kistenzahl.
  - Alle Schlachtplan-Boni gelten statt nur der letzte; sie wandern bei Eroberung mit.
  - Tunnelsystem heilt einmal je Bild statt einmal je Tunnel.
  - Kopfgeld wird richtig aufgerundet.
  - Abgeschaltete Kraftwerke behalten den Strombonus.
  - Gift und Feuer geben dem Verursacher Erfahrung.
  - Eine Kiste kann nicht mehrfach im selben Bild eingesammelt werden.
  - Sabotage geht nicht in Gebäude, die verkauft oder gebaut werden.
  - Chinook wirft Passagiere nicht alle in einem Bild ab und startet nicht, solange noch jemand ein- oder aussteigen will.
  - Wachmodus ohne widersprüchliche Bewegung.
  - Selbstmord-Bomber lösen auch blockiert aus.
  - Neutronenrakete trifft auch Objekte, die nur in den äußeren Radius ragen.
  - Produktion kann nach Start eines Stapels nicht mehr abgebrochen werden.
  - Geparkte Jets ohne Munition stellen Angriffsbefehle zurück; Aurora-Überschall wird richtig zurückgesetzt.
  - Gebäude-Zusammenstöße richten keinen Kollateralschaden mehr an.
  - Kampfbusse rechnen Schadensmodifikatoren richtig.
  - Geheilte Hubschrauber und Chinooks fliegen zum Sammelpunkt.
  - Und weitere dieser Art.
- **Absturz-Schutz und Speicherfehler:** nicht vorbelegte Variablen (Wegfindung), Zugriffe nach Freigabe in Containern und Transportern, Tunnel-Übergabe mit Einheiten, Raketenwerfer vor der Bereitschaft.
- **Netz-Sicherheit:** Herkunft und Besitzer jeder Netznachricht werden geprüft (gegen gefälschte Befehle).
- **Partikel** sind vom Logik-CRC entkoppelt (der Logik-Zufall läuft trotzdem gleich weiter).

## Folgen fürs Projekt

- Die Bezier-Rechnung kommt ohne D3DX aus ([[Plan/DirectX11]], Weg Schritt 5).
- Die 64-Bit-Logik-Mathe läuft über GameMath ([[Plan/64-Bit]]).
- Das Spielstand-Format kann erweitert werden ([[Plan/Roadmap]], Etappe 4).
- Der Determinismus bleibt: Alle Änderungen sind feste Regeln, zwei Läufe derselben exe bleiben gleich. Das muss nach dem Umlegen gemessen werden (zwei Läufe je Replay, Mehrspieler-Test).
