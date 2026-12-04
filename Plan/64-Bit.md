# 64-Bit-Umbau (Wunsch Nutzer 2026-12-04: „das Wichtigste“)

## Was dagegen steht (alles 32-Bit-only)
| Teil | Heute | 64-Bit-Ersatz |
|---|---|---|
| Grafik | **DirectX 8** — Windows hat **keine** 64-Bit-d3d8.dll | D3D9 (64-Bit vorhanden) oder Vulkan/DXVK |
| Audio | **Miles Sound System** (`mss32.dll`, fertige 32-Bit-DLL) | OpenAL / miniaudio |
| Videos | **Bink** (`binkw32.dll`) | FFmpeg |
| Code | Zeiger in `int` gespeichert, Inline-Assembler, x87-Gleitkomma | durchsuchen und korrigieren |
| Build | CMake erlaubt nur 32 Bit (`cmake/mingw.cmake` bricht bei 64 Bit ab) | Presets für x64 |

## Wer schon daran arbeitet
- **GeneralsX** (Fork, plattformübergreifend, SDL3 + DXVK + OpenAL, 64 Bit): Linux/macOS laufen laut README, **64-Bit-Windows noch unfertig**. https://github.com/fbraz3/generalsX
- Wiki-Seite bei TheSuperHackers zu einem MSVC-2022-x64-Build (jmarshall2323).
- TheSuperHackers selbst: kein offizielles 64-Bit (Stand Recherche 2026-12-04).

## Folgen
- **Determinismus:** 64-Bit nutzt SSE statt x87 → Rechenergebnisse ändern sich minimal → alte Replays laufen auseinander, Mischen von 32-/64-Bit-Spielern = Mismatch. Für uns okay (alle bekommen dieselbe exe), aber **Messbasis-Replays müssen nach dem Umbau neu aufgenommen werden**.
- **Gewinn:** mehr als 4 GB Speicher (keine Speicher-Abstürze in Riesen-Schlachten, Platz für HD-Texturen/Effekte), moderne Bibliotheken, Vulkan. Reine Geschwindigkeit: eher wenig — das Langsamwerden kommt von KI/Pathfinding.

## Vorgeschlagene Reihenfolge
1. Messen (Basis mit `messung1`), damit wir Gewinne sehen.
2. Grafik von D3D8 auf etwas mit 64-Bit umstellen (größter Brocken, braucht man für 64 Bit zwingend).
3. Audio + Video ersetzen.
4. Code 64-Bit-fest machen, x64-Build.
5. Prüfen, was GeneralsX schon gelöst hat, bevor wir es selbst bauen.
