# Installation (geprüft 2026-12-04)

**Spielordner:** `C:\Program Files (x86)\Steam\steamapps\common\Command & Conquer Generals - Zero Hour` (Steam, „The Ultimate Collection“)

## Contra
- Version **Contra X 10.0.2 Beta 2 Patch 1**, verwaltet über **GenLauncher** (`GenLauncher.exe`, Konfig in `.GenLauncherFolder\GenLauncherCfg.yaml`, Dateien in `GLM\Contra\…`).
- Die Contra-Daten liegen als `!ContraXBeta2_*.ctr` im Spielordner. Das sind **normale BIG-Archive** (Kopf `BIGF`), nur umbenannt. Wichtig: `_INI.ctr` (35 MB), `_W3D.ctr`, `_Textures.ctr` (730 MB), `_AI.ctr`, `_GameData.ctr`.
- Optionale Add-ons mit `!!`-Präfix (HD-Cameos, ControlBar, Fog/Water aus …) laden nach den `!`-Archiven und überschreiben sie.
- **Contra bringt eine eigene Spiel-exe mit:** `generals.ctr` = `modded.exe` (gleiche MD5 `ee7d5e6c…`, 6,48 MB). Die originale Steam-exe ist `Game.dat` (6,55 MB). → Contra verlässt sich auf eine veränderte Engine-exe. **Was darin geändert ist, ist noch unbekannt** — Kernfrage für das Projekt, siehe [[Offene-Fragen]].

## Zusatzwerkzeuge im Ordner
- **GenTool** (`d3d8.dll`, `d3d8.cfg` mit `[gentool76]`): Overlay, Kamera-Pitch, FPS-Anzeige.
- ENB-Reste (`d3d8.enb`, `config.enb`, 2011) — vermutlich ungenutzt.
- `WorldBuilder.exe` und `WorldBuilder_Ctr.exe` (Contra-Variante).

## Entwicklungsumgebung am PC
- Visual Studio Community 2022 **mit C++-Werkzeugen**, CMake (im VS enthalten), Git, Python 3.14.
- Kein separates Clang/GCC.
- CPU Ryzen 5 9600X, 32 GB RAM, GPU RX 9060 XT 16 GB (AMD).
