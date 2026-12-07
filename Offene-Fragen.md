# Offene Fragen

Beantwortete Fragen stehen nicht mehr hier, sondern in [[Entscheidungen]] bzw. [[Plan/Hauptziele]].

## An den Nutzer (ohne Eile)
1. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs (AMD/NVIDIA/Intel, wichtig für die DX11-Abnahme)?
2. **Typische LAN-Runde:** Wie viele Spieler? Gibt es eine Karte, auf der es besonders langsam wird (für ein zweites Mess-Replay)?
3. **Name** für das Projekt? (Der Fenstertitel zeigt heute den Autor des letzten Commits, siehe [[Technik-Fallen]].)

## Technisch (von Claude zu klären, wenn die Etappe dran ist)
- Welche weiteren Mismatch-Ursachen sind in der Community bekannt (Foren, TheSuperHackers-Fehlerliste bis 2026-12-04)? Vor Etappe 5 recherchieren.
- **Textur-Schatten unter DX11 (vor Weg Schritt 6 klären):** Das Original zeichnet sie nur durch Treiber-Zufall. Der Projektor kennt seine Größe noch nicht (Viewport 0×0, NVIDIA zeichnet nichts), beim Auftragen ist das leere gemeinsame Renderziel gebunden, und die Farbe hängt an einer fehlenden Diffusfarbe ([[Replays/Liste]], Punkt 7). Zuerst auf der AMD-Karte mit `projection-diag.patch` messen, was der AMD-Treiber anders macht. Danach entscheidet der Nutzer, ob DX11 das AMD-Bild nachbaut oder das, was der Code offensichtlich wollte. Betrifft nur Mods mit `SHADOW_PROJECTION`.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver (vor Etappe 6)?
