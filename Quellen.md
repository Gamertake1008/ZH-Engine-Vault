# Quellen

- **EA-Quellcode** (GPL-3, Feb. 2025): https://github.com/electronicarts/CnC_Generals_Zero_Hour
- **TheSuperHackers / GeneralsGameCode** — Community-Weiterentwicklung, CMake + VS2022, Ziel bisher: kompatibel zu Generals 1.08 / ZH 1.04: https://github.com/TheSuperHackers/GeneralsGameCode
  - Wiki: https://github.com/TheSuperHackers/GeneralsGameCode/wiki
  - **Render-Abstraktion** (Meilenstein „Rendering abstraction“, bobtista): PRs #3417–#3425, #3453 (statische `Renderer`-Klasse), #3699 (Fähigkeitsabfragen, gemergt 2026-12-04). Offen (Stand 2026-12-05), alle auf `main`, aufeinander aufbauend: #3700 `Set_Texture_Transform` (Mapper, `render2d`, `sortingrenderer`, `W3DSnow` …), #3703 `RenderFillMode`/`RenderColorWriteMask` (dazu `W3DScene`, Höhenkarten, WorldBuilder `DrawObject`), #3704 Nebel-des-Krieges-Schicht mit `RenderTexcoordSource`, `Set_Texture_Transform_Count`, `RenderCompare`/`Set_Depth_Compare`, #3705 `RenderBlend`/`RenderBlendOp` (dazu `W3DWater`, `W3DStatusCircle`), #3474 entfernt den ungenutzten `FlatShroudTextureShader`, #3597 Render-Unit-Tests (stephanmeesters). Kein neues Backend angekündigt. Wie wir damit umgehen: [[Plan/DirectX11#Abstimmung mit TheSuperHackers]].
  - Fremder Fork mit D3D11-Backend-Plan (russisch, nur Plan/Entwurf): https://github.com/prnnsn/GeneralsGameCode/issues/125
  - PR #1579 (Animationen/Effekte pro Render-Frame): https://github.com/TheSuperHackers/GeneralsGameCode/pull/1579
- **Fluid Generals Zero Hour** — separates Projekt, Simulation 120 Hz / Render bis 240 FPS: https://www.moddb.com/mods/command-conquer-fluid-generals-zero-hour
- **Contra** auf ModDB: https://www.moddb.com/mods/contra
