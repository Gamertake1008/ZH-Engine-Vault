# Hauptziele

Reihenfolge der Umsetzung: [[Plan/Roadmap]]. Entscheidungen dazu: [[Entscheidungen]].

## Was den Nutzer am meisten stört (2026-12-04)
1. **Mismatches.** Laut Erfahrung des Nutzers (2026-12-07) kommen **rund 99 % von überlasteter Wegfindung** (Pathfinding am Limit in großen Schlachten); Mismatch-Fälle bei LAN-Runden zu sammeln geht derzeit nicht (keine Runden). Lösung: alle haben exakt dieselbe exe und dieselben Daten (Launcher prüft per Prüfsumme), bekannte Determinismus-Fehler beheben (TheSuperHackers hat schon einige), Mismatch-Logs auswerten.
2. **Langsames Gameplay in großen Schlachten.** Gemessen: Die Wegfindung braucht ~70 % der Logikzeit ([[Ist-Stand/Messungen]]).
3. **FPS-Limit.**
4. **LAN über Radmin/Hamachi** soll so gut wie möglich laufen.

## Die 5 Hauptziele (Liste des Nutzers, 2026-12-04)
| # | Ziel | Einschätzung | Aufwand |
|---|---|---|---|
| 1 | **Logik von Framerate trennen** (30 Logik-Ticks, Bild 60–240 FPS mit Interpolation) | machbar, wird selbst gebaut. Macht das Bild flüssiger, aber die Schlacht nicht schneller. Fallen: Partikel, Kamera-Skripte, Animationen, Projektile, Maus-Picking. | groß |
| 2 | **Single-Core-Limit aufheben** | heikel: Lockstep verlangt, dass alle PCs **exakt** gleich rechnen. Parallel *berechnen* (z. B. mehrere Pfadsuchen), Ergebnisse in fester Reihenfolge *anwenden*. Leichter Gewinn zuerst: Grafik/Audio/Laden auf eigene Threads. | sehr groß |
| 3 | **DirectX 8 → DirectX 11** | läuft: [[Plan/DirectX11]]. Bringt 64 Bit, MSAA, bessere Schatten, moderne Auflösungen. | sehr groß |
| 4 | **64 Bit + Speicher** („das Wichtigste“) | braucht zwingend #3 (keine 64-Bit-D3D8) + Ersatz für Miles und Bink: [[Plan/64-Bit]] | sehr groß |
| 5 | **Pathfinding + Netzwerk** (Brücken/Engpässe, Mismatches) | machbar; ändert Spielverhalten → Replays neu aufnehmen | groß |

## Abhängigkeiten
- #4 (64 Bit) hängt an #3 (Grafik) → Grafik zuerst.
- #2 und #5 überschneiden sich (Pathfinding ist der Hauptkandidat für Mehrkern).
- Alles, was Spiellogik ändert (#2, #4, #5), braucht danach neue Mess-Replays.

## Weitere Ideen (ungeprüft, nur nach Messung)
- **INI- und Asset-Cache:** binärer Cache nach dem ersten Start. Bringt nur Ladezeit. Erst messen, wie viel vom Start INI ist.
- **Speicher-Pools:** SAGE hat schon eigene (`GameMemory`, `MemoryPoolObject`). Nur, wenn ein Profiler zeigt, dass Speicheranforderungen bremsen.
- **Netz:** ZH ist Peer-to-Peer; für Online reicht ein kleiner Lobby-/Vermittlungsserver. Eingabeverzögerung, Paketgrößen und Verhalten bei Paketverlust über VPN optimieren.
