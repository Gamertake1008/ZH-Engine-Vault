# Szene und Schatten: was sie wirklich tun

Teil von [[Plan/DirectX11]], Weg Schritt 4 (nach [[Plan/Effekte]] 4a–4e). Hier steht, was `W3DScene` und die Schatten **inhaltlich** machen, was davon tot ist und in welcher Reihenfolge sie umgebaut werden.

Stand: 2026-12-07, Engine `beb34a93a` (nach 4f). Ganz gelesen: `W3DScene.cpp` (2.002 Zeilen) und `.h`, `Shadow/W3DShadow.cpp` (250), `W3DVolumetricShadow.cpp` (4.051), `W3DProjectedShadow.cpp` (2.456), `W3DBufferManager.cpp` (455), dazu die Kopfdateien und `GameClient/Shadow.h`. Aufrufer geprüft: `W3DView::draw`, `W3DDisplay`, `HeightMap`, `W3DWater`, `CommandXlat`, `ScriptActions`, `GameLOD`.

## Ablauf eines Bildes (`RTS3DScene`)

`W3DView` setzt den Durchgang (`setCustomPassMode`, beim Überblend-Filter `SCENE_PASS_ALPHA_MASK`), dann `doRender` → `WW3D::Render` → `RTS3DScene::Render`:

1. `Renderer::Set_Fog`. `m_enableBehindBuildingMarkers` wird mit `Has_Stencil` verknüpft (ohne Stencil keine Umrisse).
2. **Normaler Durchgang:** `updateFixedLightEnvironments` (Standard-Licht, Licht im Nebel = Licht × `fogAlpha/clearAlpha`, Infanterie-Licht × `InfantryLightScale`, auf 1 begrenzt), `Customized_Render`, `Flush`.
3. **`Customized_Render`:** Sichtbarkeit (`Visibility_Check`, siehe unten). `On_Frame_Update` für alle Objekte der Update-Liste (nicht im Spiegel-Durchgang, sonst doppelt). **Gelände zuerst**, mit Nebel-Durchgang (`m_shroudMaterialPass`) bzw. Masken-Durchgang. Dann alle sichtbaren Objekte über `renderOneObject`; zurückgehalten werden Objekte mit `ERF_DELAYED_RENDER`, `ERF_POTENTIAL_OCCLUDER`, `ERF_IS_NON_OCCLUDER_OR_OCCLUDEE` (die kommen in `Flush`). Am Ende: Schatten für dieses Bild anmelden (`queueShadows(TRUE)`, nur mit Gelände, nicht im Spiegel, nicht im Drahtgitter) und Partikel anmelden.
4. **`Flush`, feste Reihenfolge** (wichtig für das Bild):
   1. `PrepareShadows` (sichtbarer Geländeausschnitt für die Flecken-Schatten).
   2. `DoShadows(false)`: **Flecken-Schatten** (unter allem anderen, nur im normalen Durchgang).
   3. `TheDX8MeshRenderer.Flush()`: alle undurchsichtigen Modelle.
   4. `flushOccludedObjectsIntoStencil` (nur mit Stencil): die zurückgehaltenen Objekte, siehe Umrisse.
   5. `SHD_FLUSH`, dann **Bäume** (`DoTrees`).
   6. `DoShadows(true)`: **Volumen-Schatten** (Stencil).
   7. `Render_And_Clear_Static_Sort_Lists` (Wasser).
   8. Durchscheinende Objekte (`flushTranslucentObjects`, `alphaOverride` = Deckkraft), dann Partikel, dann `SortingRendererClass::Flush`.
5. **`renderOneObject`:** Licht je Objekt: Umgebung + globale Lichter (Infanterie bekommt das Infanterie-Licht), Tönung/Auswahlfarbe wird auf das Diffuse der Lichter **und** auf das Umgebungslicht addiert. Dann Szenenlichter (Punktlichter nur bei Überschneidung) und dynamische Lichter. Wärmebild (`getSecondMaterialPassOpacity`): zusätzlicher Durchgang `m_heatVisionMaterialPass` (additiv, `PASS_EQUAL`), bei entdeckter Tarnung **nur** dieser Durchgang (`m_heatVisionOnlyPass`, kein Tiefe-Schreiben). Im Nebel: Nebel-Durchgang dazu. Geister-Objekte (Info ohne Drawable) im Nebel mit dem festen Nebel-Licht. Flugzeuge bleiben nach dem Verlassen der Sicht 2 s (tot: 5 s) sichtbar.
6. `Visibility_Check`: Kugel gegen Kamera; im Spiegel-Durchgang nur `getDrawsInMirror`. Sonst ausgeblendet, wenn versteckt oder ganz unter dem Nebel. Sortiert in: durchscheinend (Deckkraft ≠ 1), und nur mit Umrissen an: **Verdecker** (`KINDOF_STRUCTURE`), **Verdeckte** (Objekte mit `SCORE`, `SCORE_CREATE`, `SCORE_DESTROY`, `MP_COUNT_FOR_VICTORY`, ab ihrem `SafeOcclusionFrame`), **Rest**. Durchscheinende Verdeckte kommen in beide Listen.

## Umrisse hinter Gebäuden (Stencil, `flushOccludedObjectsIntoStencil`)

Einheiten hinter Gebäuden werden in Spielerfarbe durchscheinend gezeigt. Eingeschaltet: Option „Gebäude-Verdeckung“ (Standard an) und `GameLogic::m_showBehindBuildingMarkers` (Standard an, Skript-Aktion schaltet). Läuft also im normalen Spiel.

Stencil-Bits: Bit 7 = „liegt hinter einem Verdecker“, Bits 3–6 = Farbnummer des Spielers, Bits 0–2 bleiben für die Volumen-Schatten.
1. Verdeckte nach Spieler sortiert (höchstens 512 je Spieler). Jeder Spieler bekommt der Reihe nach eine **Farbnummer** 1, 2, 3 …, deren 4 Bits **gespiegelt** werden (`playerIndexToColorIndex`, damit die unteren Bits frei bleiben). Farbe = Spielerfarbe, Helligkeit × `OccludedLuminanceScale`, Alpha 0,5.
2. Verdeckte zeichnen: Stencil immer, Ersetzen mit Nummer << 3. **Durchscheinende Verdeckte** schreiben nur Stencil: vorher und nachher `Flush`, Stencil-Test NEVER + bei Fehlschlag ersetzen (die Farbe kommt später im Durchscheinend-Durchgang).
3. Rest (Steine, Büsche): Stencil aus.
4. Verdecker: Stencil immer, schreibt nur Bit 7 (Schreibmaske 0x80).
5. Je verwendeter Farbe ein **Vollbild-Rechteck** (`renderStenciledPlayerColor`): Stencil gleich (Nummer << 3 | 0x80), Alpha-Blending, Farbe des Spielers. Danach `setStencilShadowMask(alle benutzten Bits)`.
6. **Ab 8 sichtbaren Spielerfarben** (und Volumen-Schatten an): Stencil wird per Vollbild-Rechteck geleert (Bit 7 bleibt, wo Umrisse sind; Tiefe NEVER, Farbe nicht schreiben), Maske = `0x80808080`.
7. Am Ende Stencil aus, `Renderer::Set_Ambient` (Szenen-Umgebung zurück).
- Ohne Verdeckte oder ohne Verdecker: alle zurückgehaltenen Listen normal zeichnen (durchscheinende Verdeckte nicht, die kommen später; TSH-Fix).
- **Eigenheiten:** Das Vollbild-Rechteck wird gebaut wie bei den Schatten: Ecken (x+b, y+h), (x+b, **0**), (x, y+h), (x, **0**), oben also immer 0 statt y. Nach dem Rechteck: Alpha-Blending aus, `SRCBLEND ONE`, `DESTBLEND ZERO`, **`ZFUNC ALWAYS`** bleibt liegen. Die Farbmaske wird nur im Leeren-Fall (Punkt 6) gesichert, abgeschaltet und danach zurückgestellt. Gezeichnet wird nur, wenn `_Is_Triangle_Draw_Enabled`.

## Sonder-Durchgänge in `RTS3DScene::Render`

- **`SCENE_PASS_ALPHA_MASK`** (Überblend-Filter, 4d): Farbmaske nur Alpha, `ZBIAS 0`, Masken-Durchgang darf sich nicht zwischendurch abbauen (`setAllowUninstall(FALSE)`), Gelände mit Masken-Durchgang, Objekte nur mit dem Masken-Durchgang (`ADDITIONAL_PASSES_ONLY`). Kein Schatten, keine Durchscheinenden, keine Partikel. Danach Farbmaske RGB, `ShaderClass::Invalidate`. Gelände und Wasser fragen diesen Durchgang selbst ab (`HeightMap.cpp`, `W3DWater.cpp`).
- **Drahtgitter `EXTRA_PASS_CLEAR_LINE`**: nur im Debug-Build (Taste `MSG_META_DEMO_TOGGLE_BW_VIEW` in `CommandXlat`, ganz in `RTS_DEBUG`). Schwarz löschen (nur Farbe), Masken-Durchgang wie oben, dann Drahtgitter mit `Enable_Coloring(0xff008000)` (Eigenheit aus [[Plan/Material-Shader]]: sichtbar wird der letzte Texturfaktor), Texturen aus, Tiefenbereich hinten um 0,0001 verkleinert. **Eigenheit:** Der Modus bleibt nach dem Masken-Durchgang auf `SCENE_PASS_ALPHA_MASK`, das Drahtgitter zeichnet also nur mit dem Masken-Durchgang (`W3DView` setzt den Modus vor dem nächsten Bild neu). Im Release-Build erzwingbar mit `wireframe-test.patch` (Vault `Werkzeuge/`, `ZH_TEST_WIREFRAME=1` während einer Aufnahme).

## Schatten

Drei Arten (Bit-Werte in `GameClient/Shadow.h`), verteilt von `W3DShadowManager::addShadow`. In den Spieldaten (`INIZH.big`, `MapsZH.big`, gezählt): `SHADOW_VOLUME` 1.247, `SHADOW_DECAL` 285, `SHADOW_ALPHA_DECAL` 83, `SHADOW_ADDITIVE_DECAL` 5, **`SHADOW_PROJECTION` 0**.

`DoShadows(stencilPass)` (aus `Flush`): `false` → Flecken (`TheW3DProjectedShadowManager->renderShadows`, gibt die Zahl der Flecken zurück), `true` → Volumen (`renderShadows(projectionCount)`), dann `queueShadows(FALSE)`. Die Zahl der Flecken wird als `forceStencilFill` (Bool) weitergegeben: Gibt es keine Volumen-Schatten, aber Flecken, wird trotzdem das Schatten-Rechteck gezeichnet (siehe unten).

Licht: eine Sonne, `LightPosWorld[0]` = −Lichtrichtung × 10.000, bei Tageszeit-Wechsel aus `TerrainObjectsLighting` neu gesetzt. Schattenfarbe `0x7fa0a0a0`.

### Volumen-Schatten (`W3DVolumetricShadow`)
**CPU-Teil (bleibt unverändert):**
- Geometrie je Modellname (Hash-Tabelle): oberste LOD-Stufe, je Teilmodell (bis 160) doppelte Eckpunkte zusammengefasst; durchsichtige Teile ohne `CAST_SHADOW` und Haut-Teile werfen keinen Schatten. Nachbarn der Dreiecke und Flächennormalen erst bei Bedarf.
- Je Bild (`Update`): außerhalb des sichtbaren Geländekastens nichts tun. Fliegende Einheiten (≥ 2 über dem Boden) bis zur tiefsten Kartenstelle verlängern, sonst bis zum Boden; feste Gebäude rechnen einmal per Strahl die nötige Länge aus (`updateOptimalExtrusionPadding`, Klippen-Sonderfall mit Winkel 80°). `ShadowSizeX` in der INI begrenzt die Schattenlänge über einen höheren Sonnenstand.
- Neu gebaut wird nur, wenn sich das Teilmodell um mehr als 0,2° dreht, das Licht wandert oder das Modell steigt. Dann: Silhouette (Kanten zwischen zum Licht und vom Licht gewandten Dreiecken), daraus Streifen aus je zwei Dreiecken pro Kante, weg vom Licht verlängert. `Matrix4x4::Inverse` statt D3DX (siehe [[Plan/DirectX11]]).
- **Statisch** (nie gedreht): einmal fest in einen Puffer-Platz von `W3DBufferManager` geschrieben (Plätze in 32er-Schritten, Puffer 8.192 Eckpunkte / 32.768 Indizes, `USAGE_DEFAULT`). **Dynamisch** (einmal gedreht → für immer dynamisch): im Speicher, je Zeichnung in den Ring-Puffer (4.096 Eckpunkte / 8.192 Indizes, `Discard`/`NoOverwrite`, jedes Bild erzwungen neu ab 0).

**Zeichnen (`renderShadows`):**
1. Kasten des sichtbaren Geländes (`getMaximumVisibleBox`) für die schnelle Aussortierung.
2. Grundzustand: Material `PRELIT_DIFFUSE`, `_PresetOpaqueShader`, Texturen 0/1 aus, anwenden. Dann direkt: Tiefe LESSEQUAL an, **kein Tiefe-Schreiben**, kein Alpha-Test, kein Nebel, flache Schattierung, Licht aus, Stufe 0 = Vertexfarbe, Stufe 1 aus.
3. **Farbe nicht schreiben** (`COLORWRITEENABLE 0`), Stencil an. Test: bei Maske `0x80808080` NOTEQUAL, sonst GREATEREQUAL, Referenz `0x80808080`, Lesemaske = Schatten-Maske (so bleiben Umriss-Pixel frei). **Vorderseiten** (`CULL_CW`): Stencil +1 bei bestandenem Tiefentest.
   - Reihenfolge der Zeichnungen: jeder Schatten macht `Update`, dabei neu entstandene dynamische Teile sofort; dann alle statischen Teile, sortiert nach Puffer.
4. **Rückseiten** (`CULL_CCW`): Stencil −1 (sättigend). Erst alle statischen, dann alle dynamischen.
5. Culling zurück auf CW, Farbmaske zurück, dann **`renderStencilShadows`**: Vollbild-Rechteck (gleiche Ecken-Eigenheit wie oben) in Schattenfarbe, **multiplikativ** (`DESTCOLOR`/`ZERO`), Tiefe an mit `ZFUNC ALWAYS`, Stencil: zeichnen wo 1 ≤ (Stencil & ~Schatten-Maske), flache Schattierung. Danach Gouraud, Blending aus, Stencil aus. **`ZFUNC ALWAYS` bleibt liegen.**
6. Gouraud, Blending aus, Licht aus, `Invalidate_Cached_Render_States`.
- **Eigenheit:** Das Rechteck wird immer gezeichnet, auch ohne einen einzigen Schatten (EA hat die Abfrage auskommentiert, „water needs it to fix alpha“). Das Wasser hängt also am Schatten-Rechteck.
- Ohne Volumen-Schatten (aus oder keine Liste) aber mit Flecken: nur Grundzustand + `renderStencilShadows` (`forceStencilFill`).

### Flecken (`W3DProjectedShadow`, Arten `DECAL`, `ALPHA_DECAL`, `ADDITIVE_DECAL`)
- Zwei Listen: **Schatten-Liste** (`addShadow`, Schatten unter Einheiten, folgt dem Modell) und **Flecken-Liste** (`addDecal`, z. B. Markierungen, mit oder ohne Modell). Neue Einträge werden neben Einträge mit derselben Textur gelegt.
- Je Fleck ein **Gitter aus dem Höhenfeld** im Bereich des Flecks (auf den sichtbaren Geländeausschnitt begrenzt, höchstens 104 Zellen je Richtung), 0,01 Zellen über dem Boden, auf Brücken mindestens Brückenhöhe + 1,5. UV aus der Drehung des Modells (u entlang seiner x-Achse in der Ebene, v um −90° gedreht), Größe aus der INI oder dem Modellkasten. Dreiecke gespiegelt wie im Gelände (`getFlipState`). Vertexfarbe = `m_diffuse` (Farbe/Deckkraft).
- Gesammelt in einem Ring-Puffer (32.768 Eckpunkte / 65.532 Indizes) und je Textur und Art in einem Rutsch gezeichnet (`flushDecals`): Material `PRELIT_DIFFUSE`, Textur (Clamp, ohne Mip), Shader **`_PresetMultiplicativeShader`** (Schatten), **`_PresetAlphaShader`** (Alpha-Flecken), **`_PresetAdditiveShader`**, Welt = Einheit. Läuft schon ganz über `Renderer::`, keine D3D-Zeile.
- Der Schatten-Teil zeichnet nur, wenn das Modell sichtbar ist und `m_useShadowDecals` an ist; die Flecken-Liste immer.
- **Eigenheit:** Ohne das 512×512-Renderziel (`m_dynamicRenderTarget`, gebraucht nur von `SHADOW_PROJECTION`) legt `addShadow` gar keine Schatten-Flecken an.

### Textur-Schatten `SHADOW_PROJECTION` (keine Original-Daten nutzen ihn)
Rendert das Modell schwarz in das 512×512-Renderziel (`TexProjectClass`, Licht 2000 Einheiten entfernt), kopiert es in eine eigene Textur und projiziert sie auf Gelände (`renderProjectedTerrainShadow`, mit Stencil +1 und D3D-Zuständen) und auf getroffene Modelle (zusätzlicher Material-Durchgang). Erreichbar nur, wenn eine Mod `Shadow = SHADOW_PROJECTION` schreibt. `updateRenderTargetTextures` läuft jedes Bild aus `W3DDisplay`, tut ohne solche Schatten aber nichts. **Bleibt für Mods** (Nutzer, 2026-12-07, [[Entscheidungen]]). Weil die Originaldaten ihn nie auslösen, prüft ihn beim Umbau ein Test-Schalter, der Volumen-Schatten zu Textur-Schatten macht.

## Tot
Gelöscht in 4f (Engine `beb34a93a`, Liste im Commit): Verdeckung ohne Stencil, der alte Drahtgitter-Zweig (`EXTRA_PASS_LINE`, auch in `SceneClass::Render`), der Ausweichweg ohne abschaltbare Farbmaske (D3D8 meldet `D3DPMISCCAPS_COLORWRITEENABLE`, gemessen mit `ZH-Engine-Test\caps8`, `PrimitiveMiscCaps` = `0x3f8cf2`), die nie gesetzten Schalter in den Volumen-Schatten, Testcode und die Tabelle fehlender Schatten-Texturen.

Bleibt vorerst: **Ohne Stencil**. Unter D3D11 gibt es immer einen Tiefenpuffer mit Stencil (`D24_UNORM_S8_UINT`), D3D8 wählt ihn heute auch. `Has_Stencil` bleibt als Abfrage, die Zweige „ohne Stencil“ werden aber nie genommen. Erst löschen, wenn das DX8-Backend weg ist.

## Umbau (Weg Schritt 4), Reihenfolge
Muster wie bei den Effekten: Spielcode beschreibt, das DX8-Backend spielt die alte Aufrufreihenfolge genau nach (auch was liegen bleibt), je Teil pixelgleich (beide Mess-Replays) + Zeichenzustands-Vergleich + eigene Prüfung für Zweige, die die Replays nicht treffen. Je ein Commit.

- ✅ **4f Totes löschen** (Engine `beb34a93a`): beide Replays pixelgleich, Zeichenzustände gleich.
- ✅ **4g Szenen-Durchgänge** (Engine `ecc8df446`): `RenderScenePassDesc` (`alpha_only`: Farbmaske nur Alpha + Z-Bias 0; `wireframe`) mit `Renderer::Begin_Scene_Pass`/`End_Scene_Pass` statt `Set_DX8_Render_State` in `Render`. Das Ende des Alpha-Durchgangs schreibt wieder RGB und lässt Z-Bias 0 stehen wie das Original. Einfärben (`WW3D::Enable_Coloring`) bleibt W3D-Begriff, ist kein D3D. Geprüft: beide Replays pixelgleich, Zeichenzustände samt Zählungen gleich, Überblenden 4/5 (`filter-test.patch`) und das erzwungene Drahtgitter (`wireframe-test.patch`) pixelgleich mit dem Stand davor (`pruefe_4g.ps1`).
- ✅ **4h Umrisse hinter Gebäuden** (Engine `1bd0cd681`): `RenderStencilDesc` (Test, Referenz, Lese-/Schreibmaske, Fehlschlag/Tiefe-Fehlschlag/Bestanden) mit `Renderer::Set_Stencil` (setzt Stencil an und alle sieben Werte) und `Disable_Stencil` (setzt nur „aus“, die übrigen Werte bleiben liegen wie im Original). Das Umriss-Rechteck je Spielerfarbe zeichnet `Renderer::Draw_Occluded_Colour(RenderOccludedColourDesc)` (Ausschnitt, Farbe, Stencil-Referenz, erzwungenes Löschen bei ≥ 8 Farben samt Lesemaske); das DX8-Backend spielt die alte Reihenfolge genau nach (obere Ecken 0, Farbmaske sichern/zurück, am Ende Mischen aus, ONE/ZERO, ZFUNC ALWAYS, Stencil aus). Eigener Name statt `Draw_Stencil_Fill`, weil das Schatten-Rechteck (4i) andere Zustände setzt. In `W3DScene` bleibt `DX8Wrapper` nur noch für die `EXTENDED_STATS`-Zählung. Geprüft (`pruefe_4h.ps1`): beide Replays pixelgleich, Zeichenzustände gleich mit 4g (nur Ladebalken-Zahlen), mit `occlusion-test.patch` in messung1 7558 Bilder mit Umrissen und 8602 Rechtecke, normal und mit erzwungenem Löschen (`ZH_TEST_OCCLUSION8=1`) pixelgleich mit dem Stand davor. Der echte Fall „≥ 8 Farben“ kommt in messung1 nie vor (`clears=0`); ein Replay dafür sucht der Kollege (Aufgabe 1 in [[Anleitung-Kollege]]).
- ✅ **4i Volumen-Schatten** (Engine `6b9cecef0`): Das Spiel beschreibt nur, wo Schatten fallen dürfen (`RenderShadowVolumeDesc`: Stencil-Vergleich, Referenz, Lesemaske – NOTEQUAL bei Maske `0x80808080`, sonst GREATEREQUAL, damit Einheiten hinter Gebäuden schattenfrei bleiben). `Renderer::Begin_Shadow_Volumes` / `Set_Shadow_Volume_Back_Faces` / `End_Shadow_Volumes` spielen im DX8-Backend die alte Einrichtung genau nach. **Eigenheit:** Vorderseiten zählen mit Überlauf hoch (`INCR`, nicht `INCRSAT`), Rückseiten sättigend herunter (`DECRSAT`) – so lassen. Das Schatten-Rechteck ist `Renderer::Draw_Shadow_Fill(RenderShadowFillDesc)` (Ausschnitt, Schattenfarbe, Zähl-Lesemaske = `~Schatten-Maske`); es setzt wie das Original nur Stencil an, Vergleich LESSEQUAL, Referenz 1, Lesemaske und „bestanden: behalten“ – Schreibmaske und Fehlschlag-Werte bleiben liegen. Gestrichen: GOURAUD, Mischen aus und Licht aus nach dem Rechteck (Werte waren schon gesetzt, der Zwischenspeicher von `Set_DX8_Render_State` ließ sie nie zum Gerät). `W3DVolumetricShadow.cpp` bindet `dx8wrapper.h` nicht mehr ein. Geprüft (`pruefe_4i.ps1`): beide Replays pixelgleich, Zeichenzustände gleich mit 4h, mit `occlusion-test.patch` + `shadow-test.patch` (Vault `Werkzeuge/`; `ZH_TEST_SHADOW_FILL` zeichnet keine Volumen, `ZH_TEST_SHADOW_LOG` zählt) vier Läufe pixelgleich mit dem Stand davor: normal, erzwungenes Löschen (Maske `0x80808080`), ohne Volumen, beides. **Offen für 4j:** Der Zweig „nur Rechteck“ (`forceStencilFill`) braucht Textur-Schatten (`projected=0` in messung1, nur Mods) und wird mit dem 4j-Testschalter geprüft (Textur-Schatten + `ZH_TEST_SHADOW_FILL`).
- **4j Flecken und Textur-Schatten:** Flecken sind schon D3D-frei. Der Textur-Schatten bleibt für Mods und wird ein Effekt (`Begin_Projected_Shadow`/`End_Projected_Shadow` für `renderProjectedTerrainShadow`); Prüfung nur über einen Test-Schalter (Volumen → Textur-Schatten), weil keine Originaldaten ihn nutzen.
- Danach: die Puffer-Klassen `DX8VertexBufferClass`/`DX8IndexBufferClass` in `W3DBufferManager` und den Ring-Puffern tragen nur den Namen; sie gehören zu Punkt 10 in [[Plan/DirectX11]].

## Für das DX11-Backend
1. Stencil-Zustände als `D3D11_DEPTH_STENCIL_DESC` (vorn und hinten getrennt möglich: die Volumen-Schatten könnten in **einem** Durchgang mit zweiseitigem Stencil laufen, aber erst nach dem Pixelvergleich DX8 gegen DX11, Schritt 7).
2. Kein Zurückstellen nötig (`ZFUNC ALWAYS` bleibt liegen, `Invalidate_Cached_Render_States`, gesicherte Farbmaske): jeder Durchgang setzt seinen ganzen Zustand. Was das Original liegen lässt und der nächste Zeichenaufruf mitbenutzt, muss beim DX8-gegen-DX11-Vergleich auffallen; Verdachtsstellen: `ZFUNC ALWAYS` nach dem Schatten-Rechteck (danach kommt das Wasser).
3. Farbe nicht schreiben = `RenderTargetWriteMask 0`.
4. Flache Schattierung ist bei einfarbigen Rechtecken und Stencil-Volumen ohne sichtbare Wirkung (alle Ecken gleiche Farbe bzw. Farbe aus).
