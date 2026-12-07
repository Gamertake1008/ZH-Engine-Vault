# Effekte: was die Grafik-Sonderwege wirklich tun

Teil von [[Plan/DirectX11]]. Hier steht, was die großen D3D8-Nutzer im Spielcode **inhaltlich** machen. Daraus werden die neutralen Begriffe für echtes DX11 abgeleitet: **kein Übersetzer**, handgeschriebene HLSL-Shader ([[Entscheidungen]], 2026-12-05).

Stand: 2026-12-07. Gelesen: `W3DShaderManager.cpp` (vollständig, 3.712 Zeilen) samt seinen Aufrufern, `TerrainTex.cpp` (vollständig, 984 Zeilen). **Umgebaut:** `W3DWater.cpp` (Wasser, erster Effekt), die Schichten auf Materialien im Shader-Manager (4b, samt Uferwellen in `W3DWaterTracks.cpp`), Gelände, Straßen, flaches Gelände, `TerrainTex` (4c), die Bildschirmfilter (4d).

## W3DShaderManager.cpp

### Aufbau
- Zwei Arten von Bausteinen:
  - **Shader** (`W3DShaderInterface`, Liste `MasterShaderList`): `set(pass)` / `reset()`. Der Aufrufer bindet eigene Puffer, ruft `setShader(typ, pass)` und zeichnet selbst. Texturen gibt er vorher mit `W3DShaderManager::setTexture(i, tex)` mit.
  - **Bildschirmfilter** (`W3DFilterInterface`, `MasterFilterList`): `preRender` (Umleiten in die Bildschirmkopie), `postRender` (Vollbild-Quad mit der Kopie zeichnen), `setup`.
- **Je Shader gibt es nur noch die Pixel-Shader-Fassung** (Weg 4a, siehe unten). Früher gab es Fassungen je Grafikkarten-Generation (2 Stufen, 8 Stufen für alte NVIDIA, Schwarz-Weiß über DOT3); auf heutigen PCs liefen sie nie, nur per `-noshaders` oder `ChipsetType` in der INI. Gelöscht (Entscheidung des Nutzers 2026-12-06).
  - Ausnahme, weil lebendig: **`RoadShader2Stage`** zeichnet Straßen mit keiner oder einer Schicht (Grundtextur, nur Wolken, nur Lichtkarte); nur mit beiden Schichten zeichnet `roadnoise2.pso`.
  - `getChipset()` ordnet die Karte ein (Ergebnis für die Detailstufen-Empfehlung in `GameLOD`, `m_videoType` aus `GameLOD.ini`, und als Bedingung „ab Pixel-Shader 1.1“ für Gelände, Straßen, Filter, Bäume). Seit 4e: NVIDIA = `DC_GEFORCE4` (11), sonst nach Fähigkeiten über `Renderer::Get_Pixel_Shader_Version`/`Get_Max_Simultaneous_Textures`. D3D8 meldet auf heutigen Karten Pixel-Shader 1.4 und 8 Texturen, also `DC_GENERIC_PIXEL_SHADER_1_4` (12, gemessen auf der AMD-Karte). Ein DX11-Backend muss genau das antworten.

### Die Bausteine im Einzelnen
**Projizierte Schichten** (das Wichtigste). Genaue D3DX-Reihenfolgen der Matrizen (müssen bitgleich bleiben, siehe Wasser):
- Nebel des Krieges (alle Stellen): invers · T(Ursprung) · S.
- Wolken (`updateNoise1`): invers · S · T(Wolken-Versatz).
- Lichtkarte (`updateNoise2`): invers · S, **ohne** Verschiebung (eine Verschiebung um 0 dazuzunehmen könnte −0 zu +0 machen).
- Maske: invers · T(−Mitte) · S · T(0,5); wenn die Breite 0 ist: invers · T(−Mitte) · S(0, 0) ohne die letzte Verschiebung.

 Eine Textur wird von oben über die Welt gelegt: Die Texturkoordinate entsteht aus der Weltposition (D3D8: Kameraraum-Position × inverse View-Matrix × Skalierung/Verschiebung, `CAMERASPACEPOSITION` + `COUNT2`). Sie werden auf **beliebige Stufen** gelegt, über ein normales W3D-Material:
| Schicht | Matrix (Welt → UV) | Filter/Adresse | Verknüpfung | genutzt von |
|---|---|---|---|---|
| **Wolken** (`ST_CLOUD_TEXTURE`, `updateNoise1`) | Skalierung 1/(63·MAP_XY_FACTOR/2), Verschiebung `m_xOffset/m_yOffset` (wandert mit der Logik-Zeit, `updateCloud`) | linear, Wrap | Farbe und Alpha × Textur | Brücken (Stufe 1), Gelände, Straßen |
| **Lichtkarte / Rauschen** (`updateNoise2`) | gleiche Skalierung, keine Verschiebung | MIN Punkt / MAG linear, Wrap | Farbe × Textur | Gelände, Straßen |
| **Nebel des Krieges** (`ST_SHROUD_TEXTURE`, `setShroudTex`) | Ursprung der Karte + 1 Zelle, 1 Texel je Zelle | Clamp | Farbe × Textur; als eigener Durchgang mit Multiplikativ-Blending und `ZFUNC EQUAL` | Gelände, Wasser (Stufe 3, über `RenderProjectedLayer`), Uferwellen, Brücken, Objekte (`W3DShroudMaterialPassClass`), Bäume (`setShroudTex(1)`) |
| **Maske** (`ST_MASK_TEXTURE`) | um die Bildschirmmitte auf dem Gelände, Größe wächst mit dem Überblenden | — | ersetzt Farbe | Überblend-Effekt (`W3DMaskMaterialPassClass`) |

**Gelände** (`ST_TERRAIN_BASE`, `_NOISE1`, `_NOISE2`, `_NOISE12`): zwei Texturen aus dem Atlas mit eigenen UV-Sätzen, gemischt nach Vertex-Alpha, × Vertexfarbe (Licht), dazu optional Wolken und Lichtkarte. Pixel-Shader `terrain.pso`, `terrainnoise.pso`, `terrainnoise2.pso`. Filter je nach `m_bilinearTerrainTex` / `m_trilinearTerrainTex`, Clamp.

**Flaches Gelände** (`ST_FLAT_TERRAIN_*`, `FlatHeightMap`/`W3DTerrainBackground`): eine Textur je Kachel (UV-Satz 0), Nebel des Krieges als Schicht statt eigenem Durchgang, dazu Wolken und Lichtkarte; Farbe = Kachel × Nebel × Vertexfarbe × Wolken × Lichtkarte, nicht geblendet. Seit 4c3 Effekt `Begin_Flat_Terrain` mit vier Pixel-Shadern je nach Anzahl der Schichten.

**Straßen** (`ST_ROAD_*`): Straßentextur × Vertexfarbe, Alpha-Blending, kein Tiefe-Schreiben, kein Licht, dazu Wolken und Lichtkarte (`roadnoise2.pso`, die Fassung mit einer Schicht läuft über die 2-Stufen-Fassung).

**Bildschirmfilter** (alle: Vollbild-Quad der Bildschirmkopie, Tiefe aus):
- `ScreenDefaultFilter`: nur Kopie zeichnen. Seit einem TSH-Fix aus (`preRender` liefert `FALSE`).
- `ScreenBWFilter`: Schwarz-Weiß mit `monochrome.pso`: Luminanz (0,3/0,59/0,11), Tönung (weiß/rot/grün), Überblendwert.
- `ScreenCrossFadeFilter`: altes Bild und neues Bild über eine Maskentextur (`exmask_g.tga`, Kreis wächst) überblenden.
- `ScreenMotionBlurFilter`: Zoom-Unschärfe: das Bild wird bis zu 30-mal leicht vergrößert mit wenig Alpha übereinander gezeichnet (additiv oder Alpha), auch als Schwenk-Unschärfe.
- `startRenderToTexture`: bei weichem Wasserrand wird vorher das Ziel-Alpha auf `m_minWaterOpacity` gelöscht (oder nur der Alpha-Kanal per Vollbild-Quad).

### Umbau (Weg Schritt 4), Reihenfolge
Jeder Teil einzeln, je pixelgleich (beide Mess-Replays) und mit Zeichenzustands-Vergleich, je ein Commit.
- **4a ✅ Alte Fassungen gelöscht** (Engine `41b366252`, pixelgleich, Zeichenzustände gleich): 2-/8-Stufen-Gelände, 2-Stufen-Flachgelände, Schwarz-Weiß-DOT3, der unbenutzte `FlatShroudTextureShader` (`ST_FLAT_SHROUD_TEXTURE`, kein Aufrufer), der Zweig von `RoadShader2Stage` für beide Schichten, `-noshaders`, die `ChipsetType`-Übersteuerung (wird noch gelesen, wirkt nicht). Wolkenbewegung und Schicht-Matrizen stehen in `TerrainNoiseLayers`.
- **4b ✅ Projizierte Schichten auf normalen Materialien** (Engine `3885df6e8`, pixelgleich, Zeichenzustände gleich): `ShroudTextureShader`, `MaskTextureShader`, `CloudTextureShader` und `setShroudTex` sind nur noch D3D-freie Vermittler. Sie bauen eine `RenderProjectedLayer` und rufen den Renderer, die Buchführung des Shader-Managers (`m_currentShader`, das Überspringen bei gleichem Shader/Durchgang, `noteShroudSetByEffect`) bleibt dadurch genau gleich. Neue Aufrufe (Beschreibung in `rendereffect.h`):
  - `Begin_Shroud_Pass` / `End_Shroud(0)`: Nebel als eigener Durchgang (Objekte, Gelände, Brücken), Bildschirmfarbe × Nebel, Tiefe gleich, unbeleuchtet. Debug mit Nebel des Krieges an: Alpha-Blending statt Multiplizieren.
  - `Set_Shroud_Layer(stufe)` / `End_Shroud(stufe)`: Uferwellen, Farbe und Alpha × Nebel. Die Zustände, die die Uferwellen danach selbst setzten (Verknüpfung, `ZFUNC LESSEQUAL`), gehören jetzt dazu; das `ZFUNC EQUAL` vor dem Zurückstellen war wirkungslos (sofort überschrieben) und ist weg.
  - `Set_Shroud_Colour_Layer`: Bäume, Farbe × Nebel, Alpha bleibt; wird nie zurückgestellt (der Baum-Code macht danach `Invalidate`).
  - `Set_Cloud_Layer` / `End_Cloud_Layer`: Wolken auf Brücken, linear, Wrap.
  - `Begin_Mask_Pass` / `End_Mask_Pass`: Überblend-Maske, Farbe = Maske, deckend, unbeleuchtet. Der ungenutzte `radius` ist gelöscht.
  - `RenderProjectedLayer` sagt mit `use_origin`/`use_offset`, welche Verschiebungen das Spiel multipliziert hat; `Set_Projected_Layer_Transform` rechnet immer invers · [T(Ursprung)] · S · [T(Versatz)]. Damit sind alle Reihenfolgen oben abgedeckt, auch Lichtkarte (keine) und Maske (beide bzw. nur Ursprung).
  - Abgedeckt laut Prüfzähler (nicht eingecheckt), messung1 / messung-wasser: Nebel-Durchgang 20.990 / 59.940, Uferwellen-Nebel 0 / 4.800, Baum-Nebel 4.990 / 4.546, Wolken auf Brücken 9.000 / 4.800, Maske 0 / 0.
  - Den Masken-Durchgang prüft deshalb `filter-test.patch` mit Überblenden (`ZH_TEST_FILTER=3`, `ZH_TEST_FILTER_MODE=4`, Kantenglättung 0, eigener Cache-Ordner): pixelgleich, die Maske ist im Bild deutlich zu sehen. Der Sonderfall Breite 0 (Überblenden ganz fertig) war dabei nicht sicher getroffen.
- **4c Gelände, flaches Gelände, Straßen** als Effekte, in vier Teilen, je einzeln geprüft. Muster wie 4b: die `W3DShaderInterface`-Klassen bleiben als D3D-freie Vermittler (die Buchführung `m_currentShader` entscheidet über die Fassung und muss gleich bleiben), alles D3D wandert als `Begin_<Effekt>`/`End_<Effekt>` ins DX8-Backend, weil der Aufrufer zwischen Anfang und Ende selbst zeichnet (Kacheln, Straßentypen). Die Pixel-Shader kommen als Token aus den `.nvp`-Quellen im Repo (`assemble-shaders.py`, tokengleich mit den ausgelieferten `.pso`) ins Backend, statt zur Laufzeit aus `ShadersZH.big` geladen zu werden.
  - **4c1 ✅ Gelände** (Engine `c9067e663`, pixelgleich, Zeichenzustände gleich): `RenderTerrainDesc` (Atlas für UV-Satz 0/1, Filter Punkt/bilinear/trilinear, Wolken und Lichtkarte als Schichten mit eigenem Schalter) + `Renderer::Begin_Terrain`/`End_Terrain`. `TerrainShaderPixelShader` baut nur noch die Beschreibung (Lichtkarte über `TerrainNoiseLayers::getLightMapLayer`: ohne Ursprung, ohne Versatz). t0/t1 Clamp, ohne trilinear Mip-Filter t0 Punkt und t1 linear (Eigenheit, bleibt); bei nur einer Schicht liegt sie auf t2. Die drei Pixel-Shader stehen als Token in `DX8Effects.cpp` (`Terrain`, `TerrainNoise1`, `TerrainNoise2`), werden beim ersten Gebrauch angelegt und mit den Geräte-Ressourcen freigegeben; `assemble-shaders.py` prüft bei jedem Lauf, dass sie wortgleich mit `terrain*.nvp` bleiben.
    - Die Mess-Replays nutzen nur Wolken + Lichtkarte, trilinear. Die übrigen Zweige prüft `terrain-test.patch` (`ZH_TEST_TERRAIN` = 4 Ziffern Wolken/Lichtkarte/bilinear/trilinear): `0000` (ohne Schicht, Punkt), `1010` (nur Wolken, bilinear), `0101` (nur Lichtkarte auf t2, trilinear), je pixelgleich; die drei Fälle geben sichtbar verschiedene Bilder.
    - Im Zeichenzustands-Protokoll heißt der Shader jetzt `TerrainNoise2` statt `shaders	errainnoise2.pso`; sonst Zeile für Zeile gleich.
  - **4c2 ✅ Straßen** (Engine `44bff972a`, pixelgleich, Zeichenzustände gleich bis auf den Ladebalken): `RenderRoadDesc` (Textur, trilinear, Wolken und Lichtkarte mit Schalter) + `Renderer::Begin_Road`/`End_Road`, für `W3DRoadBuffer` und die Drei-Wege-Kacheln in `HeightMap::renderExtraBlendTiles` (Alpha-Gelände-Textur auf Stufe 0). Aus `RoadShaderPixelShader` und `RoadShader2Stage` wurde ein Vermittler `RoadShader`, angemeldet wie vorher (beide Schichten nur mit Pixel-Shader 1.1). Das DX8-Backend spielt beide alten Wege nach: mit beiden Schichten Pixel-Shader `RoadNoise2` (Token, gegen `roadnoise2.nvp` geprüft), sonst Texturstufen; `End_Road` merkt sich, welcher Weg lief. Die Straßentextur und die Schicht-Texturen gehen über `Set_Texture` (eigene Filter beim Anwenden), nicht `Bind_Texture`. Ohne Schicht / nur Wolken / nur Lichtkarte über den Gelände-Test geprüft (`0000`, `1010`, `0101`).
  - **4c3 ✅ Flaches Gelände** (Engine `0edb66a95`, pixelgleich, Zeichenzustände gleich): `RenderFlatTerrainDesc` (Filter, Nebel, Wolken, Lichtkarte je mit Schalter) + `Renderer::Begin_Flat_Terrain`, beendet mit `End_Terrain` (das Zurückstellen war schon im Original gleich). `FlatTerrainShaderPixelShader` baut nur noch die Beschreibung (Nebel über `W3DShroud::getProjectedLayer`). Die Kachel liegt auf Stufe 1, die Schichten der Reihe nach auf 0, 2, 3; der Pixel-Shader richtet sich nach der Zahl der Schichten (`FlatTerrain0`, `FlatTerrain`, `FlatTerrainNoise1`, `FlatTerrainNoise2`, Token gegen `fterrain*.nvp` geprüft). Eigenheiten bleiben: die Wolkentextur wird vorher auf Stufe 0 und 1 gesetzt, die Lichtkarte am Ende noch einmal auf die Stufe nach der letzten Schicht gebunden. Die D3DX-Matrizen `updateNoise1/2` sind gelöscht.
    - Läuft im Spiel nur über WorldBuilder oder eine Mod-INI (`GameData.ini` hat `TerrainLOD = DISABLE`, das Spiel schaltet nie um; `ShroudOn` ist ebenfalls INI-Einstellung). Deshalb erzwingt `terrain-test.patch` es mit `ZH_TEST_FLAT=3` (und `ZH_TEST_NOSHROUD=1` = ohne Nebel). Geprüft mit Nebel `1101`, `0000`, `1010`, `0101` und ohne Nebel `0000`, `1010`, `0101`, `1101`: alle pixelgleich, die 8 Fälle geben in jedem Bild 8 verschiedene Bilder.
  - **4c4 ✅ `TerrainTex`** (Engine `bddba6f8e`, pixelgleich, Zeichenzustände gleich): alle `Apply`-Überschreibungen der Gelände-Texturen sind weg, `TerrainTex.cpp` erzeugt nur noch Texturinhalte. Was davon lebte, steht jetzt im DX8-Backend (Einzelheiten unten bei TerrainTex.cpp). Prüfzähler vorher (nicht eingecheckt), messung1 / messung-wasser: Alpha-Gelände `Apply` Stufe 0 9.000 / 4.800 = Straßen-Effekt mit Atlas 9.000 / 4.800, Stufe 1 0 / 0; Brandflecken `Apply` 4.188 / 0 = Zeichnungen 4.188 / 0; `m_multiPassTerrain` an (GameData.ini).
    - Geprüft über `terrain-test.patch` (Gelände `0000`, `1010`, `0101`; mit `ZH_TEST_NOMULTIPASS=1` `1101`, `1010`; flach `S1101`, `N0000`, flach ohne Mehrfach-Durchgang `S1101`): alle pixelgleich.
- **4d ✅ Bildschirmfilter** (Engine `7bac79b08`, pixelgleich, Zeichenzustände gleich): Schwarz-Weiß, Überblenden, Zoom-Unschärfe, das Alpha-Füllen in `startRenderToTexture` und die Stufe-0-Zustände von `endRenderToTexture` sind Renderer-Aufrufe. Beschreibung in `rendereffect.h`:
  - `RenderScreenQuad` (Rechteck der Ansicht in Pixeln, uv links/oben/rechts/unten, Vertexfarbe). Der Spielcode baut es an einer Stelle: `getViewQuad(farbe)` in `W3DShaderManager.cpp` (aus `TheTacticalView` und `TheDisplay`, Ausdrücke wie vorher). Den halben Pixel und die Eckreihenfolge setzt das DX8-Backend.
  - `Renderer::Draw_Monochrome(RenderMonochromeDesc)`: Kopie, Rechteck, Tönung (weiß/rot/grün), Überblendwert. Der Pixel-Shader steht als Token `monochromeShader` (Name „Monochrome“) in `DX8Effects.cpp`, wird beim ersten Gebrauch angelegt und mit den Geräte-Ressourcen freigegeben; `assemble-shaders.py` prüft ihn gegen `monochrome.nvp`. Das Weiterzählen des Überblendens ist `ScreenBWFilter::updateFade()` (läuft vor dem Zeichnen, schaltet am Ende des Ausblendens den Filter ab).
  - `Renderer::Draw_Cross_Fade(RenderCrossFadeDesc)`: Kopie, Maske (`exmask_g.tga` beim Kreis, sonst keine), uv der Maske (0,5 ± Radius).
  - `Renderer::Draw_Motion_Blur(RenderMotionBlurDesc)`: die Kopie, dann bis zu 30 Schichten mit fertigen uv und einer Farbe. Die ganze Logik (Mittelpunkt, `m_maxCount`, `lookAt`, uv-Skalierung) bleibt im Spielcode und läuft vor dem Renderer-Aufruf; die uv-Rechnung ist ausdrucksgleich (beim Schwenken `(factor+.006)` als double).
  - `Renderer::Fill_Screen_Alpha(RenderScreenQuad)`: nur das Alpha des Rechtecks (weicher Wasserrand bei Zoom-Unschärfe und Überblenden). `drawViewport` ist gelöscht.
  - `Stop_Rendering_To_Screen_Copy` setzt im DX8-Backend Stufe 0 für die Kopie (Clamp, linear, ohne Mip), wie vorher `endRenderToTexture`.
  - Gelöscht: `set`/`reset` aus `W3DFilterInterface` und allen Filtern, `shutdown` von Schwarz-Weiß und Zoom-Unschärfe, `postRender` des `ScreenDefaultFilter` (tot, sein `preRender` liefert FALSE; die Anmeldung bleibt, weil `W3DView` beim Zurücksetzen `setViewFilter(FT_VIEW_DEFAULT)` aufruft), `LoadAndCreateD3DShader` für `monochrome.pso` (die Bedingung Chipsatz ≥ PS 1.1 bleibt). In `W3DShaderManager.cpp` stehen nur noch `getChipset` und `LoadAndCreateD3DShader` (4e) mit D3D-Begriffen.
  - **Fund: negativer Filtermodus.** Die Skript-Aktion `CAMERA_MOTION_BLUR_FOLLOW` setzt den Modus auf `FM_VIEW_MB_PAN_ALPHA` + Kartenparameter; ein negativer Parameter gibt einen negativen Modus. Dann brechen Schwarz-Weiß und Überblenden vor dem Zeichnen ab (bleibt so: `mode <= FM_NULL_MODE` im Spielcode), die Zoom-Unschärfe zeichnet aber ohne jede Einrichtung mit den Zuständen des Zeichenaufrufs davor. Das hält `RenderMotionBlurDesc::no_setup` fest; ein Renderer, der je Zeichnung alles setzt, richtet trotzdem ein.
  - Eigenheiten, die bleiben: Überblenden nutzt den Filter, den der Zeichenaufruf davor auf Stufe 0 ließ. `Fill_Screen_Alpha` setzt Shader und Material, wendet sie aber nicht an (zeichnet mit den alten Zuständen). Danach schreibt die Farbe ohne Alpha. `startRenderToTexture` fragt `m_currentFilter` ab, das erst nach `preRender` gesetzt wird (also der Filter des Bilds davor).
  - **Prüfung:** beide Mess-Replays pixelgleich (7 + 8 Bilder), Zeichenzustände gleich (eine zweite Aufnahme derselben exe gab genau die Zählungen von 4c4). `filter-test.patch` mit 20 Fällen, alle pixelgleich: Schwarz-Weiß Modus 1/2/3, Überblenden 4 (Kreis) und 5 (Bildschirm-Maske), Zoom-Unschärfe 6–12 und 14 (Schwenk), je Filter Modus −1 (negativ), Überblenden 4/5 und Zoom-Unschärfe 6/11 ohne weichen Wasserrand (`ZH_TEST_NOSOFTWATER=1`). Je Aufnahme-Frame 11–13 verschiedene Bilder, jeder Filter wirkt sichtbar. Zeichenzustände unter Filtern (Schwarz-Weiß rot, Überblenden Kreis, Zoom-Unschärfe additiv, negativ, Schwenk): je dieselben Kombinationen, Überblenden auch zählgleich. Bei der Schwenk-Unschärfe schwanken die Zählungen über viele Arten (± rund 280 Zeichnungen); Basis gegen Basis schwankt genauso, der Umbau liegt dazwischen.
  - D3D-Zeilen außerhalb des Backends: 789 → 717.
- **4e ✅ Kartenerkennung** (Engine `1e9d04085` und `25c33f4fd`, pixelgleich, Zeichenzustände gleich, `chip=12` vorher wie nachher):
  - `getChipset` fragt den Renderer statt der D3D8-Caps. `W3DShaderManager.cpp` bindet kein `dx8wrapper.h`/`dx8caps.h` mehr ein und hat keine D3D-Zeile mehr.
  - Nach der Mindestanforderung (Feature-Level 11_0, [[Entscheidungen]]) ist von der Tabelle von 2002 nur „NVIDIA = GeForce 4“ übrig (alle NVIDIA-Karten ab GTX 400 haben Geräte-IDs ab 0x06C0, die Tabelle gab ab 0x250 GeForce 4). Voodoo, TNT, GeForce 2/3 und alte Radeons sind gelöscht, ebenso der GeForce-2-Sonderfall bei den Videos (`W3DDisplay`), der leere Kartentest in `ScreenDefaultFilter::init` und Hersteller/Treiberversion (nur auskommentiert gelesen).
  - Gelöscht, weil nie aufgerufen: `getGPUPerformanceIndex`, `GetCPUBenchTime`.
  - `LoadAndCreateD3DShader` bleibt nur für die Bäume (`Trees.vso`/`.pso`) bis zu deren Umbau.
  - **NVIDIA-Weg (`chip=11`) geprüft** (2026-12-07, Kollege, GeForce RTX 3060): exe von `ecc8df446` mit `filter-test.patch`, `lights-out.rep` mit den sieben Vergleichs-Frames ([[Replays/Liste]]): `chip=11`, alle sieben Bilder pixelgleich (`imagediff --tolerance 0 --max-bad-percent 0`) mit der exe `bddba6f8e` von vor 4e.
- **Weiter:** `W3DScene` und Schatten, 4f–4j in [[Plan/Szene-und-Schatten]].

### Folgen für die neutralen Begriffe
1. **Projizierte Schicht ist ein eigener Begriff.** Die einzelnen „Shader“ Wolken, Nebel des Krieges, Lichtkarte und Maske sind keine eigenständigen Effekte, sondern Zusätze zu einem Material. Neutral: Schicht = Textur + Matrix Welt→UV + Verknüpfung + Filter/Adresse. Die Matrix wird **in Weltkoordinaten** angegeben; das DX8-Backend rechnet selbst die inverse View-Matrix davor (genau wie heute, damit das Bild gleich bleibt), das DX11-Backend nimmt die Weltposition direkt im Vertex-Shader.
2. **Gelände, flaches Gelände und Straßen** sind echte Effekte: eigene Texturmischung, mit 0–3 Schichten. In DX11 je ein HLSL-Shader mit Schalter für die Schichten.
3. **Bildschirmfilter** sind Vollbild-Durchgänge auf der Bildschirmkopie: Kopie, Schwarz-Weiß (Tönung, Stärke), Überblenden (Maske, Radius), Zoom-Unschärfe (Mittelpunkt, Faktor, Alpha, additiv).
4. **Die Fassungen für alte Karten sind gelöscht** (4a). Unter DX11 gibt es je Effekt genau eine Fassung.
5. **Vollbild-Quads** werden in jedem Filter von Hand gebaut (`D3DXVECTOR4`, `RenderVertex_XYZRHW`, −0,5 Pixel). Neutral: `Draw_Screen_Quad` mit Bildschirm-Rechteck und UV-Rechteck; der halbe Pixel gehört ins DX8-Backend.
6. Alle Sonderzustände, die heute per `Set_DX8_Render_State` gesetzt werden (Tiefe aus, `ZFUNC EQUAL`, Farbmaske nur Alpha, Blending), sind Teil des jeweiligen Effekts bzw. von `RenderStateDesc`.

## TerrainTex.cpp

### Was drin ist
Texturklassen des Geländes. Seit 4c4 nur noch:
1. **Texturinhalt erzeugen**: `TerrainTextureClass::update/updateFlat` schreibt die Kacheln in einen A1R5G5B5-Atlas mit 4 Pixel Rand gegen Nähte, `AlphaEdgeTextureClass::update` die Übergangskanten (A8R8G8B8, Alpha aus Schwarz/Weiß der Vorlage). Läuft schon über `SurfaceClass` und `Generate_Mip_Levels_From_Top`, kein D3D mehr.
2. Früher stellten die Texturen beim Anwenden (`TextureClass::Apply` überschrieben) heimlich Mischung und Blending ein. Das ist jetzt Sache der Effekte (Straße, Brandflecken) bzw. von `Reset_Terrain_Stages`, siehe unten.

### Stand nach 4c4
- **Tot und gelöscht:** die `Apply`-Überschreibungen von `TerrainTextureClass`, `LightMapTerrainTextureClass`, `AlphaEdgeTextureClass`, `CloudMapTerrainTextureClass` (alles `#if 0`, riefen nur `TextureClass::Apply`), die Wolkenbewegung nach `GetTickCount` darin, `AlphaEdgeTextureClass::update256` (nie gerufen), der Stufe-1-Weg von `AlphaTerrainTextureClass::Apply` samt 8-Stufen-NVIDIA-Trick (der Atlas liegt nur über den Straßen-Effekt auf Stufe 0, gemessen).
- **Alpha-Gelände-Textur** (`AlphaTerrainTextureClass`, Atlas der Drei-Wege-Kacheln in `HeightMap::renderExtraBlendTiles`): bleibt als eigene Klasse ohne `Apply`, nur als Kennzeichen. Der Straßen-Vermittler setzt `RenderRoadDesc::terrain_tiles` (`dynamic_cast`, genau die Fälle, in denen früher ihr `Apply` lief) und `filter`; `Begin_Road` stellt dann nach dem Anwenden der Textur ein, was ihr `Apply` auf Stufe 0 einstellte (Gelände-Filter, Clamp, Textur × Vertexfarbe, UV-Satz 1, Alpha-Blending, Stufe 1 aus). Die Straße überschreibt das meiste danach; übrig bleiben Filter und Clamp auf Stufe 0. Die Reihenfolge gegenüber dem Material-Anwenden ist egal, weil die Straße UV-Satz und Verknüpfung danach selbst setzt.
- **Brandflecken** (`W3DScorch`): `Renderer::Begin_Scorches` (`RenderScorchDesc`: Textur, Gelände-Filter) setzt W3Ds Alpha-Shader und die Textur, wendet an und stellt ein, was `ScorchTextureClass::Apply` setzte (Filter, Clamp, Textur × Vertexfarbe, Alpha aus Textur, Alpha-Blending, Stufe 1 aus). Kein Ende (das Spiel stellte nichts zurück).
- **`CloudMapTerrainTextureClass::restore`** ruft nur noch `Renderer::Reset_Terrain_Stages(alle Stufen = MultiPassTerrain aus)`. Im Spiel steht `MultiPassTerrain = Yes`, das Löschen aller 8 Stufen läuft nur per Mod-INI (über `ZH_TEST_NOMULTIPASS` geprüft). Im DX11-Renderer wird das ein Nichts, weil jeder Effekt seinen ganzen Zustand setzt.
- Die Filterwahl (`m_bilinearTerrainTex` / `m_trilinearTerrainTex`) holt der Shader-Manager an einer Stelle (`getTerrainFilter`); `RenderRoadDesc` hat statt `trilinear` jetzt `filter`.

## W3DWater.cpp — umgebaut ✅

Stand 2026-12-06 (Engine `5e6c5ae08`, [[Plan/DirectX11]] Weg Schritt 3). Erster Effekt nach dem neuen Muster: Der Spielcode beschreibt, **was** gezeichnet wird, der Renderer setzt alles selbst.

### Was es gibt
- **Fluss** (`drawRiverWater`) und **Wasserfläche** (`drawTrapezoidWater`, Vierecke aus dem Polygon-Trigger) je Wasserfläche der Karte.
- **Wassergitter** (`renderWaterMesh`): nur auf Karten mit Wegpunkt `WaveGuide1` und Eintrag in `GameData.ini` (CHI03, GLA01, USA06 aus Generals, siehe [[Plan/DirectX11]]) und kein Fluss gezeichnet wurde. Höhen werden auf der CPU simuliert (`update`, `addVelocity`, `changeGridHeight`: Geschwindigkeit, Dämpfung 0,93, Schwerkraft); das bleibt so, nur das Zeichnen ist Grafik.
- **`WaterType` aus der INI wirkt nicht mehr.** Das Wasser hängt immer in der Szene und zeichnet den Weg, den früher Typ 0 und 3 gemeinsam hatten (Zero Hour setzt keinen Typ, also lief immer Typ 0). Gelöscht sind Typ 1 (Bildspiegelung, wurde nie in die Szene gehängt), Typ 2 (Meer: Spiegel-Rendertextur, Himmel, Mond, `drawSea`, `wave.nvv/.nvp`, Bump-Texturen; von EA schon stillgelegt), der nie gesetzte Pixel-Shader `WaterReflection`, die Wolkenschicht-Umschaltung und die Statistik-Teile. `W3DWater.cpp` hat jetzt 1.660 statt 3.363 Zeilen.
- Die Skybox (`m_drawSkyBox`) ist ein normales W3D-Modell, das gefiederte Wasser (`m_featherWater`, nur Debug-Taste) zeichnet die Fläche mehrmals versetzt; beide brauchen keinen eigenen Effekt.

### Neue Schnittstelle
- **`WW3D2/rendereffect.h`:** `RenderProjectedLayer` (Textur, `origin`, `scale`, `offset`; u = (x + origin) · scale + offset, ebenso v) und `RenderWaterDesc` (Art Fluss/Fläche, Wassertextur, Funkeln, Rauschen als Schicht, Alpha-Kante, Nebel des Krieges als Schicht, additiv, weicher Rand). Die Rechnungen stehen dort als Kommentar, für das DX11-Backend.
- **`Renderer::Draw_Water(desc, Vertexpuffer, Indexpuffer, …)`** für Fluss und Fläche, **`Renderer::Draw_Water_Grid(desc, Welt, Vertexpuffer, Indexpuffer, …)`** für das Gitter.
- `W3DWater::getWaterDesc` füllt die Beschreibung: Rauschen mit Skalierung 1/16 und Verschiebung `m_riverVOrigin`, beim Fluss die Alpha-Kante, bei Flächen den Nebel des Krieges über `W3DShroud::getProjectedLayer` (gleiche Rechnung wie `ShroudTextureShader::set`: Ursprung −Zeichenursprung + 1 Zelle, nur wenn es eine Karte gibt; Skalierung 1/(Zellbreite · Texturbreite)).
- **DX8-Backend: `Backend/DX8Effects.cpp`.** Spielt die alte D3D8-Aufrufreihenfolge genau nach, auch was danach liegen bleibt (der nächste Zeichenaufruf des Spiels kann davon abhängen). Hält die beiden alten Pixel-Shader als Token (`WaterRiver`, `WaterTrapezoid`, wortgleich), die weiße 1×1-Textur und gibt sie bei `Reset_Device` und `Renderer::Shutdown` frei. `Set_Projected_Layer_Transform` rechnet die Texturmatrix mit `Inverse_SSE` und `Matrix4x4 *` bitgleich wie die alte D3DX-Rechnung: invers · [T(Ursprung)] · S · [T(Versatz)], die Verschiebungen nur, wo `use_origin`/`use_offset` gesetzt sind (Wasser: Nebel nur Ursprung, Rauschen nur Versatz). Eine Verschiebung um 0 ist nicht dasselbe wie keine (sie kann aus −0 ein +0 machen).
- `W3DShaderManager::noteShroudSetByEffect(stage, reset)` hält die Buchführung des Shader-Managers gleich (aktueller Shader, Durchgang, `m_stageOfSet`), weil das DX8-Backend den Nebel selbst auf Stufe 3 setzt. Flächen melden (3, zurückgesetzt), das Gitter (3, nicht zurückgesetzt).

### Effekt „Fluss“ (Pixel-Shader `WaterRiver`)
- t0 Flusstextur, UV-Satz 0, linear. t1 Funkeln (`WaterSurfaceBubbles.tga`), UV-Satz 0, Wrap, linear. t2 Rauschen (`Noise0000.tga`) als projizierte Schicht, Wrap, linear. t3 Alpha-Kante (`TWAlphaEdge.tga`), UV-Satz 1, Wrap, linear.
- Vertexfarbe v0: Licht der Karte × Wasserfarbe, **Nebel des Krieges schon eingerechnet** (`getRiverVertexDiffuse`). Alpha aus der INI.
- Farbe = v0.rgb · t0.rgb + (t1.rgb · t2.rgb + t3.rgb) · v0.a; Alpha = t0.a · t3.a.
- Alpha-Blending; additiv mit Quelle × SRCALPHA (die Kante dunkelt ab). Kein Culling.
- `Renderer::Invalidate_Cached_Render_States()` bleibt im Spielcode als erste Zeile von `drawRiverWater` („rivers don't draw without reset“), auch für übersprungene Flüsse (`m_disableRiver`, gesetzt von `addVelocity` auf Gitter-Karten). Fällt im DX11-Backend weg.

### Effekt „Wasserfläche“ (Pixel-Shader `WaterTrapezoid`), auch das Gitter
- t0 Wassertextur, UV-Satz 0, t1 Funkeln, t2 Rauschen wie beim Fluss, t3 **Nebel des Krieges** als projizierte Schicht (Clamp, Filter der Nebeltextur); ohne Nebel die weiße 1×1-Textur.
- Farbe = (v0.rgb · t0.rgb + t1.rgb · t2.rgb) · t3.rgb; Alpha = v0.a · t0.a.
- Alpha-Blending bzw. additiv (ONE/ONE). **Weicher Rand** (Hintergrundpuffer mit Alpha, `m_showSoftWaterEdge`, Karte hat Tiefe): Quelle × Ziel-Alpha, Ziel × (1 − Ziel-Alpha). Das Ziel-Alpha schreiben vorher das Gelände (Uferkacheln in `BaseHeightMap`) bzw. `startRenderToTexture`: ein Verbund aus drei Stellen, der zusammen umgestellt werden muss.
- Mit Nebel: Tiefe LESSEQUAL zum Zeichnen, danach bleibt EQUAL stehen (wie das Original).
- Das Gitter: Puffer immer mit `Discard` ab Stelle 0 gefüllt, als Streifen gezeichnet. Material und `ShaderClass`, die früher vorher gesetzt wurden, überschrieb das Flächen-Setup sofort; sie sind gelöscht.

### Funde beim Umbau
- **Mip-Filter der Stufen 1 und 2 setzt das Wasser nie:** Er bleibt vom Zeichenaufruf davor liegen (gemessen: Stufe 1 mal NONE, mal POINT). Das DX11-Backend braucht einen festen Wert; das ist eine **bekannte kleine Abweichung**, beim DX11-Vergleich prüfen (Funkeln-Textur hat Mip-Stufen).
- Die Konstante c0 = 0,1 wird gesetzt, keiner der beiden Shader liest sie. `ALPHAOP ADD` auf Stufe 0 wirkt nicht (Pixel-Shader läuft).
- Der Fall „Nebel-Shader ist schon auf Stufe 3 gesetzt, `setShader` wird übersprungen“ ist praktisch unerreichbar: Das Gelände ruft vor dem Wasser in jedem Bild `setShader`/`resetShader`, und das Wasser selbst setzt vorher `setShader(SHROUD, 1)`.
- Kleiner Fehler im Original: Nach einer Fläche wurde der Pixel-Shader nur zurückgesetzt, wenn `m_riverWaterPixelShader` existierte. Ohne Folgen (beide entstehen zusammen), im Backend sauber.
- **Prüfung:** Ein temporärer Messeinbau verglich die neuen Texturmatrizen mit der alten D3DX-Rechnung: Nebel 4.800 und Rauschen 4.800 Prüfungen, 0 abweichend (wieder entfernt). Beide Mess-Replays pixelgleich. Zeichenzustände: alle Kombinationen gleich, Wasser-Zeichnungen gleich oft (4.546 + 254 im Wasser-Replay; die zwei Zeilen unterscheiden sich nur im liegen gebliebenen Mip-Filter).
- **Prüflücken:** Fluss (kein Mess-Replay mit Fluss) und Gitter, siehe [[Plan/DirectX11]].

### Für das DX11-Backend
1. Zwei HLSL-Shader mit genau den Rechnungen oben; die Schichten rechnen ihre UV im Vertex-Shader aus der Weltposition (keine inverse Ansichtsmatrix nötig).
2. Ziel-Alpha als Blendfaktor (DESTALPHA / INVDESTALPHA), Hintergrundpuffer mit Alpha-Kanal.
3. Kein Zurückstellen: Blend, `ZFUNC EQUAL`, Pixel-Shader 0, `Invalidate_Cached_Render_States`, Culling-Merker fallen weg.
4. Die Vertexfarben (Licht × Wasserfarbe, Nebel beim Fluss) rechnet weiter die CPU.
