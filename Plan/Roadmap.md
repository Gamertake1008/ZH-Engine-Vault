# Roadmap (Stand 2026-12-04)

Basis: Vanilla Zero Hour + eigene Engine (Fork TheSuperHackers). Siehe [[Entscheidungen]].

## Etappe 1 — Fundament
- [x] TheSuperHackers-Code geklont → `Desktop\ZH-Engine`
- [x] exe bauen (Preset `win32`, VS 2022) → `build\win32\GeneralsMD\Release\generalszh.exe`, als `generalszh.exe` in den Spielordner kopiert (2026-12-04). Brauchte VS-Komponente **MFC** (`afxres.h`).
- [x] mit Steam-ZH starten und testen → läuft im Testordner `C:\Users\tanki\ZH-Engine-Test` (ohne GenTool), Spiel auf Englisch (2026-12-04)
- [x] Profil-Build (`win32-profile`, Tracy) bauen → `build\win32-profile\GeneralsMD\Release\generalszh.exe` (2026-12-04, noch nicht im Spielordner)
- [x] Tracy Profiler v0.13.1 → `C:\Users\tanki\Tools\Tracy\tracy-profiler.exe`; Mess-exe liegt als `generalszh-profile.exe` im Testordner (2026-12-04)
- [ ] Testreplay einer großen Schlacht aufnehmen → feste Messbasis (Nutzer, mit unserer exe, Name `Messung1`)

## Etappe 2 — Messen
- [ ] Tracy: Zeit pro Logik-Tick aufschlüsseln (KI, Pathfinding, Waffen, Partikel, Rendering)
- [ ] Ergebnisse in `Ist-Stand/Messungen.md`

## Etappe 3 — Optimieren (Reihenfolge nach Messung)
- [ ] KI / Pathfinding beschleunigen (deterministisch, Replay bitgleich)
- [ ] Logik/Render-Entkopplung → FPS-Limit weg
- [ ] Mismatch-Ursachen fixen

## Etappe 4 — Launcher & Netzwerk
- [ ] Eigener Launcher: Installation, Updates, Prüfsummen, Spielstart
- [ ] Netzcode für Radmin/Hamachi optimieren
- [ ] Online-Lobby: kostenlos machbar? (Lobby z. B. auf Cloudflare-Free; Peer-to-Peer mit NAT-Durchstich; Fallback VPN)

## Etappe 5 — Inhalt
- [ ] Neue Effekte (inspiriert von Contra, selbst gebaut)
- [ ] Balance / neue Inhalte nach Wunsch der Community
