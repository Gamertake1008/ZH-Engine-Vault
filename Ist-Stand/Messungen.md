# Messungen

Feste Basis: Replay `Messungen/messung1.rep` (gespielt 2026-12-04 vom Nutzer, Skirmish gegen viele KI auf Hard, ca. 10–12 Min.).

## Headless-Replay (nur Spiellogik, ohne Grafik)
Befehl im Testordner: `generalszh.exe -headless -replay messung1.rep`

| Datum | Build | Dauer | CPU | Bemerkung |
|---|---|---|---|---|
| 2026-12-04 | Release `b0d4b4a80` (TSH + Steam-Fixes), 32 Bit | **348,3 s** | 346,5 s | Basiswert. Ryzen 5 9600X. |

## Tracy, Logikzeit pro Spielminute (messung1, 2026-12-04)
Spiel = 28.731 Logik-Schritte ≈ **16 Min Spielzeit**. Budget pro Schritt bei 30 Ticks/s: **33,3 ms** (inkl. Grafik!).

| Spielminute | Ø ms/Schritt | Max ms | Schritte > 33 ms |
|---|---|---|---|
| 0–3 | 0,6–3,8 | bis 556 (Laden) | 3–25 |
| 4 | 6,9 | 112 | 72 |
| 5 | 13,2 | 121 | 184 |
| **6** | **17,6** | 115 | **284** |
| 7–9 | 16,9–19,3 | 73–123 | 47–133 |
| 10–12 | 14,1–17,8 | 67–81 | 10–26 |
| 13–15 | 11,5–12,0 | 36–54 | 2–4 |

**Befund:** Schon **ohne Grafik** braucht die Logik in der Hauptschlacht (Min 5–10) im Schnitt 17–19 ms, also über die Hälfte des Budgets; Hunderte Schritte pro Minute reißen die 33 ms allein. Mit Grafik obendrauf → Spiel wird langsamer. Die Spitzen (70–120 ms) sind einzelne teure Schritte → Ruckler.

## Tracy mit Messpunkten — WAS kostet die Zeit (messung1b, 2026-12-04)
Build `win32-profile` + eigene Messpunkte (Commit folgt), `-headless -noaudio -replay messung1.rep`. Gesamt-Logik 351 s.

| Bereich | Zeit | Anteil | Aufrufe | Ø | Max |
|---|---|---|---|---|---|
| **Pathfinding (processPathfindQueue)** | **242,7 s** | **69 %** | 28.731 | 8,4 ms | **388 ms** |
| ↳ findPath | 168,3 s | 48 % | 64.992 | 2,6 ms | 336 ms |
| ↳ findClosestPath | 50,3 s | 14 % | 19.308 | 2,6 ms | 75 ms |
| ↳ findAttackPath | 22,6 s | 6 % | 16.265 | 1,4 ms | 8 ms |
| Objekt-Updates (alle Einheiten-Module) | 82,9 s | 24 % | | 2,9 ms | 19 ms |
| ↳ davon Umgebungssuche (iterateObjectsInRange) | 19,0 s | 5 % | 1,16 Mio | 16 µs | |
| Partition-Update | 10,6 s | 3 % | | | |
| Skripte | 7,8 s | 2 % | | | 90 ms |
| Skirmish-KI (AIPlayer) | 3,6 s | 1 % | | | 218 ms |

**Befund: Die Wegfindung ist DER Flaschenhals — ca. 70 % der Logikzeit, und die Ausreißer bis 388 ms in einem einzigen Schritt sind die Ruckler.** Die „KI“ im Sinne von Entscheidungen (AIPlayer) kostet fast nichts. Vermutung des Nutzers „KI und Pathfinding“ → genauer: **Pathfinding**.

## Schneller Hebel gefunden
TheSuperHackers hat eine schnellere Wegfindung schon eingebaut (Kommentar in `PathfindCell.cpp`: „reducing pathfinding overhead by 50–66 %“), **aber nur aktiv, wenn der Build nicht retail-kompatibel ist** (`RETAIL_COMPATIBLE_PATHFINDING`). Schalter: CMake `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF` → schaltet alle retail-inkompatiblen Fixes ein. Folge: kein Zusammenspiel mit normalem ZH, alte Replays (auch messung1) laufen auseinander → neues Mess-Replay nötig.

**Einordnung:** Die reine Logik braucht für ein ca. 10–12 Minuten langes Spiel knapp 6 Minuten — also im Schnitt grob die Hälfte der Echtzeit. Da der Anfang des Spiels billig ist, liegt das Spätspiel vermutlich **über** dem 33-ms-Budget pro Logik-Schritt → genau das „Langsamwerden“. Genaue Aufschlüsselung (KI, Pathfinding …) folgt mit Tracy.
