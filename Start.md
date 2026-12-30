# Contra-Engine-Dev

Langzeitprojekt: die Zero-Hour-Engine (SAGE, Quellcode von EA, GPL-3) modernisieren und schneller machen. Basis ist **Vanilla Zero Hour**, Contra nur als Inspiration (siehe [[Entscheidungen]]).

## Einstieg
| Frage | Datei |
|---|---|
| **Wie wird hier gearbeitet (PRIO 1)** | [[CLAUDE]] |
| Was ist entschieden, was ist verworfen | [[Entscheidungen]] |
| Die Ziele des Nutzers | [[Plan/Hauptziele]] |
| **Was ist der nächste Schritt** | [[Plan/Roadmap]] |
| **DirectX-11-Umbau: Plan, Stand, Werkzeuge** | [[Plan/DirectX11]] |
| Material-Shader (gebaut): Regeln und Prüfergebnisse | [[Plan/Material-Shader]] |
| Was Wasser, Gelände und Bildschirmfilter wirklich tun | [[Plan/Effekte]] |
| Welche Zeichenzustände das Spiel benutzt | [[Plan/Zeichenzustaende]] |
| Was am Original (D3D8/D3DX8) gemessen wurde | [[Wissen/D3D8-Verhalten]] |
| 64-Bit-Umbau | [[Plan/64-Bit]] |
| Was gemessen wurde (Logik, Pathfinding) | [[Ist-Stand/Messungen]] |
| Was ist installiert | [[Ist-Stand/Installation]] |
| **Fallen, die schon Zeit gekostet haben** | [[Technik-Fallen]] |
| Was ist noch ungeklärt | [[Offene-Fragen]] |
| Herkunft des Codes, fremde Projekte | [[Quellen]] |
| Logik (Wegfindung, Spitzen, Mehrkern) | [[Plan/Logik]] |
| Launcher (eigener Judgement-Launcher des Nutzers) | [[Plan/Launcher]] |
| Relay-Server fürs Online-Spiel | [[Plan/Relay]] |
| Ausfall-Menü: Mitspieler weg, warten, KI oder stehen lassen | [[Plan/Ausfall-Menue]] |
| Mehr Spielerfarben in der Lobby | [[Plan/Spielerfarben]] |
| Zufallsereignisse: Meteorit | [[Plan/Meteorit]] |
| General Mercer (USA, Cybernetik) | [[Plan/General-Mercer]] |
| AOD: Wellen-Verteidigung (Karte, Modus) | [[Plan/AOD]] |
| Mercers Skilltree (Entwurf) | [[Plan/Mercer-Forschung]] |
| Alien-Fraktion „Die Splitter“ (nur Konzept) | [[Plan/Alien-Fraktion]] |
| Vault und Code auf einem zweiten PC | [[Anleitung-Kollege]] |

## Wo der Code liegt
- Engine: `C:\Users\tanki\Desktop\ZH-Engine`, GitHub `Gamertake1008/ZH-Engine` (**öffentlich** seit 2026-12-15), Hauptzweig **`dx11`** (DirectX 11, D3D8 seit 2026-12-13 gelöscht). `main` ist der alte D3D8-Stand vom 2026-12-05 (was damit passiert, entscheidet der Nutzer). Zweige, die noch nicht in `dx11` sind: [[Plan/Roadmap]], „Wer arbeitet gerade woran“.
- Launcher: `C:\Users\tanki\Desktop\judgement-launcher` (eigener Launcher des Nutzers, Tauri 2 + React, nicht in Git), [[Plan/Launcher]].
- Testordner zum Spielen und Messen: `C:\Users\tanki\ZH-Engine-Test` (Start: Desktop-Verknüpfung „ZH-Engine starten“).
