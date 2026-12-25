# C2 Schattenkarten (weiche Schatten)

Teil von [[Plan/Grafik-Gesamtplan]] (C2) und [[Plan/Grafik-3b]] (Schritt 5). Nutzer 2026-12-17: „c2“. Zweig `haupt/schatten`.
Wie die Schatten heute arbeiten: [[Plan/Szene-und-Schatten]].

## Heute
- **Volumen-Schatten** (`SHADOW_VOLUME`, 1.247 Einträge in den Spieldaten: fast alle Fahrzeuge und Gebäude): je Teilmodell eine Silhouette, vom Licht weg verlängert, in den Stencil gezählt, dann ein Vollbild-Rechteck in Schattenfarbe `0x7fa0a0a0` **multiplikativ** (Farbe × 0,63, Alpha × 0,5). Kanten pixelhart, flimmern beim Drehen.
- **Flecken** (`SHADOW_DECAL`, `ALPHA_DECAL`: Infanterie, kleine Dinge): Textur unter dem Modell. Bleiben.
- Gelände wirft keinen Schatten (Licht ist in die Eckfarben gebacken).

## Weg (Entscheidung 2026-12-17, Haupt-PC)
**Schattenkarte der Sonne + Auflösung auf dem Bildschirm an der Stelle des Schatten-Rechtecks.** Begründung: so bleibt alles, was das Original festlegt, gleich, und nur die Kante wird weich.
1. **Werfer = genau die Volumen-Werfer.** `W3DVolumetricShadowManager::renderShadows` geht dieselbe Liste durch (`m_isEnabled`, nicht `m_isInvisibleEnabled`, Teilmodell `Is_Not_Hidden_At_All`), nimmt dieselbe Geometrie (`W3DShadowGeometryMesh`: oberste LOD, ohne durchsichtige Teile ohne `CAST_SHADOW`, ohne Haut) und dieselbe Lage (`mesh->Get_Transform()`), zeichnet sie aber **nur in die Tiefe einer Karte aus Sicht der Sonne** statt Silhouetten zu bauen. Wer heute keinen Schatten wirft (Nebel, versteckt), wirft auch keinen in die Karte: keine verratenen Einheiten.
2. **Empfänger = was zu diesem Zeitpunkt im Tiefenpuffer steht**: Gelände, Straßen, undurchsichtige Modelle, Bäume. Genau das, was das Stencil-Rechteck heute abdunkelt (Wasser, Durchscheinendes, Partikel kommen danach).
3. **Auflösen:** Vollbild-Durchgang statt des Stencil-Rechtecks: Weltposition aus der Tiefe, in der Karte nachsehen, weich gefiltert (PCF), Ergebnis `lerp(1, Schattenfarbe, s)` mit derselben Mischung (Ziel × Quelle). Bei `s` 0 oder 1 also dasselbe wie heute. Stencil-Test wie bei den Volumen: Umrisse hinter Gebäuden bleiben schattenfrei. MSAA: je Abtastpunkt.
4. **Sonne:** dieselbe Richtung wie heute (`LightPosWorld[0]`), **aber je Werfer angehoben wie im Original:** `ShadowSizeX` in der INI ist bei Volumen-Schatten der kleinste Sonnenstand in Grad (`m_shadowLengthScale = tan(ShadowSizeX)`, in `updateMeshVolume` wird die Licht-Höhe auf `XY-Abstand × tan` angehoben). In den Daten: 45° bei 176 Objekten (fast alle Fahrzeuge), 89° bei 115 (Flugzeuge: Schatten liegt unter ihnen), 42° bei 25 (Züge), Attrappen-Gebäude 105–165°; Gebäude ohne Wert (echte Sonne). Darum **eine Karte je Sonnenstand** (höchstens 4, weitere nehmen die Karte mit der nächsten Richtung); das Auflösen nimmt den stärksten Schatten aller Karten (das Rechteck dunkelt auch nur einmal ab). Die zusätzliche Anhebung an Klippen (`updateOptimalExtrusionPadding`) entfällt: Sie glich aus, dass Volumen am Fuß des Objekts enden; die Karte schattet die Klippe hinab, wie sie ist. **Erst ohne Anhebung gebaut:** Fahrzeugschatten waren bei tiefer Sonne (24°) mehr als doppelt so lang wie im Original.
   Jede Karte orthografisch über den sichtbaren Geländekasten (`getMaximumVisibleBox`), zur Sonne hin um 1000 Einheiten verlängert, Seite auf 64 Einheiten gerundet (höchstens 4096), Mitte auf Texel gerastet (kein Flimmern beim Scrollen).
5. **Schalter:** `Options.ini` `ShadowMaps`, `-shadowMaps` / `-noShadowMaps`. **Aus = heutiges Bild, pixelgleich** (Volumen-Weg unverändert).

Verworfen: Modelle ein zweites Mal durch die W3D-Zeichenkette schicken (Spiegelungs-Weg). Teurer, rührt Licht-Umgebungen, Animationen und Listen an; die Schatten-Geometrie liegt schon fertig vor.

## Stufen
| Stufe | Inhalt | Stand |
|---|---|---|
| 1 | Karte der Volumen-Werfer, Auflösen mit PCF, Schalter, aus pixelgleich | **fertig**, in `dx11` `90f0b760b`, verteilt Build 38/39 |
| 2 | weichere Kanten je nach Abstand zum Werfer (PCSS: am Fuß scharf, weit weg weich), Feinschliff Versatz | offen |
| 3 | Bäume und Gelände als Werfer (Hügel werfen Schatten) — nur nach Bild-Absprache mit dem Nutzer | offen |

## Stufe 1 Stand (2026-12-17, `haupt/schatten` `90f0b760b`)
- **Code:** `Render/ShadowMap.h/.cpp`, `Shaders/ShadowMap.hlsl` (Werfer `vsCaster`, Auflösen `psResolve`/`psResolveMS`, b7, t7 Tiefenkopie, t8 dieselbe mit MSAA, t9–t12 Karten, s7 Vergleichs-Sampler). Backend `Renderer::Begin_Shadow_Map` / `Begin_Shadow_Map_Layer` / `Draw_Shadow_Caster` / `End_Shadow_Map` / `Forget_Shadow_Caster` (`D3D11Backend.cpp`). RHI: `SamplerDesc::comparison`, `CommandContext::setDepthTarget`. Spiel: `W3DVolumetricShadowManager::renderShadowMap`, `W3DVolumetricShadow::renderShadowMapCasters`; Werfer-Puffer je `W3DShadowGeometryMesh` (unveränderlich, beim Zerstören vergessen).
- **Werte:** Karte 2048², Filter 16 Poisson-Punkte, Radius 2,5 Texel; Normalen-Versatz 1,5 Texel (Normale aus den näheren Tiefen-Nachbarn); Tiefen-Versatz 0,35 Welteinheiten. **Kein Steigungs-Versatz beim Zeichnen der Werfer:** mit `slopeScaledDepthBias 2` verschwand der Schatten kleiner Einheiten auf sich selbst.
- **Geprüft:** `-noShadowMaps` 8/8 pixelgleich mit `dx11` `9a0c8f815` (`pixelsatz.ps1`), an: kein Absturz, Prüf-Replays 10/10. MIRV-Replay Bild 3600/12000/24300 als Paar (gleichzeitig gestartet, sonst wandern die Wolkenschatten): Gebäudeschatten innen gleich, Ränder weich; Fahrzeugschatten gleich lang. Weltgitter-Prüfung mit Test-Patch: Schatten liegen richtig auf Gelände und Klippe. Test-Patch `schatten\test-apply.py` (Scratchpad, nie committen; `--revert` nimmt ihn zurück): `ZH_TEST_SHADOWDEBUG=1` zeichnet ein rotes 50er-Weltgitter und blau = Schattenwert.
- **Bilder:** `Plan/schatten-vergleich-mirv.png`, `Plan/schatten-vergleich-nah.png` (oben alt, unten neu).
- **Unterschiede zum Original:** weniger Eigenschatten auf Fahrzeug- und Gebäudewänden (die Volumen schatteten jede vom Licht abgewandte Wand), weicher Rand wirkt an kleinen Fahrzeugen etwas blasser. Nutzer-Urteil offen.
- **Zeit (2026-12-25, RX 9060 XT, Klickprobe Mercer gegen USA, 5.500 Bilder, je 3 Läufe abwechselnd):** weiche Schatten 5,4 ms je Bild, alte Volumen 6,6 ms; langsamste 1 % 10,0 gegen 14,2 ms. Die weichen sind also schneller: Der Prozessor spart 2,5 ms Silhouetten, die Grafikkarte braucht rund 1,3 ms mehr.

## Offene Punkte
- Textur-Schatten (`SHADOW_PROJECTION`, nur Mods): markieren weiter den Stencil, das Rechteck bleibt dafür. Wo Karte und Textur-Schatten zusammenfallen, wird doppelt abgedunkelt (heute einmal). Nur Mods betroffen.
- Fliegende Einheiten: heute bis zum tiefsten Kartenpunkt verlängert; mit der Karte fällt ihr Schatten von selbst richtig auf den Boden.
