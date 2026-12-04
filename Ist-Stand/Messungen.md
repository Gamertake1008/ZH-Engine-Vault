# Messungen

Feste Basis: Replay `Messungen/messung1.rep` (gespielt 2026-12-04 vom Nutzer, Skirmish gegen viele KI auf Hard, ca. 10–12 Min.).

## Headless-Replay (nur Spiellogik, ohne Grafik)
Befehl im Testordner: `generalszh.exe -headless -replay messung1.rep`

| Datum | Build | Dauer | CPU | Bemerkung |
|---|---|---|---|---|
| 2026-12-04 | Release `b0d4b4a80` (TSH + Steam-Fixes), 32 Bit | **348,3 s** | 346,5 s | Basiswert. Ryzen 5 9600X. |

**Einordnung:** Die reine Logik braucht für ein ca. 10–12 Minuten langes Spiel knapp 6 Minuten — also im Schnitt grob die Hälfte der Echtzeit. Da der Anfang des Spiels billig ist, liegt das Spätspiel vermutlich **über** dem 33-ms-Budget pro Logik-Schritt → genau das „Langsamwerden“. Genaue Aufschlüsselung (KI, Pathfinding …) folgt mit Tracy.
