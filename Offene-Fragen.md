# Offene Fragen

Beantwortete Fragen stehen nicht mehr hier, sondern in [[Entscheidungen]] bzw. [[Plan/Hauptziele]].

## An den Nutzer (ohne Eile)
1. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs (AMD/NVIDIA/Intel, wichtig für die DX11-Abnahme)?
2. **Typische LAN-Runde:** Wie viele Spieler? Gibt es eine Karte, auf der es besonders langsam wird (für ein zweites Mess-Replay)?
3. **Name** für das Projekt? (Der Fenstertitel zeigt heute den Autor des letzten Commits, siehe [[Technik-Fallen]].)

## Technisch (von Claude zu klären, wenn die Etappe dran ist)
- **Seltenes Flackern in den Prüfbildern, auch im Original (gefunden 2026-12-08).** Drei Stellen, bisher je genau zwei Bildvarianten:
  - `lights-out` Frame 300: 70 Pixel ganz oben (x 966–975, y 1–15). In der seltenen Variante fehlt die obere linke Ecke eines dunklen Objekts am Bildrand, man sieht den Boden.
  - `messung1` Frame 1800: ein Bildpunkt (725, 376), Farbwert um 1–2 anders.
  - `lights-out` Frame 2100 (einmal gesehen 2026-12-08, Basis-exe): 54 Pixel an einem kleinen blauen Strich (x 913–919, y 416–428).
  - Häufigkeit mit 12 Spielen gleichzeitig: lights-out 5 von 96, messung1 3 von 96 (vorher je 1 von 24). Basis-exe und Umbau-exe flackern gleich, mal die eine, mal die andere Seite. **Kein Fehler aus dem Umbau**, darum waren auch die alten 1-Pixel-Fälle aus 4d/4e/4g/4i keiner.
  - Ausgeschlossen: Ladebildschirm (seit dem Aufnahme-Umbau gleich), Wanduhr in Nebel und Uferwellen (seit dem Aufnahme-Umbau feste Zeit, Häufigkeit unverändert), Texturladen im Hintergrund (Vorschaubilder sind aus, `W3DDisplay.cpp`, `Set_Thumbnail_Enabled(false)`, also wird jede Textur sofort geladen).
  - Nächste Prüfungen: mit Schatten aus zählen (`flacker-zaehlen.ps1` im Testordner, 96 Läufe); Client-Zufall je Bild mitschreiben ([[Werkzeuge/ladezeit-zufall-test.patch]]) und eine seltene gegen eine normale Variante vergleichen.
  - Bis dahin kein Hindernis: `multi-check.ps1` und `port-check.ps1` nehmen bei einer Abweichung beide Seiten noch einmal auf und zählen nur, was sich wiederholt.
- Welche weiteren Mismatch-Ursachen sind in der Community bekannt (Foren, TheSuperHackers-Fehlerliste bis 2026-12-04)? Vor Etappe 5 recherchieren.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver (vor Etappe 6)?
