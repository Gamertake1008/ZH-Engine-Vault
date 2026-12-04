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

**Einordnung:** Die reine Logik braucht für ein ca. 10–12 Minuten langes Spiel knapp 6 Minuten — also im Schnitt grob die Hälfte der Echtzeit. Da der Anfang des Spiels billig ist, liegt das Spätspiel vermutlich **über** dem 33-ms-Budget pro Logik-Schritt → genau das „Langsamwerden“. Genaue Aufschlüsselung (KI, Pathfinding …) folgt mit Tracy.
