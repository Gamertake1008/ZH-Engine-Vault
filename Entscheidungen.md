# Entscheidungen

- 2026-12-04 — **Steam-Version** als Basis (kein Crack): saubere, unveränderte Originaldateien.
- 2026-12-04 — Projektwissen in diesem Vault; Code später in eigenem Ordner.
- 2026-12-04 — **Zielgruppe ist eine geschlossene Community (~250).** Folge: Wir müssen **nicht** mit der Original-exe (Retail 1.04) kompatibel bleiben. Alle spielen dieselbe eigene exe → Logik darf geändert/optimiert werden, solange sie deterministisch bleibt.

- 2026-12-04 — **Ohne Contra.** Basis ist **Vanilla Zero Hour** + eigene Engine. Contra dient nur als **Inspiration für Effekte** — Effekte werden selbst nachgebaut (eigene Partikel/FX-INIs, eigene Texturen), **keine Contra-Dateien kopieren**.
- 2026-12-04 — **Eigener Launcher** kommt (Prüfsummen gegen Mismatches, Updates für die Community).
- 2026-12-04 — **Online, wenn kostenlos und mit guter Verbindung machbar**; sonst LAN via Radmin/Hamachi.
- 2026-12-04 — Code-Basis: Klon von TheSuperHackers in `C:\Users\tanki\Desktop\ZH-Engine`. **Deren AI_POLICY verbietet KI-generierte Pull Requests** → wir arbeiten in unserem eigenen Fork und schicken ihnen **keine** PRs von Claude. Ihre Arbeit übernehmen wir per Merge von upstream.
  - Code liegt privat auf GitHub: `Gamertake1008/ZH-Engine` (Remote `origin`); TheSuperHackers = Remote `upstream`. Spieldateien (`.big`) **nie** hochladen — gehören EA, jeder nutzt sein eigenes Steam-Spiel.
- Vermutung Nutzer: am meisten Zeit fressen **KI und Pathfinding** → mit Tracy-Profiler bestätigen (Preset `win32-profile`).

- 2026-12-04 — **Grafik: direkt DirectX 11** (kein Zwischenschritt über DX9). Umsetzung: neuer D3D11-Renderer **parallel** zum alten D3D8-Weg, umschaltbar → das Spiel bleibt während des Umbaus spielbar, und jeder Teil kann direkt mit dem alten Bild verglichen werden. Erst wenn D3D11 alles kann, fliegt D3D8 raus → danach 64 Bit.

- 2026-12-04 — **Reihenfolge: erst Engine-Umbau (DirectX 11 + 64 Bit), DANACH Pathfinding.** Nutzer ausdrücklich. Pathfinding-Messung bleibt als Referenz in [[Ist-Stand/Messungen]]; Retail-Kompatibilität bleibt vorerst AN.

- 2026-12-04 — **DirectX 11 nativ und vollständig**, keine Übersetzungsschicht („nicht aus Leim geklebt“). Eigene Render-Schnittstelle + D3D11-Backend + HLSL-Materialsystem, alle Grafik-Subsysteme werden umgeschrieben, D3D8/D3DX8 fliegen komplett raus. Umbau auf eigenem Git-Zweig; heutige exe bleibt bis zur Abnahme spielbar. Plan: [[Plan/DirectX11]]. Ersetzt die frühere Idee „D3D11 parallel als D3D8-Nachbau“.

- 2026-12-04 — **Unser D3D11-Renderer wird das Backend hinter der `Renderer`-Schnittstelle von TheSuperHackers.** Sie bauen seit Okt. 2026 (Meilenstein „Rendering abstraction“, Autor bobtista) die statische Klasse `Renderer` (`WW3D2/Renderer.h`): Die Engine ruft nur noch `Renderer::…` auf, „der Build linkt genau ein Backend“, heute nur `Backend/DX8Backend.cpp`. Ein neues Backend haben sie **nicht** angekündigt. Folge: Wir schreiben `D3D11Backend.cpp`, das dieselben Funktionen mit RHI + `core_render` umsetzt. So bleiben ihre weiteren Umbauten (z. B. offene PRs zu Blend-State, Texturstufen-Transformationen, Füllmodus) per Merge übernehmbar, und wir bauen keine eigene zweite Schnittstelle daneben. Was noch direkt an `DX8Wrapper` vorbei geht (Wasser, Gelände, Schatten …), bauen wir selbst um.

- 2026-12-05 (abends) — **D3D8on11 ist überholt. Der Code soll nicht mehr in D3D8 denken; es wird ein echtes DX11-Spiel.** Der Nutzer will das ausdrücklich, damit das Spiel moderner wird. Die Entscheidung vom selben Nachmittag (D3D8-Schnittstellen auf DX11 nachbauen) wird zurückgenommen; sie war im Kern wieder die verworfene Übersetzungsschicht.
  - **Weg:**
    1. Neutrale, eigene Grafik-Begriffe ersetzen die D3D8-Typen und -Konstanten.
    2. Der Spielcode wird Datei für Datei darauf umgestellt. Das Spiel läuft dabei weiter auf DX8, und jede Runde wird per Replay-Vergleich auf Pixelgleichheit geprüft.
    3. Danach kommt ein natives DX11-Backend direkt auf RHI und `core_render`.
    4. DX8-exe und DX11-exe werden verglichen.
    5. Zum Schluss werden D3D8 und D3DX8 komplett gelöscht, auch die Caps- und Modusabfrage; die läuft dann über DXGI.
  - **Aufwand:** grob 1,5- bis 2-mal so viel wie mit D3D8on11. Gezählt am 2026-12-05: 2.074 `DX8Wrapper::`-Aufrufzeilen, 2.637 Zeilen mit D3D8-Typen in 49 Dateien.
  - **Erste Erfassung:**
    - Von den Wrapper-Aufrufen sind 865 `Set_DX8_Texture_Stage_State` und 496 `Set_DX8_Render_State`; dazu 66× `_Get_D3D_Device8`.
    - Größte Dateien: `W3DShaderManager.cpp` (532), `TerrainTex.cpp` (232), `W3DWater.cpp` (158), `W3DScene.cpp` (je ~93), Schatten (~60 je Datei).
    - Die meiste Arbeit steckt also in den Gelände- und Effekt-Shadern, die Texturstufen von Hand setzen. Die sollen eigene, benannte Materialien bzw. HLSL-Shader werden statt einzelner Schalter.
  - **Was bleibt:** RHI, Materialsystem, Textur-/Puffer-Klassen, DeviceResources, SurfaceOps, HLSL-Shader des Spiels und die Werkzeuge. Die D3D8on11-Bibliothek wird nicht weiter ausgebaut; ihre Messungen des D3D8-Verhaltens dienen als Prüf-Referenz.

## Überholt: Vorschlag „Engine und Inhalt trennen“ (durch „Ohne Contra“ entschieden)
- Die Engine-Arbeit ist **für beide Varianten gleich**. Die Inhaltsfrage (Vanilla oder Contra) muss nicht jetzt entschieden werden.
- **Etappe 1:** eigene Engine (Fork von TheSuperHackers) läuft mit **Vanilla Zero Hour** — rechtlich sauber, voll unter Kontrolle, gut zum Messen.
- **Etappe 2:** Contra X darauf lauffähig machen — erst nach Kontakt mit dem Contra-Team (Inhalte gehören ihnen; ihre exe-Änderungen müssen nachgebaut werden).
- Danach entscheiden: Contra-basiert (mit Erlaubnis) oder eigener Inhalt auf Vanilla-Basis.
- Gründe gegen „Contra sofort als neues Spiel“: Contra-Assets sind nicht unsere → Weitergabe an 250 Leute als eigenes Spiel ohne Erlaubnis nicht in Ordnung; geschlossene Contra-exe unbekannt; Contra-Updates müssten nachgezogen werden.
- Gründe gegen „nur Vanilla“: aller Zusatzinhalt müsste selbst gebaut werden — riesig.
- 2026-12-04 — **Nochmals bestätigt:** Jeder Mitspieler braucht unseren Launcher und unsere Dateien. Mit Original-Dateien spielt niemand mit, und das ist gewollt. Die Kompatibilität mit dem Original ist also **kein** Ziel. Der Build-Schalter `RETAIL_COMPATIBLE_GAME=OFF` wird nur deshalb erst später umgelegt, weil das Mess-Replay `messung1` für den DirectX-11-Pixelvergleich weiter laufen muss. Danach ist er frei, mit neuem Mess-Replay. Ziel neu: mehr als 8 Spieler (siehe [[Plan/Roadmap]], Etappe 6).

- 2026-12-05 (spät, vom Nutzer bestätigt) — **Kein Übersetzer, nirgends.** Der Nutzer will echtes DirectX 11. D3D8on11 ist ein Übersetzer und fliegt aus dem Code. Dasselbe gilt für zwei weitere Bausteine, die im Kern auch übersetzen:
  - `Render/FixedFunction` und `FixedFunctionRenderer` übersetzen rohen D3D8-Zustand (Render-States, Texturstufen) in DX11.
  - `Render/LegacyShader` übersetzt D3D8-Shader-Bytecode (`.pso`/`.vso`) beim Laden in HLSL.
  - **Beide werden nur noch Prüfwerkzeuge.** Sie zeigen, wie das alte Bild genau aussah, damit unsere eigenen Shader dasselbe Ergebnis liefern. Ins Spiel bzw. ins DX11-Backend kommen sie **nicht**.
  - **So sieht echtes DX11 aus:**
    - Der Spielcode spricht keine D3D8-Begriffe mehr, sondern benannte Effekte mit Parametern.
    - Jeder Effekt hat einen **von Hand geschriebenen** HLSL-Shader. Er wird beim Bauen kompiliert und mit Konstantenpuffern und Zustandsobjekten genutzt.
    - Das DX11-Backend kennt kein D3D8: keine Texturstufen-Schalter, keine D3D8-Zustände, keinen Shader-Übersetzer.
    - D3D8 lebt nur im alten DX8-Backend weiter, als Vergleich für den Replay-Bildvergleich, und wird am Ende gelöscht.
  - **Was bleibt:** RHI, D3D11-Gerät, Textur- und Puffer-Klassen, DeviceResources, SurfaceOps, die Bildvergleichs-Werkzeuge und die Messungen des D3D8-Verhaltens.

## 2026-12-05 (spät, vom Nutzer entschieden) — Nur Zero Hour, Editoren später
- **Das Basisspiel Generals kommt nicht auf DX11.** Der Nutzer wollte es nur, falls Zero Hour es zwingend braucht. Geprüft: Der Zero-Hour-Code (`GeneralsMD`) bindet nichts aus `Generals/Code` ein, beide bauen nur auf `Core` auf. Zero Hour braucht nur die **Daten** der Generals-Installation, nicht dessen Code.
- Umsetzung (Engine `c08546631`): `RTS_BUILD_GENERALS` ist jetzt standardmäßig aus; `count-d3d-terms.py` zählt `Generals/Code` nicht mehr. Build grün, ctest `rhi` 13/13, Replay-Vergleich MATCH (7 Frames).
- **Der WorldBuilder (Zero Hour, `GeneralsMD/Code/Tools/WorldBuilder`) muss auf DX11, aber erst später** (nach dem Spiel). Er bleibt bis dahin in der Zähler-Gruppe „Editoren“ (38 Zeilen in 3 Dateien) und muss weiter bauen.

## 2026-12-05 (spät) — Auch `Material.hlsl` ist ein D3D8-Nachbau → wird Prüfwerkzeug
- **Befund** (beim Auslagern der Prüf-Übersetzer, Dateien ganz gelesen): Das bisherige Materialsystem in `core_render` arbeitet im **Modell von D3D8**, nicht in W3D-Begriffen:
  - `ShaderBits.cpp` übersetzt `ShaderClass` erst in D3D8-Texturstufen (`D3DTEXTUREOP`, `D3DTA_*`), genau wie `ShaderClass::Apply`.
  - `Material.hlsl` wertet diese Stufen dann allgemein aus (26 D3D8-Operationen, Argument-Auswahl, `D3DCMPFUNC`), also ein Fixed-Function-Nachbau.
  - `Lighting.h` = `D3DLIGHT8`/`D3DMATERIAL8`-Werte, `TexCoords.h` = `D3DTSS_TEXCOORDINDEX`/`TEXTURETRANSFORMFLAGS`/`D3DTS_TEXTUREn`.
  - Das ist pixelgleich und sauber gebaut, aber es ist **ein Übersetzer**: D3D8 lebt zur Laufzeit in DX11 weiter. Die frühere Aussage „`Material.hlsl` bleibt, ist kein Übersetzer“ (Entwurf vom selben Abend) war **falsch** und ist hiermit überholt.
- **Entscheidung** (folgt aus der Vorgabe des Nutzers „echtes DX11, kein Übersetzer, keine Umwege“):
  1. Alles, was D3D8 nachbaut, wird **Prüfwerkzeug** in einer eigenen Bibliothek `core_render_check`: `FixedFunction`, `FixedFunctionRenderer`, `LegacyShader`, der Laufzeit-HLSL-Compiler, `ShaderBits`, `Lighting`, `TexCoords` und der bisherige `Material.hlsl` (umbenannt in `FixedFunction.hlsl`). Die Laufzeit (`core_render`) linkt sie nicht.
  2. In `core_render` bleiben nur die Teile ohne D3D8-Modell: Texturen, Puffer, `DeviceResources`, `SurfaceOps`, Textur- und Vertexformate.
  3. **Neuer Material-Shader in W3D-Begriffen**: Er bekommt `ShaderClass` (Verlauf, Detailfarbe, Detail-Alpha, Alpha-Test, Nebel), `VertexMaterialClass`, `LightClass` und die Textur-Mapper direkt und rechnet deren Formeln aus. Es gibt keine D3D8-Stufen dazwischen. Die Rechnung muss trotzdem pixelgleich sein (Eigenheiten wie Quelle 3 = DESTCOLOR bleiben); geprüft gegen echtes D3D8 mit `materialtest`.
