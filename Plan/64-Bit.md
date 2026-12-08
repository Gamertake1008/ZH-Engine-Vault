# 64-Bit-Umbau (Wunsch Nutzer 2026-12-04: „das Wichtigste“)

## Was dagegen steht (alles 32-Bit-only)
| Teil | Heute | 64-Bit-Ersatz |
|---|---|---|
| Grafik | **DirectX 8** — Windows hat **keine** 64-Bit-d3d8.dll | **DirectX 11** (entschieden, läuft: [[Plan/DirectX11]]) |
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
- **Gewinn:** mehr als 4 GB Speicher (keine Speicher-Abstürze in Riesen-Schlachten, Platz für HD-Texturen/Effekte), moderne Bibliotheken. Reine Geschwindigkeit: eher wenig — das Langsamwerden kommt von der Wegfindung.

## Reihenfolge
1. Messen: erledigt (Basis `messung1`, [[Ist-Stand/Messungen]]).
2. Grafik auf DirectX 11 (läuft, braucht man für 64 Bit zwingend).
   - Danach zuerst die sichtbaren Grafik-Verbesserungen (Etappe 3b in [[Plan/Roadmap]], vorgezogen vom Nutzer am 2026-12-08), dann erst 64 Bit.
3. Audio + Video ersetzen. **Macht der Kollege auf `kollege/x64`** (Nutzer 2026-12-08, [[Entscheidungen]]), parallel zu DirectX 11, Aufgaben in [[Anleitung-Kollege]].
   - **Erst Ton, dann Videos:** Der FFmpeg-Videospieler im Code (`Core/GameEngineDevice/Source/VideoDevice/FFmpeg`, Build-Schalter `RTS_BUILD_OPTION_FFMPEG`, aus) gibt seinen Ton über ein `OpenALAudioDevice` aus, und das gibt es bei uns nicht. Ohne neues Tongerät also auch kein FFmpeg-Video.
   - **Der Ton ist logik-nah:** Kartenskript-Sounds ziehen beim Auswählen der Variante den Logik-Zufall (`AudioEventRTS::generateFilename`, [[Technik-Fallen]]), und mehrere Logik-Module fragen `isCurrentlyPlaying` ab (Geschützturm, Jet, Dauerfeuer, Zug, Raketenstellung; nur um ihren eigenen Sound neu zu starten). Der logik-nahe Teil steht in `GameAudio.cpp`/`AudioEventRTS.cpp` und bleibt unverändert; ersetzt wird nur das Gerät (`MilesAudioManager`).
4. Code 64-Bit-fest machen, x64-Build (Vorbereitung auch beim Kollegen; bauen und starten erst nach DirectX 11).
5. Prüfen, was GeneralsX schon gelöst hat, bevor wir es selbst bauen.
