# Offene Fragen

Beantwortete Fragen stehen nicht mehr hier, sondern in [[Entscheidungen]] bzw. [[Plan/Hauptziele]].

## An den Nutzer (ohne Eile)
1. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs (AMD/NVIDIA/Intel, wichtig für die DX11-Abnahme)?
2. **Typische LAN-Runde:** Wie viele Spieler? Gibt es eine Karte, auf der es besonders langsam wird (für ein zweites Mess-Replay)?
3. **Name** für das Projekt? (Der Fenstertitel zeigt heute den Autor des letzten Commits, siehe [[Technik-Fallen]].)

## An den Haupt-PC (vom Kollegen, 2026-12-07; Nutzer: „Haupt-PC entscheidet“)
Einzelheiten in [[Replays/Liste]].
1. **Aufgabe 1, Fall „8 oder mehr Farben“:** Zwei gespielte 8-Spieler-Gefechte kamen auf höchstens 6 bzw. 5 Farben gleichzeitig. Einheiten im Nebel zählen nicht, deshalb ist es im echten Spiel kaum zu erreichen. Reicht für 4h das erzwungene Löschen (`ZH_TEST_OCCLUSION8`), oder soll der Kollege weiter ein echtes Replay suchen? Wenn ja: Gibt es eine Idee, wie man es sicher herbeiführt?
2. **Aufgabe 2, Textur-Schatten:** Auf dem zweiten PC (NVIDIA RTX 3060) sind Textur-Schatten unsichtbar, auch mit `projection-test.patch` (gezählt 2.546, zu sehen keiner). Bitte einmal die Diagnose-INI auf der AMD-Karte prüfen (Anleitung in [[Replays/Liste]], Punkt 4). Soll danach der Haupt-PC das Mod-Replay aufnehmen, weil man den Schatten nur dort sieht? Und soll der Kollege der Ursache auf NVIDIA nachgehen (D3D8-Weg, Renderziel)?

## Technisch (von Claude zu klären, wenn die Etappe dran ist)
- Welche weiteren Mismatch-Ursachen sind in der Community bekannt (Foren, TheSuperHackers-Fehlerliste bis 2026-12-04)? Vor Etappe 5 recherchieren.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver (vor Etappe 6)?
