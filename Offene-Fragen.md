# Offene Fragen

Beantwortete Fragen stehen nicht mehr hier, sondern in [[Entscheidungen]] bzw. [[Plan/Hauptziele]].

## An den Nutzer (ohne Eile)
1. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs (AMD/NVIDIA/Intel, wichtig für die DX11-Abnahme)?
2. **Typische LAN-Runde:** Wie viele Spieler? Gibt es eine Karte, auf der es besonders langsam wird (für ein zweites Mess-Replay)?
3. **Name** für das Projekt? (Der Fenstertitel zeigt heute den Autor des letzten Commits, siehe [[Technik-Fallen]].)

## Technisch (von Claude zu klären, wenn die Etappe dran ist)
- **Hänger beim Nutzer in Build 48 und 50 (2026-12-18, 18:53 und 21:58), Ursache offen.**
  - Was passiert ist: kein Absturz, sondern ein Hänger. Das Spiel reagierte nicht mehr, Windows zeigte „generalszh.exe reagiert nicht“, der Nutzer hat es geschlossen. Beide Male gleiche Hänger-Kennung `1b83` (Windows-Bericht `AppHangB1`), also wohl dieselbe Ursache. Build 50 = `0.1.24-7d939391b` stable, Build 48 eine frühere Version, beide vom Zweig `kollege/ingame-ui`.
  - Partie 21:58: Gefecht gegen die KI, Karte „aod 2 player we against the world“, 1.000.000 Startgeld, 2560×1440, Kantenglättung 8, 20.671 Logik-Frames (~11½ min), letzter Befehl Frame 20.603. Replay: [[Replays/haenger-build50.rep]].
  - **Die Spiellogik ist es nicht:** Das Replay läuft mit genau dieser Engine-Version (`7d939391b`, entsperrt mit Symbolen gebaut, Daten aus `versions\50`) im Schnelldurchlauf ohne Hänger bis zum Ende (418 s, sauber beendet). Eine Endlosschleife oder riesige Wegsuche in der Logik wäre an derselben Stelle wieder stehen geblieben.
  - **Hinweis auf die Art:** Windows ordnet den Hänger als `AppHangXProcB1` ein, also als Warten auf einen anderen Prozess. In Frage kommen Dinge, die über Windows-Dienste laufen: Ton (OpenAL → Windows-Audiodienst; Bluetooth-Kopfhörer), Grafiktreiber/Darstellung, Eingabe/Texteingabe (MSCTF). Mit dem Launcher spricht das Spiel nach dem Start nicht mehr (nur Zugangsschein beim Start). Im System-Protokoll gibt es um beide Zeiten keine Einträge (keine Treiber-Neustarts, kein Bluetooth-Ereignis).
  - **Warum nicht genauer:** Bei einem Hänger legt Windows keinen Speicherabzug an, und das Spiel schreibt nur bei Abstürzen einen (`CrashDumps`, MiniDumper). Ohne Abzug sieht man nicht, wo das Spiel stand.
  - **Nächster Schritt:** Wächter-Thread im Spiel: Wenn die Hauptschleife länger als ~8 s nicht weiterkommt, schreibt er über den vorhandenen MiniDumper einen Abzug mit allen Threads nach `CrashDumps`. Damit zeigt der nächste Hänger genau die Stelle. Dazu den Nutzer fragen, was er im Moment des Hängers gemacht hat (Alt+Tab, Esc-Menü, Kopfhörer an/aus).
- **Seltenes Flackern in den Prüfbildern, auch im Original (gefunden 2026-12-08).** Drei Stellen, bisher je genau zwei Bildvarianten:
  - `lights-out` Frame 300: 70 Pixel ganz oben (x 966–975, y 1–15). In der seltenen Variante fehlt die obere linke Ecke eines dunklen Objekts am Bildrand, man sieht den Boden.
  - `messung1` Frame 1800: ein Bildpunkt (725, 376), Farbwert um 1–2 anders.
  - `lights-out` Frame 2100 (einmal gesehen 2026-12-08, Basis-exe): 54 Pixel an einem kleinen blauen Strich (x 913–919, y 416–428).
  - Häufigkeit mit 12 Spielen gleichzeitig: lights-out 5 von 96, messung1 3 von 96 (vorher je 1 von 24). Basis-exe und Umbau-exe flackern gleich, mal die eine, mal die andere Seite. **Kein Fehler aus dem Umbau**, darum waren auch die alten 1-Pixel-Fälle aus 4d/4e/4g/4i keiner.
  - Ausgeschlossen: Ladebildschirm (seit dem Aufnahme-Umbau gleich), Wanduhr in Nebel und Uferwellen (seit dem Aufnahme-Umbau feste Zeit, Häufigkeit unverändert), Texturladen im Hintergrund (Vorschaubilder sind aus, `W3DDisplay.cpp`, `Set_Thumbnail_Enabled(false)`, also wird jede Textur sofort geladen).
  - Nächste Prüfungen: mit Schatten aus zählen (`flacker-zaehlen.ps1` im Testordner, 96 Läufe); Client-Zufall je Bild mitschreiben ([[Werkzeuge/ladezeit-zufall-test.patch]]) und eine seltene gegen eine normale Variante vergleichen.
  - **Gegenprobe NVIDIA (Kollege, 2026-12-08 nachmittags, zweiter PC, RTX 3060): flackert dort nicht.** Je 96 Läufe mit [[Werkzeuge/flacker-zaehlen.ps1]] (12 gleichzeitig), Bilder nach Hash gruppiert:

    | exe | lights-out 300 | messung1 1800 | lights-out 2100 |
    |---|---|---|---|
    | `dx11` `df6f122ae` | 96/96 ein Hash | 96/96 ein Hash | 96/96 ein Hash |
    | Basis (`0e728c77d` + `capture.patch` + `sky.patch`) | 96/96, derselbe Hash wie `dx11` | 96/96, derselbe Hash | – |
    | alt: `dx11` `39d7c3abe` (vor `cabbb7d60`, mit Zählpatch) | 96/96, derselbe Hash | 96/96, derselbe Hash | – |

    - 480 Läufe, keine einzige zweite Variante, auch nicht mit der exe von vor den neuen Aufnahme-Regeln.
    - Folgerung: Das Flackern hängt am Haupt-PC (Grafikkarte, Treiber oder Last), nicht an Spiellogik, Client-Zufall oder Ladezeit. Diese wären auf beiden PCs gleich und würden mit der alten exe hier ebenfalls flackern.
    - Teil b (Ursache über Schalter und Client-Zufall eingrenzen) geht hier deshalb nicht: Ohne seltene Variante gibt es nichts zu vergleichen. Die Mess-exe dafür liegt bereit (`D:\ZH-Engine-Test\generalszh-flacker0812.exe` = `df6f122ae` + Logik- und Client-Zufall-Protokoll, `ZH_TEST_LOGICLOG`, `ZH_TEST_CLIENTRANDLOG`, Patch wie [[Werkzeuge/ladezeit-zufall-test.patch]]).
    - Vorschlag für den Haupt-PC: dort mit derselben Patch-exe eine seltene gegen eine normale Variante laufen lassen. Ist das Client-Zufall-Protokoll bis Frame 300 Zeile für Zeile gleich, liegt es an der Grafikkarte. Dann bleibt das bewährte „beide Seiten neu aufnehmen“ die Abhilfe, ein Code-Fix im Spiel ist nicht nötig.
  - Bis dahin kein Hindernis: `multi-check.ps1` und `port-check.ps1` nehmen bei einer Abweichung beide Seiten noch einmal auf und zählen nur, was sich wiederholt.
- **Textur-Schatten nach der Reparatur (`47cd3c4fd`, nur Mods betroffen), ohne Eile:**
  - Gittertürme (z. B. der Turm der Radarschüssel) werfen keinen Textur-Schatten. Vermutung: Der Umriss wird halbdurchsichtig gezeichnet, sein Alpha liegt unter der Schwelle 0x60.
  - Schattenbilder werden je Modellname geteilt (`W3DShadowTextureManager`) und nur bei einer Lichtänderung neu gezeichnet. Bei verschieden gedrehten oder sich drehenden Einheiten kann der Umriss falsch gedreht sein.
  - Der Durchgang „Schatten auf andere Objekte“ wird vor den Objekten gezeichnet und von ihnen übermalt, wie im Original. Er hat also keine Wirkung.
- **Spielstand nicht byte-gleich wiederholbar im KI-Modul (Befund 2026-12-17):** `blitze` bei 3600 speichern, laden, sofort
  speichern: in `ModuleTag_03` (KI-Modul) von 12 Einheiten (Bagger, Arbeiter, Tunnelverteidiger, Fahrzeuge) unterscheiden
  sich 4 Byte, die wie der untere Teil einer Speicheradresse aussehen (`objdiff.py`). Auch ohne Atomsilo, also alter Fehler
  (vermutlich ein Zeiger oder ungesetzter Wert in `AIUpdate`/Locomotor-xfer, unter x64). Ohne Eile, bei der Spielstand-Arbeit prüfen.
- Welche weiteren Mismatch-Ursachen sind in der Community bekannt (Foren, TheSuperHackers-Fehlerliste bis 2026-12-04)? Vor Etappe 5 recherchieren.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver (vor Etappe 6)?
