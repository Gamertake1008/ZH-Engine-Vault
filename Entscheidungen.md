# Entscheidungen

Nur was **heute gilt**. Verworfene Wege stehen unten, je eine Zeile, damit sie nicht wieder aufgegriffen werden. Der genaue Verlauf steht im Git-Verlauf dieses Vaults.

## Projekt
- **Basis ist Vanilla Zero Hour (Steam-Version) + eigene Engine.** Contra dient nur als Inspiration für Effekte. Effekte werden selbst gebaut, **keine Contra-Dateien kopieren**. (2026-12-04)
- **Geschlossene Community (~250 Leute).** Alle spielen über unseren Launcher mit unseren Dateien. **Kompatibilität mit dem Original ist kein Ziel**: Logik darf geändert werden, solange sie deterministisch bleibt. (2026-12-04)
  - Der Build-Schalter `RETAIL_COMPATIBLE_GAME=OFF` (schnellere Wegfindung von TheSuperHackers) wird erst umgelegt, wenn der DirectX-11-Bildvergleich das Mess-Replay `messung1` nicht mehr braucht. Danach mit neuem Mess-Replay.
- **Eigener Launcher** (Prüfsummen gegen Mismatches, Updates). **Online**, wenn kostenlos und mit guter Verbindung machbar, sonst LAN über Radmin/Hamachi. (2026-12-04)
- **Reihenfolge: erst Engine-Umbau (DirectX 11 + 64 Bit), danach Pathfinding.** (2026-12-04, Nutzer ausdrücklich)
- **Sichtbare Grafik-Verbesserungen direkt nach DirectX 11, vor 64 Bit** (Etappe 3b in [[Plan/Roadmap]]). Voraussetzung: Etappe 3 ganz fertig (DX8 gegen DX11 pixelgleich, Prüflücken geschlossen, Referenzbilder mit der DX8-exe gezogen), weil jede Verbesserung das Bild ändert und danach nichts mehr gegen das Original verglichen werden kann. Was die Logik-Entkopplung braucht (freies FPS-Limit), bleibt in Etappe 5. (2026-12-08, Nutzer: „Ja, vorziehen“)

## Code und Repos
- Code: `C:\Users\tanki\Desktop\ZH-Engine`, privat auf GitHub `Gamertake1008/ZH-Engine` (einziges Remote `origin`). Der DirectX-11-Umbau läuft auf Zweig **`dx11`**, `main` bleibt die spielbare D3D8-Version. (2026-12-04)
- **Eigene Engine, keine Übernahmen mehr von TheSuperHackers.** Unsere Basis ist ihr Code bis Commit `7cd970487` (2026-12-04). Ihre spätere Arbeit wird weder gemergt noch abgeschrieben; das Remote `upstream` ist entfernt. Ihre offenen Arbeiten spielen für unsere Planung keine Rolle mehr. (2026-12-05, Nutzer: „wir übernehmen von denen nichts neues mehr … ich will ja mein eigenes haben“)
- **Keine GitHub-Abläufe (Actions).** Die von TheSuperHackers mitgekommenen Abläufe (Bauen bei jedem Push auf `main`, wöchentliche Veröffentlichung freitags, PR-Prüfung) sind auf `main` und `dx11` gelöscht (Engine `fc70f05c4` / `be077f500`). Gebaut und geprüft wird lokal. (2026-12-05, Nutzer)
- **Keine Pull Requests an TheSuperHackers.** Ihre AI_POLICY verbietet KI-generierte PRs. (2026-12-04)
- **Spieldateien (`.big` usw.) nie hochladen**, sie gehören EA. Jeder nutzt sein eigenes Steam-Spiel. (2026-12-04)
- Wissen in diesem Vault (GitHub `Gamertake1008/ZH-Engine-Vault`), Code nur im Engine-Repo.

## Grafik: DirectX 11
- **Mindestanforderung: Direct3D 11 Feature-Level 11_0, Windows 10/11.** Also NVIDIA ab GeForce GTX 400, AMD ab Radeon HD 5000, Intel ab HD Graphics 4000 (alles ab etwa 2010). Was nur darunter lief, ist unerreichbar und wird nach der Regel „Toter Code“ gelöscht. (2026-12-07, Nutzer: „Ja, festlegen“)
- **Echtes DirectX 11, kein Übersetzer, nirgends.** (2026-12-05, Nutzer ausdrücklich: „echtes DirectX 11, kein Übersetzer“, „keine Umwege, um schneller ans Ziel zu kommen“)
  - Der Spielcode spricht keine D3D8-Begriffe mehr, sondern neutrale Begriffe: normales Material in W3D-Begriffen, projizierte Schichten, benannte Effekte.
  - Jeder Effekt hat einen **von Hand geschriebenen** HLSL-Shader, beim Bauen kompiliert.
  - Das DX11-Backend kennt kein D3D8: keine Texturstufen, keine D3D8-Zustände, kein Shader-Übersetzer.
  - D3D8 lebt nur im alten DX8-Backend weiter, als Referenz für den Replay-Bildvergleich, und wird am Ende komplett gelöscht (auch D3DX8, Caps und Modusabfrage → DXGI).
  - Plan: [[Plan/DirectX11]].
- **Alles, was D3D8 nachbaut, ist nur Prüfwerkzeug** in der eigenen Bibliothek `core_render_check`, die nur `materialtest` linkt: Festfunktions-Nachbau (`FixedFunction.hlsl`, `ShaderBits`, `Lighting`, `TexCoords`, `FixedFunctionRenderer`) und Shader-Übersetzer (`LegacyShader`). (2026-12-05)
- **Unser DX11-Renderer wird ein Backend hinter der `Renderer`-Schnittstelle** (`WW3D2/Renderer.h`, ursprünglich von TheSuperHackers, „der Build linkt genau ein Backend“). Wir schreiben `D3D11Backend.cpp` und erweitern die Schnittstelle um die neutralen Begriffe, statt eine zweite daneben zu bauen. Namen und Aufbau bestimmen wir selbst. (2026-12-04)
- **Jeder Schritt bleibt pixelgleich** mit dem Original (Replay-Bildvergleich bzw. `materialtest` gegen echtes D3D8). Auch Eigenheiten des Originals werden übernommen. (2026-12-04)
- **Nur Zero Hour.** Das Basisspiel Generals kommt nicht auf DX11: Der Zero-Hour-Code bindet nichts aus `Generals/Code` ein, er braucht nur die **Daten** der Generals-Installation. `RTS_BUILD_GENERALS` ist aus (Engine `c08546631`). (2026-12-05)
- **Der WorldBuilder (Zero Hour) kommt auf DX11, aber erst nach dem Spiel.** Bis dahin muss er weiter bauen. (2026-12-05)
- **Kampagne vorerst zurückgestellt** (spielt kaum jemand). Das Ziel bleibt das ganze Spiel, die Kampagne kommt zuletzt. (2026-12-05)
- **Alpha-Test = eigene Shader-Variante, nicht Verzweigung.** Ein Pixel-Shader, der `discard` enthält, verliert das frühe Tiefen-Schreiben (Early-Z), auch wenn der `discard` nie ausgeführt wird. Darum baut fxc je Material-Pixel-Shader genau zwei Varianten (Alpha-Test an/aus, per Define). Alles andere (Nebel, Licht, Mapper …) bleibt Verzweigung über Konstanten. `[earlydepthstencil]` ist verboten: Es schreibt die Tiefe auch für verworfene Pixel. (2026-12-05)
- **Halber Pixel: Die Pixel-Lage des Originals gilt, an genau einer Stelle je Backend.** Der Renderer legt Pixelmitten wie D3D8 auf ganze Koordinaten (sonst wäre Schritt 7 „DX8 gegen DX11 pixelgleich“ unmöglich). Das DX11-Backend verschiebt dafür **alles** an **einer** Stelle um einen halben Pixel (Viewport bzw. Projektion; welche, entscheidet der `materialtest`-Vergleich). Im Spielcode stehen die `-0.5`-Ausrichtungen für Bildschirm-Rechtecke heute an ~15 Stellen (`render2d` mit `Set_Screen_UV_Bias`, `textdraw`, Vollbild-Rechtecke in `W3DShaderManager`, `W3DSmudge`, `W3DScene`, `W3DVolumetricShadow`); sie kommen beim Umbau dieser Dateien in **eine** gemeinsame Funktion (`Draw_Screen_Quad` bzw. ein Wert für `render2d`). Das Auslesen der Bildschirmkopie braucht keine eigene Korrektur (Texelmitten sind in D3D8 und D3D11 gleich). (2026-12-05)
- **Toter Code:** In DX11-Backend und HLSL wird Unerreichbares nicht nachgebaut. Im übrigen Code wird er gelöscht, wenn wir die Datei umbauen (Replay-geprüft wie jeder Umbau). (2026-12-05)
  - **Wasser:** Typ 1, Typ 2 (Meer, `wave.nvv/.nvp`, Bump-Texturen; von EA stillgelegt) und der nie gesetzte Shader `WaterReflection` sind gelöscht. **`WaterType` in der INI wirkt nicht mehr.** Eine Wasserspiegelung fürs Grafikmenü wird später unter DX11 neu gebaut. (2026-12-06, Engine `5e6c5ae08`)
  - **Shader-Manager:** Die Fassungen für Grafikkarten von 2002 (2-/8-Stufen-Gelände, DOT3-Schwarz-Weiß) sind gelöscht, obwohl sie per `-noshaders` oder `ChipsetType` erzwingbar waren. `-noshaders` gibt es nicht mehr, `ChipsetType` wirkt nicht mehr. (2026-12-06, Nutzer: „Löschen“, Engine `41b366252`)
  - **Kartenerkennung (`getChipset`):** Von der Tabelle von 2002 bleibt nur „NVIDIA = GeForce 4“, alle anderen Karten werden nach Fähigkeiten eingeordnet; jede Karte ab der Mindestanforderung bekommt dieselbe Antwort wie vorher. Der GeForce-2-Sonderfall bei den Videos ist gelöscht. (2026-12-07)
  - **Textur-Schatten (`SHADOW_PROJECTION`) bleiben für Mods**, obwohl kein Original-Objekt sie nutzt. Was eine Mod per INI auslösen kann, gilt als erreichbar. (2026-12-07, Nutzer: „Für Mods behalten“)
- **Abstürze des Originals werden repariert, nicht nachgebaut.** Pixelgleich gilt für alles, was das Original zeichnet; wo das Original über einen Puffer hinaus schreibt und abstürzt, zeichnen wir richtig. Erster Fall: Textur-Schatten auf zu viel Gelände werden in Kacheln gezeichnet statt über das Ende der Schattenpuffer zu schreiben ([[Plan/Szene-und-Schatten]], 4j). Nur Zeichnen, die Spiellogik bleibt unberührt. (2026-12-07, Nutzer: „Ja macht Sinn“)
- **Textur-Schatten werden repariert, nicht nachgebaut.** Das Original zeichnet sie nur durch Treiber-Zufall: Viewport 0×0 (Größe des Projektors noch 0), beim Auftragen das leere gemeinsame Renderziel statt der Kopie gebunden, Farbe hängt an einer fehlenden Diffusfarbe ([[Replays/Liste]], Punkt 7). NVIDIA zeigt nichts, AMD weiche Flecken. Wir bauen, was der Code wollte: Umriss in der richtigen Größe zeichnen, mit der eigenen Kopie projizieren, Farbe ausdrücklich festlegen; auf jeder Karte gleich. Gilt für beide Backends (Reparatur im Spielcode als eigener Schritt vor Weg 6, mit eigenen Prüfbildern); das AMD-Bild wird nicht nachgemessen. Nur Mods mit `SHADOW_PROJECTION` betroffen. (2026-12-07, Nutzer: „2 definitiv, es muss repariert werden“)

## Verworfene Wege (nicht wieder aufgreifen)
- **DirectX 9 als Zwischenschritt:** verworfen, direkt DirectX 11. (2026-12-04)
- **Arbeit von TheSuperHackers weiter per Merge übernehmen** (und dafür auf ihre offenen PRs warten): verworfen, eigene Engine. (2026-12-05)
- **D3D11 als Nachbau der D3D8-Schnittstelle („aus Leim geklebt“):** verworfen. (2026-12-04)
- **D3D8on11** (eigene D3D8-Schnittstellen auf DX11, `core_d3d8on11`): am 2026-12-05 trotz der Vorgabe gebaut, um Zeit zu sparen, am selben Abend wieder entfernt (Engine `6415fb415`). Es war ein Übersetzer. → Mahnendes Beispiel in [[CLAUDE]].
- **D3D8-Zustand oder D3D8-Shader zur Laufzeit übersetzen** (`FixedFunction`/`FixedFunctionRenderer`/`LegacyShader` als Andockstelle für den Wrapper): verworfen, nur Prüfwerkzeug. (2026-12-05)
- **Materialsystem als Nachbau der D3D8-Texturstufen** (`ShaderBits` → Stufen → `Material.hlsl`): am 2026-12-04 so gebaut und als „echtes DX11“ bezeichnet, am 2026-12-05 als versteckter Übersetzer erkannt. Jetzt Prüfwerkzeug; Ersatz ist [[Plan/Material-Shader]].
- **Contra als Basis:** verworfen. Die Inhalte gehören dem Contra-Team, ihre geänderte exe ist unbekannt. (2026-12-04)
