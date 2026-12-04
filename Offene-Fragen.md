# Offene Fragen

## Beantwortet (2026-12-04)
- **Was stört am meisten:** Mismatches, langsames Gameplay (große Schlachten), FPS-Limit. → Prioritäten in [[Plan/Ziele]].
- **Multiplayer:** Online wäre schön, Sorge vor Serverkosten → vorerst **LAN über Radmin/Hamachi, maximal optimiert**.
- **Für wen:** eigene Community, **ca. 250 Leute**.
- **Umfang:** soll **wirklich groß** werden — eigene Engine, quasi ein neues Spiel.
- **Basis:** offen — Vanilla Zero Hour oder Contra X, „was besser geeignet ist“. Empfehlung siehe [[Entscheidungen]].

## Noch offen an den Nutzer
1. **Contra-Team:** Kennt jemand von euch die Contra-Entwickler / ist im Contra-Discord aktiv? Ihre Erlaubnis bzw. Mitarbeit entscheidet, ob Contra als Inhalt infrage kommt.
2. **Mitstreiter:** Gibt es in der Community Leute, die C++, 3D-Modelle (W3D), INI-Modding oder Mapping können? Und Tester mit verschiedenen PCs?
3. **GitHub:** Konto vorhanden? Bei Weitergabe der exe muss der Quellcode wegen GPL-3 ohnehin veröffentlicht werden.
4. **Messbasis:** Karte/Replay, wo es besonders langsam wird? Wie viele Spieler sind typisch in einer LAN-Runde?
5. **Wann treten Mismatches auf?** Mitten im Spiel nach X Minuten, direkt am Anfang, nur bei bestimmten Leuten?
6. **Name** für das Projekt?

## Zurückgestellt
- ~~2026-12-04: Retail-Kompatibilität abschalten~~ → geklärt: Kompatibilität ist kein Ziel. Der Schalter wird umgelegt, sobald der DirectX-11-Pixelvergleich das alte Replay nicht mehr braucht. Siehe [[Entscheidungen]].

## Technisch (von Claude zu klären)
- Was hat Contra an `generals.ctr` gegenüber `Game.dat` verändert? (Binärvergleich, Contra-Discord/ModDB)
- Läuft Contra X auf einer TheSuperHackers-exe?
- Welche Version ist `Game.dat` genau (1.04 Steam)?
- Aktueller Stand der FPS-Entkopplung und der Mismatch-Fixes bei TheSuperHackers.
- Welche Community-Lobbydienste für Online gibt es heute, was kostet ein eigener Lobbyserver?
- ~~2026-12-04~~ → **erledigt:** Der Nutzer hat im Spiel Very High eingestellt (`StaticGameLOD = VeryHigh`). Warum es vorher trotz `StaticGameLOD = Custom` in der `Options.ini` auf Detailstufe Low?**
  - Gemessen bei Replay-Aufnahmen mit unserer Exe: `staticLOD=0`, Schatten aus. In der `Options.ini` steht `IdealStaticGameLOD = Low`.
  - Möglicherweise spielt der Nutzer mit unserer Exe auch ohne Schatten. Das sollte er im Spiel prüfen: Optionen → Detail.
  - Für das Messwerkzeug ist es egal, die Aufnahme erzwingt jetzt Very High.
