# Effekte: was die Grafik-Sonderwege wirklich tun

Teil von [[Plan/DirectX11]]. Hier steht, was die großen D3D8-Nutzer im Spielcode **inhaltlich** machen. Daraus werden die neutralen Begriffe für echtes DX11 abgeleitet: **kein Übersetzer**, handgeschriebene HLSL-Shader ([[Entscheidungen]], 2026-12-05).

Stand: 2026-12-05. Gelesen: `W3DShaderManager.cpp` (vollständig, 3.712 Zeilen) samt seinen Aufrufern, `TerrainTex.cpp` (vollständig, 984 Zeilen). Noch offen: `W3DWater.cpp`.

## W3DShaderManager.cpp

### Aufbau
- Zwei Arten von Bausteinen:
  - **Shader** (`W3DShaderInterface`, Liste `MasterShaderList`): `set(pass)` / `reset()`. Der Aufrufer bindet eigene Puffer, ruft `setShader(typ, pass)` und zeichnet selbst. Texturen gibt er vorher mit `W3DShaderManager::setTexture(i, tex)` mit.
  - **Bildschirmfilter** (`W3DFilterInterface`, `MasterFilterList`): `preRender` (Umleiten in die Bildschirmkopie), `postRender` (Vollbild-Quad mit der Kopie zeichnen), `setup`.
- **Für jeden Shader gibt es mehrere Fassungen je Grafikkarten-Generation** (2 Stufen, 8 Stufen nur für alte NVIDIA, Pixel-Shader 1.1). `init()` nimmt die erste, die auf der Karte läuft. Die Auswahl hängt an `getChipset()` (Hersteller-/Geräte-IDs aus 2002 plus Caps: Texturstufen, Pixel-Shader-Version).
  - **Auf jedem heutigen PC läuft die Pixel-Shader-Fassung** (`DC_GENERIC_PIXEL_SHADER_1_1` oder höher). Die anderen Fassungen sind für DX11 toter Code. Gegen welche Fassung verglichen wird: immer die, die das DX8-Spiel auf diesem PC nimmt → vor dem Vergleich in `capture_info.txt` mitschreiben.
  - `getChipset()` entscheidet auch über `getGPUPerformanceIndex()` (Detailstufen-Vorschlag) und darüber, ob Shader-Dateien überhaupt geladen werden. Unter DX11 braucht es diese Hersteller-Tabelle nicht mehr; die Funktion muss aber für den Rest des Spiels sinnvoll antworten (→ immer „kann Pixel-Shader“).

### Die Bausteine im Einzelnen
**Projizierte Schichten** (das Wichtigste). Eine Textur wird von oben über die Welt gelegt: Die Texturkoordinate entsteht aus der Weltposition (D3D8: Kameraraum-Position × inverse View-Matrix × Skalierung/Verschiebung, `CAMERASPACEPOSITION` + `COUNT2`). Sie werden auf **beliebige Stufen** gelegt, über ein normales W3D-Material:
| Schicht | Matrix (Welt → UV) | Filter/Adresse | Verknüpfung | genutzt von |
|---|---|---|---|---|
| **Wolken** (`ST_CLOUD_TEXTURE`, `updateNoise1`) | Skalierung 1/(63·MAP_XY_FACTOR/2), Verschiebung `m_xOffset/m_yOffset` (wandert mit der Logik-Zeit, `updateCloud`) | linear, Wrap | Farbe und Alpha × Textur | Brücken (Stufe 1), Gelände, Straßen |
| **Lichtkarte / Rauschen** (`updateNoise2`) | gleiche Skalierung, keine Verschiebung | MIN Punkt / MAG linear, Wrap | Farbe × Textur | Gelände, Straßen |
| **Nebel des Krieges** (`ST_SHROUD_TEXTURE`, `setShroudTex`) | Ursprung der Karte + 1 Zelle, 1 Texel je Zelle | Clamp | Farbe × Textur; als eigener Durchgang mit Multiplikativ-Blending und `ZFUNC EQUAL` | Gelände, Wasser (Stufe 0/1/3), Uferwellen, Brücken, Objekte (`W3DShroudMaterialPassClass`), Bäume (`setShroudTex(1)`) |
| **Maske** (`ST_MASK_TEXTURE`) | um die Bildschirmmitte auf dem Gelände, Größe wächst mit dem Überblenden | — | ersetzt Farbe | Überblend-Effekt (`W3DMaskMaterialPassClass`) |

**Gelände** (`ST_TERRAIN_BASE`, `_NOISE1`, `_NOISE2`, `_NOISE12`): zwei Texturen aus dem Atlas mit eigenen UV-Sätzen, gemischt nach Vertex-Alpha, × Vertexfarbe (Licht), dazu optional Wolken und Lichtkarte. Pixel-Shader `terrain.pso`, `terrainnoise.pso`, `terrainnoise2.pso`. Filter je nach `m_bilinearTerrainTex` / `m_trilinearTerrainTex`, Clamp.

**Flaches Gelände** (`ST_FLAT_TERRAIN_*`, `FlatHeightMap`): dasselbe mit Nebel des Krieges als Schicht statt eigenem Durchgang. `fterrain0/fterrain/fterrainnoise/fterrainnoise2.pso`, je nach Anzahl der Schichten.

**Straßen** (`ST_ROAD_*`): Straßentextur × Vertexfarbe, Alpha-Blending, kein Tiefe-Schreiben, kein Licht, dazu Wolken und Lichtkarte (`roadnoise2.pso`, die Fassung mit einer Schicht läuft über die 2-Stufen-Fassung).

**Bildschirmfilter** (alle: Vollbild-Quad der Bildschirmkopie, Tiefe aus):
- `ScreenDefaultFilter`: nur Kopie zeichnen. Seit einem TSH-Fix aus (`preRender` liefert `FALSE`).
- `ScreenBWFilter`: Schwarz-Weiß mit `monochrome.pso`: Luminanz (0,3/0,59/0,11), Tönung (weiß/rot/grün), Überblendwert. Ersatz ohne Pixel-Shader: `ScreenBWFilterDOT3`.
- `ScreenCrossFadeFilter`: altes Bild und neues Bild über eine Maskentextur (`exmask_g.tga`, Kreis wächst) überblenden.
- `ScreenMotionBlurFilter`: Zoom-Unschärfe: das Bild wird bis zu 30-mal leicht vergrößert mit wenig Alpha übereinander gezeichnet (additiv oder Alpha), auch als Schwenk-Unschärfe.
- `startRenderToTexture`: bei weichem Wasserrand wird vorher das Ziel-Alpha auf `m_minWaterOpacity` gelöscht (oder nur der Alpha-Kanal per Vollbild-Quad).

### Folgen für die neutralen Begriffe
1. **Projizierte Schicht ist ein eigener Begriff.** Die einzelnen „Shader“ Wolken, Nebel des Krieges, Lichtkarte und Maske sind keine eigenständigen Effekte, sondern Zusätze zu einem Material. Neutral: Schicht = Textur + Matrix Welt→UV + Verknüpfung + Filter/Adresse. Die Matrix wird **in Weltkoordinaten** angegeben; das DX8-Backend rechnet selbst die inverse View-Matrix davor (genau wie heute, damit das Bild gleich bleibt), das DX11-Backend nimmt die Weltposition direkt im Vertex-Shader.
2. **Gelände, flaches Gelände und Straßen** sind echte Effekte: eigene Texturmischung, mit 0–3 Schichten. In DX11 je ein HLSL-Shader mit Schalter für die Schichten.
3. **Bildschirmfilter** sind Vollbild-Durchgänge auf der Bildschirmkopie: Kopie, Schwarz-Weiß (Tönung, Stärke), Überblenden (Maske, Radius), Zoom-Unschärfe (Mittelpunkt, Faktor, Alpha, additiv).
4. **Die Fassungen für alte Karten fallen weg.** Unter DX11 gibt es je Effekt genau eine Fassung. Im DX8-Backend bleibt für den Vergleich nur die Pixel-Shader-Fassung nötig. Ob die anderen Fassungen dort sofort mitgelöscht werden, ist eine eigene Entscheidung (sie sind auf heutigen PCs unerreichbar).
5. **Vollbild-Quads** werden in jedem Filter von Hand gebaut (`D3DXVECTOR4`, `D3DFVF_XYZRHW`, −0,5 Pixel). Neutral: `Draw_Screen_Quad` mit Bildschirm-Rechteck und UV-Rechteck; der halbe Pixel gehört ins DX8-Backend.
6. Alle Sonderzustände, die heute per `Set_DX8_Render_State` gesetzt werden (Tiefe aus, `ZFUNC EQUAL`, Farbmaske nur Alpha, Blending), sind Teil des jeweiligen Effekts bzw. von `RenderStateDesc`.

## TerrainTex.cpp

### Was drin ist
Texturklassen des Geländes. Zwei Aufgaben sind hier vermischt:
1. **Texturinhalt erzeugen** (sauber, bleibt): `TerrainTextureClass::update/updateFlat` schreibt die Kacheln in einen A1R5G5B5-Atlas mit 4 Pixel Rand gegen Nähte, `AlphaEdgeTextureClass::update` die Übergangskanten (A8R8G8B8, Alpha aus Schwarz/Weiß der Vorlage). Läuft schon über `SurfaceClass` und `Generate_Mip_Levels_From_Top`, kein D3D mehr.
2. **Zeichen-Pipeline einstellen, wenn die Textur gebunden wird** (`TextureClass::Apply(stage)` überschrieben). **Das ist der eigentliche Umbaupunkt:** Eine Textur entscheidet heimlich, wie gemischt und geblendet wird. In einem sauberen DX11-Aufbau gehört das in den Effekt, nicht in die Textur.

### Welche Teile leben
- **Tot** (`#if 0`, „obsolete [4/1/2003]“): `TerrainTextureClass::Apply`, `LightMapTerrainTextureClass::Apply`, `AlphaEdgeTextureClass::Apply`, `CloudMapTerrainTextureClass::Apply`. Diese rufen nur noch `TextureClass::Apply`. Die Wolkenbewegung im toten Code lief sogar nach `GetTickCount` (nicht wiederholbar); die lebendige liegt im Shader-Manager (`updateCloud`, Logik-Zeit).
- **Lebendig:**
  - `AlphaTerrainTextureClass::Apply` (Atlas als zweite Textur, `m_stageOneTexture` in `HeightMap`): Filter nach `m_bilinearTerrainTex`/`m_trilinearTerrainTex`, Clamp, und je nach Stufe:
    - Stufe 0 (mehrere Durchgänge): Textur × Vertexfarbe, Alpha × Vertex-Alpha, Alpha-Blending, UV-Satz 1.
    - Stufe 1, `m_multiPassTerrain` aus: der **8-Stufen-Trick für alte NVIDIA-Karten** (setzt alle 8 Stufen).
    - Stufe 1 sonst: Textur 0 auswählen, × Textur 1.
    - Ob dieser Weg heute überhaupt noch läuft, wenn das Gelände über `TerrainShaderPixelShader` gezeichnet wird, ist zu prüfen (der Shader bindet seine Texturen mit `Bind_Texture` direkt, ohne `Apply`).
  - `ScorchTextureClass::Apply` (Brandflecken, `W3DScorch`): Filter wie Gelände, Clamp, Textur × Vertexfarbe, Alpha aus Textur, Alpha-Blending. Das ist ein ganz normales Material (Alpha-Blend, modulierend) und braucht keinen Sonderweg.
  - `CloudMapTerrainTextureClass::restore` (wird nach jedem Gelände-Zeichnen in `HeightMap`/`FlatHeightMap` gerufen): stellt Stufe 0/1 auf W3D-Grundwerte zurück und löscht alle 8 Stufen, wenn `m_multiPassTerrain` aus ist. Gibt es nur, weil die Effekte Zustand liegen lassen. **Bei Effekten, die bei jedem Zeichnen ihren ganzen Zustand angeben, entfällt das.**
- Zähler nach dem `#if 0`-Filter: 135 lebendige Zeilen (vorher 244 mit totem Code).

### Folgen
1. Die überschriebenen `Apply`-Funktionen verschwinden. Wer eine Gelände-Textur zeichnet, wählt den Effekt (Gelände-Mischung, Brandfleck = normales Alpha-Material).
2. `restore()` verschwindet mit ihnen.
3. Die Filterwahl des Geländes (`m_bilinearTerrainTex` / `m_trilinearTerrainTex`, MIP bei „bilinear“ in Stufe 1 linear, in Stufe 0 Punkt) gehört als Parameter in den Gelände-Effekt. Diese Asymmetrie (Stufe 0 MIP Punkt, Stufe 1 MIP linear) muss exakt übernommen werden, sonst ändert sich das Bild.
4. Vor dem Umbau prüfen: Welche der Gelände-Wege laufen auf diesem PC wirklich (Pixel-Shader-Fassung, `m_multiPassTerrain`, 3-Wege-Mischung `renderExtraBlendTiles`)? → Zeichenzustands-Protokoll (`ZH_DRAWSTATE_LOG`) bzw. Haltepunkte.
