# Offene Fragen

Beantwortete Fragen stehen nicht mehr hier, sondern in [[Entscheidungen]] bzw. [[Plan/Hauptziele]].

## An den Nutzer (ohne Eile)
1. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs (AMD/NVIDIA/Intel, wichtig für die DX11-Abnahme)?
2. **Typische LAN-Runde:** Wie viele Spieler? Gibt es eine Karte, auf der es besonders langsam wird (für ein zweites Mess-Replay)?
3. **Name** für das Projekt? (Der Fenstertitel zeigt heute den Autor des letzten Commits, siehe [[Technik-Fallen]].)
4. **Superwaffengeneral** ([[Plan/Superwaffengeneral]], Fragen vom 27.12.2026, Claude hat vorläufig entschieden):
   - Atlas: 3500 $, ab Rang 3, Reichweite 650 (doppelt so weit wie der Tomahawk-Panzer). Zu stark, zu schwach, oder nur eine begrenzte Zahl je Spieler?
   - Soll das Raketenwerk eigene neue Fahrzeuge bekommen? Heute baut es die alten und den Stellungs-Dozer.
   - Soll der normale Dozer EMP-Patriot und Feuerbasis behalten, oder baut Stellungen künftig nur der neue?
   - Soll der Computergegner die neuen Stellungen auch bauen?
5. **EMP-Turm:** Gesperrt ist er nur auf der AOD-Karte. Soll er auch in normalen Partien weg?
6. **AOD** ([[Plan/AOD]]): Ist die Stärke mit echter Armee richtig, und sind 12 Stunden für „Schwer“ (100 Wellen) gewollt? Bitte mit 10.000 $ Startgeld testen, das Gefecht stand auf 1.000.000 $.

## Technisch (von Claude zu klären, wenn die Etappe dran ist)
- **„Reagiert nicht“ beim Nutzer in Build 48 und 50 (2026-12-18): war ein Absturz, sehr wahrscheinlich seit Build 54 behoben.**
  - Befund 2026-12-22: Zu beiden Fällen liegen auf dem Haupt-PC kleine Speicherabzüge (`CrashMZ-20261218-185340…`, `…-215827…`), 10 bis 20 s vor der Windows-Meldung. Beide zeigen `0xC0000005`, Schreiben über das Ende eines Puffers in `memcpy`, aufgerufen aus dem Zeichnen; dieselbe Aufrufkette auch in Build 46 (13:45). „Reagiert nicht“ stand da, weil das Spiel gerade den großen Abzug (2 GB) schrieb.
  - Das passt zum Überlauf im Sortier-Topf, den der Kollege mit `ae9416446` behoben hat (über 65535 sortierte Eckpunkte). Nicht bewiesen: Die Zeile ist nicht aufgelöst, die Symbole dieser Builds fehlen hier. Gegenprobe: [[Replays/haenger-build50.rep]] mit Grafik in Build 50 und in der aktuellen Version.
- **„Reagiert nicht“ beim Nutzer am 2026-12-20, 19:01 (Build 62) und 20:40 (Build 64), Ursache offen.** Windows-Bericht `AppHangB1`, Kennungen `b84b` und `3556`, kein Speicherabzug. Beides war am Abend der LAN-Tests zum Wiederbeitreten; offen, ob der Nutzer das Spiel selbst beendet hat. Kommt es wieder: Wächter-Thread, der bei über 8 s Stillstand einen Abzug schreibt.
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
- Welche weiteren Mismatch-Ursachen sind in der Community bekannt (Foren, TheSuperHackers-Fehlerliste bis 2026-12-04)? Vor Etappe 5 recherchieren.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver (vor Etappe 6)?
