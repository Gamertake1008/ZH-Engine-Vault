# Ziele und Machbarkeit (erste Einschätzung 2026-12-04)

Ursprung: ein KI-generierter Plan mit vier Punkten. Bewertung von Claude, noch nicht durch Messungen belegt.

## Prioritäten des Nutzers (2026-12-04)
1. **Keine Mismatches** — Lösung: alle haben exakt dieselbe exe + dieselben Daten; ein eigener Launcher prüft das per Prüfsumme vor dem Spiel; bekannte Nicht-Determinismus-Bugs fixen (TheSuperHackers hat schon einige). Mismatch-Logs auswerten, um Ursachen zu finden.
2. **Schnelles Gameplay in großen Schlachten** — Logik-Tick profilen (Pathfinding, KI, Waffen, Partikel) und gezielt optimieren. Da keine Retail-Kompatibilität nötig ist (siehe [[Entscheidungen]]), sind auch tiefere Umbauten erlaubt, solange deterministisch.
3. **FPS-Limit weg** — Punkt 2 unten (Entkopplung).
4. **LAN über Radmin/Hamachi optimieren** — Lockstep-Netzcode: Eingabeverzögerung/Run-ahead, Paketgrößen, Verhalten bei Paketverlust und schwankendem Ping über VPN. Online ohne teuren Server ist möglich: ZH ist **Peer-to-Peer**, ein Server braucht nur Lobby/Vermittlung (klein, billig) — später prüfen.

## 0. Vorbedingung — gilt für alles
Contra X läuft mit **eigener exe** (siehe [[Ist-Stand/Installation]]). Eine selbst gebaute exe aus dem EA-Quellcode muss alles können, was Contra an seiner exe verändert hat, sonst stürzt Contra ab oder verhält sich falsch. **Das zuerst klären**, bevor eine Zeile optimiert wird.

## 1. Build-System & moderner Compiler — ✅ machbar, aber schon erledigt
- **TheSuperHackers** (GeneralsGameCode) hat genau das gemacht: CMake, Build mit VS 2022. → Darauf aufbauen statt neu anfangen ([[Quellen]]).
- C++20 / Clang / GCC: geringer Nutzen. Die Engine hängt an Windows + DirectX 8; GCC/Clang brächte vor allem Arbeit.
- Erwarteter Gewinn durch Compiler allein: **klein** (einstellige Prozent). Der eigentliche Wert: Debugger, Sanitizer, Profiler funktionieren.

## 2. Logik-Tick vom Rendering entkoppeln (Interpolation) — ⚠️ machbar, schwerster Punkt, größter spürbarer Gewinn
- Logik bleibt bei 30 Ticks/s, nur die Darstellung wird zwischen den Ticks interpoliert → Determinismus bleibt erhalten, wenn sauber getrennt.
- TheSuperHackers arbeitet bereits daran (z. B. PR #1579: Animationen pro Render-Frame). Stand prüfen, bevor wir selbst bauen.
- Fallen: Partikel, Kamera-Skripte, Einheiten-Animationen, Projektile, Auswahl/Maus-Picking, Contra-eigene Effekte.
- **Wichtig:** Das „Langsamwerden“ in großen Contra-Schlachten ist meist **CPU-Zeit pro Logik-Tick** (Pathfinding, KI, Waffen), nicht Rendering. Interpolation macht das Bild flüssiger, aber nicht die Schlacht schneller.

## 3. Memory-Pooling & Allokatoren — ❓ Annahme im Plan teilweise falsch
- SAGE hat **schon eigene Memory-Pools** (`GameMemory`, `MemoryPoolObject`), Partikel/Objekte laufen bereits darüber.
- Nur sinnvoll, wenn ein Profiler zeigt, dass Allokationen wirklich bremsen. Gewinn **ungewiss**.

## 4. INI- & Asset-Caching — ✅ machbar, mittlerer Aufwand
- Contra-INIs sind groß (35 MB Archiv); binärer Cache nach erstem Start ist realistisch.
- Paralleles Laden ist schwieriger (Parser global, Reihenfolge zählt).
- Gewinn betrifft **nur die Ladezeit**, nicht das Spielen. Erst messen, wie lange der Start dauert und wie viel davon INI vs. Texturen/Audio ist.

## Eigene Ergänzung: Profiling zuerst
Ein Mess-Build mit Zeitmessung pro Logik-Tick und pro Render-Frame, abgespielt mit einem festen Contra-Replay einer großen Schlacht. Erst damit wissen wir, welcher der Punkte 2–4 sich lohnt.

## Multiplayer-Hinweis
Jede Änderung an der Spiellogik → **Mismatch** mit Spielern, die die normale Contra-exe haben. Reine Rendering-/Lade-Änderungen sind unkritischer, aber auch da: alle Mitspieler bräuchten dieselbe exe.
