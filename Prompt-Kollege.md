# Prompt für den Claude des Kollegen (Stand 2026-12-07 nachts)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md und Anleitung-Kollege.md. Antworte auf Deutsch.

Wichtig: Der Haupt-PC arbeitet ohne Nutzer automatisch am DirectX-11-Umbau weiter, Weg Schritt 4f–4j (Szene und Schatten, siehe Plan/Szene-und-Schatten.md). Halte dich streng an den Abschnitt „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md:
- Nicht auf den Zweig dx11 pushen, nichts in dx11 zusammenführen. Eigene Arbeit nur auf Zweigen kollege/<thema>.
- Die dort aufgelisteten Engine-Dateien nicht anfassen (W3DScene, alles in Shadow/, scene.cpp/.h, Renderer.h, rendereffect.h, DX8-Backend, dx8wrapper, W3DShaderManager, TerrainTex, HeightMap, W3DWater, W3DView, W3DDisplay usw.).
- Szene/Schatten und die 64-Bit-Vorarbeit Ton und Videos (Miles/Bink) macht der Haupt-PC – nicht übernehmen.
- Im Vault Plan/Szene-und-Schatten.md, Plan/Effekte.md, Plan/64-Bit.md, Entscheidungen.md und Start.md nicht bearbeiten; in Plan/DirectX11.md nur in den Abschnitten der eigenen Aufgaben schreiben. Vor jedem Schreiben git pull, danach sofort pushen.

Arbeite die freien Aufgaben aus Anleitung-Kollege.md der Reihe nach ab: 2 (all-maps.py über alle 62 Karten), 3 (Texture-Mapper suchen), 4 (Bildschirmfilter im echten Spiel finden), 5 (nur mit NVIDIA-Karte). Regeln: keine Abkürzungen, Determinismus ist heilig, Test-Patches nie einchecken, keine Spieldateien/exe ins Repo, nichts von TheSuperHackers übernehmen. Bei Unklarheit den eigenen Nutzer fragen statt raten.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
