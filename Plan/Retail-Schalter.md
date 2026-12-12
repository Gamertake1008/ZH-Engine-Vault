# Retail-Schalter (`RETAIL_COMPATIBLE_GAME=OFF`)

Was der Build-Schalter `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF` (`cmake/config-retail.cmake`) im Code umschaltet. Er setzt alle `RETAIL_COMPATIBLE_*`-Schalter aus `GameDefines.h` und `BaseDefines.h` auf 0. Gezählt am Engine-Stand `155927508` (2026-12-11). Entscheidung: [[Entscheidungen]]. Umgelegt in Weg Schritt 9 ([[Plan/DirectX11]]).

## Was ohnehin galt

- **Mehrspieler mit dem Original geht mit unserer exe ohnehin nicht.** CMake meldet es selbst: Nur der VC6-Compiler (12.00.8804) rechnet CRC-gleich zum Original, wir bauen mit Visual Studio 2022. Die Retail-Kompatibilität bewahrt bei uns also nur, dass unsere eigene exe mit sich selbst und mit unseren bisherigen Replays gleich rechnet.

## Stand

- **Umgelegt am 2026-12-11** (Engine `823bf63ae`, Nutzer-Entscheidung nach dieser Übersicht): alle Schalter in `BaseDefines.h`/`GameDefines.h` auf 0. Wer das Original-Verhalten zum Vergleich bauen will, setzt sie dort auf 1 (oder CMake `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=ON`).
- Damit an: GameMath für die Logik-Mathe (`USE_DETERMINISTIC_MATH`), Bezier ohne D3DX.
- **Alte Replays** melden ab der ersten Prüfsumme einen Mismatch, und ein Mismatch hält das Spiel an. Mit `-ignoreReplaySyncErrors` spielen sie weiter, aber eine andere Partie (die alten Befehle in der neuen Logik). Das Vergleichsskript reicht den Schalter über `-ExtraArgs` durch.
- Gemessen: Logik in zwei Läufen und zwischen DX8- und DX11-exe gleich (11 Prüf-Replays, ohne Fenster, Prüfsummen), Einzelheiten in [[Plan/DirectX11]] Punkt 9.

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

- Die 64-Bit-Logik-Mathe läuft über GameMath ([[Plan/64-Bit]]).
- Das Spielstand-Format kann erweitert werden ([[Plan/Roadmap]], Etappe 4).
- Offen: neue Mess-Replays (der Nutzer spielt sie), echter Mehrspieler-Test zwischen zwei PCs, NVIDIA-Gegenprobe.
- ✅ **NVIDIA-Gegenprobe Logik (Kollege, 2026-12-12, Aufgabe 43 a, Engine `5170c4426`, RTX 3060):** Alle 10 Prüf-Replays mit `-headless -replay pruefluecken/<name>.rep -ignoreReplaySyncErrors`, DX8- und DX11-exe je zweimal (8 gleichzeitig, jedes endet von selbst in Sekunden), Kennzahl `grep -o "InGame:[0-9A-F]*" | md5sum`: **in allen 40 Läufen genau die AMD-Werte** (messung1 39d8993d/288 Prüfsummen, messung-wasser b85c762e, bitter-winter 1f292461, blitze 2c37c4a7, emp-patriot b555f329, lights-out 9e2c5fbb, tournament-city ca8f08fe, winding-river 84183f2c, textur-schatten 3ceed228, acht-farben-2 a7fb567d). AMD und NVIDIA rechnen die Logik mit Retail aus also gleich; ein echter Mehrspieler-Test zwischen beiden PCs fehlt noch.

## Neu aufgenommene Replays liefen nicht (Kollege, 2026-12-12, Engine `kollege/replay-gruppe` `8ae035f9b`)
- **Fund:** Ein neues Gefecht-Replay (Nutzer, 13 min, Twilight Flame, exe `dx11` `5170c4426`) gab beim Abspielen mit derselben exe **CRC Mismatch ab Frame 0**, ohne Grafik und mit Grafik (dort hält das Spiel an). Mit `-ignoreReplaySyncErrors` spielt es gleichbleibend (DX8 = DX11, je zweimal), aber jede Prüfsumme weicht von der Aufnahme um genau eine Gruppen-Nummer ab (z. B. `35350070` gegen `3535006F`).
- **Ursache:** Weicht die Einstellung „Vergeltung“ des Spielers vom Standard ab, schickt `Player::update` in Frame 0 selbst `MSG_ENABLE_RETALIATION_MODE`. Der `logicMessageDispatcher` legt für jede Netzwerk-Nachricht eine Auswahl-Gruppe an (neue `AIGroup`-Nummer, die Nummern stehen in der Logik-Prüfsumme). In Frame 0 kommt die Nachricht live nach den Gruppen, die die Logik in dem Frame anlegt, beim Abspielen davor. Test-Patch [[Werkzeuge/gruppen-test.py]] zeigt die Gruppe; ohne sie passt Frame 0 genau. Mit Retail an wird Frame 0 nicht geprüft, die Verschiebung hätte aber dort ab Frame 100 genauso gestört.
- **Fix:** Die Nachricht braucht keine Auswahl, sie bekommt keine Gruppe mehr (nur mit Retail aus). 10 Prüf-Replays (`-ignoreReplaySyncErrors`): DX8 = DX11; `messung1` und `messung-wasser` behalten ihre Kennzahlen, die anderen 8 ändern sich (sie enthalten die Nachricht): bitter-winter 0faf1d16, blitze 2242837d, emp-patriot 12b46809, lights-out 12fe06ac, tournament-city 6184b29a, winding-river a14aa0d4, textur-schatten b32b92a6, acht-farben-2 5768c81d.
- ✅ **Bestätigt (2026-12-12):** neues Gefecht-Replay des Nutzers mit der Fix-exe (33:54 Spielzeit, Twilight Flame, 1 + 7 KI Schwer, Vergeltung wie vorher): DX8- und DX11-exe je zweimal `-headless -replay` **ohne** `-ignoreReplaySyncErrors`: Exit 0, kein Mismatch, bis zum Ende. Fix per Fast-Forward nach `dx11` (`8ae035f9b`). Liegt als `pruefluecken\messung1-neu.rep` (das erste, unbrauchbare neue Replay ist damit überschrieben). **Falle:** Die `InGame:`-Prüfsummen gibt das Spiel nur bei einem Mismatch aus; ein sauberes Replay zeigt keine.
