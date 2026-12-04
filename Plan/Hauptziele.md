# Hauptziele (Liste des Nutzers, 2026-12-04)

Gilt zusammen mit [[Plan/Ziele]] (frühere Bewertung) und [[Plan/64-Bit]]. Reihenfolge in [[Plan/Roadmap]].

| # | Ziel | Einschätzung | Aufwand |
|---|---|---|---|
| 1 | **Logik von Framerate trennen** (30 Logik-Ticks, Bild 60–240 FPS mit Interpolation) | machbar, TheSuperHackers hat Vorarbeit (PR #1579) | groß |
| 2 | **Single-Core-Limit aufheben** | möglich, aber heikel: Lockstep-Netzwerk verlangt, dass alle PCs **exakt** gleich rechnen. Lösung: parallel *berechnen* (z. B. mehrere Pfadsuchen gleichzeitig), Ergebnisse aber in fester Reihenfolge *anwenden*. Leichter Gewinn zuerst: Grafik/Audio/Laden auf eigene Threads. | sehr groß |
| 3 | **DirectX 8 → DirectX 11** (Wunsch des Nutzers) | machbar; Engine nutzt alte Fixed-Function-Grafik → für D3D11 müssen Shader dafür geschrieben werden. Bringt 64 Bit, bessere Schatten, MSAA, Widescreen. | sehr groß |
| 4 | **64 Bit + Speicher** („das Wichtigste“) | braucht zwingend #3 (keine 64-Bit-D3D8) + Ersatz für Miles (Audio) und Bink (Video) | sehr groß |
| 5 | **Pathfinding + Netzwerk** (Brücken/Engpässe, Mismatches) | machbar; Pathfinding-Änderungen ändern Spielverhalten → Replays neu aufnehmen | groß |

## Abhängigkeiten
- #4 (64 Bit) hängt an #3 (Grafik) → Grafik zuerst.
- #2 und #5 überschneiden sich (Pathfinding ist der Hauptkandidat für Mehrkern).
- Alles, was Spiellogik ändert (#2, #4, #5), braucht danach neue Mess-Replays.
