# Grafik-Gesamtplan: Texturen, Modelle, FX

Nutzer 2026-12-16: „einen gesamten Plan für die kompletten Texturen/Grafik-Aufbereitung, was noch sein kann: FX, Gebäudetexturen etc.“ Entwurf vom Kollegen. **Noch nicht mit dem Nutzer abgestimmt.** Stand der umgesetzten Schritte: [[Plan/Grafik-3b]].

## Bestand (gezählt 2026-12-16, Grundspiel + Zero Hour, ZH überschreibt)
| Was | Anzahl | Größe | Formate |
|---|---|---|---|
| Texturen `Art/Textures` (Modelle, FX, Oberfläche im Spiel) | 6770 | 399 MB | DXT1 3723, DXT5 2870, TGA 168, DXT3 9 |
| davon Kantenlänge | ≤128: 2422 · 256: 4088 · 512: 222 · 1024: 38 | | |
| Bodentexturen `Art/Terrain` | 382 | 54 MB | TGA — **HD erledigt** (`TerrainHDZH.big`) |
| Oberflächen-Bilder `english` | 66 | 74 MB | TGA |
| W3D-Modelle | 8896 | | |
| Partikelsysteme / FX-Listen | 1087 / 431 | | |
| Partikel-Mischarten | additiv 589, Alpha 470, Alpha-Test 26 | | |
| Partikeltexturen | 81 verschiedene; am häufigsten `EXexplo03` (159×), `EXCloud01` (155×), `EXLnzFlar2` (99×) | | |
| FX-Auslöser | ViewShake 141 (SEVERE 45, SUBTLE 40, STRONG 29, NORMAL 27), LightPulse 65, TerrainScorch 47 | | |

Textur-Präfixe in `Art/Textures` (Hinweis auf Inhalt, ungeprüft): `cb` 3302 (Zivilgebäude), `pm` 561, `at` 337, `ut` 296, `cv` 224, `nt` 169, `ex` 145 (Effekte), `pt` 129, `av` 111 (Amerika-Fahrzeuge), `nb`/`ub`/`ab`/`zb` (Gebäude der Fraktionen).

**Wichtige Lehre aus dem Boden (Schritt 5):** Bei der Standardkamera in 1080p hat ein Kartenfeld weniger Bildpixel als die Texel der Originaltextur. Höhere Auflösung zahlt sich erst in 4K oder nah gezoomt aus. Real-ESRGAN allein entrauscht Fotostrukturen. Die Detailübertragung (Original vergrößert + nur feine Zusatzdetails) ist der sichere Weg.

## Teil A — Texturen und Modelle (Daten)
| # | Vorhaben | Nutzen | Aufwand / Risiko |
|---|---|---|---|
| A1 | **Modelltexturen HD** (Gebäude, Fahrzeuge, Infanterie; 256er → 512er), Detailübertragung wie beim Boden. **Begonnen 2026-12-17: China-Bulldozer in `ModelleHDZH.big`, verteilt Build 38/39** (unten „A1 Stand“) | Gebäude und Einheiten schärfer, vor allem 4K und Zoom | mittel. DXT neu komprimieren (Werkzeug nötig, Download-OK). Speicher ×4 für diese Texturen. Prüfen, ob die Engine größere Texturen ohne UV-Änderung nimmt (Modelle nutzen normierte UVs, also wahrscheinlich ja) |
| A2 | **Effekttexturen HD** (die 81 Partikeltexturen, zuerst die 12 häufigsten) | Explosionen, Rauch, Feuer weniger matschig | klein, wenige Dateien, große Wirkung |
| A3 | **Normal-/Glanzkarten** für Gebäude und Fahrzeuge, aus den Farbtexturen abgeleitet | Licht und Tiefe auf Oberflächen | groß: braucht Material-Shader-Erweiterung + Licht pro Pixel (C1) |
| A4 | **Emissiv-Karten** (Fenster, Lampen) statt des additiven Nachtdurchgangs | sauberes Glühen bei Nacht | mittel, hängt an A3/Shader |
| A5 | **Modelle überarbeiten** (mehr Polygone, runde Formen) | erlaubt (Nutzer 2026-12-16) | sehr groß, Handarbeit; Treffer-/Logikdaten der Modelle dürfen sich nicht ändern (Determinismus) |
| A6 | **Oberfläche (UI) HD** (`english`, 66 Bilder) | scharfe Menüs in 4K | klein bis mittel |
| A7 | **Himmel und Wasser-Texturen** | Stimmung | klein |

## Teil B — FX (Partikel, Explosionen)
| # | Vorhaben | Stand |
|---|---|---|
| B1 | Glühen (Bloom) | fertig, Feinschliff offen |
| B2 | Weiche Partikel | fertig |
| B3 | Druckwellen (ViewShake-Auslöser) | fertig (`8a7fc858bd`), Urteil im Spiel offen |
| B4 | **Hitzeflimmern** über Feuer, Abgasen, Explosionen | fertig (Grafik-3b Schritt 7): Maske aus dem Glühen statt Auslöser-Liste, Urteil im Spiel offen |
| B5 | **Schuss-Rauch** (Nutzerwunsch 2026-12-15) | fertig für MGs und Maschinenkanonen (`0b49159b7`, [[Plan/Judgement-Daten]]); **Panzer/Artillerie gebaut 2026-12-17** (`haupt/glut`): Das Original hat nur 2 Wölkchen für 1,7 s, dazu jetzt eine nachziehende dunkelgraue Wolke (`JG_MuzzleSmokeTank` leichte Panzer, `JG_MuzzleSmokeLarge` schwere Kanonen inkl. Atomkanone), startet 3–5 Frames nach dem Schuss, damit der Mündungsblitz hell bleibt. Hellgrau war auf hellem Boden unsichtbar. Gute Szene: acht-farben-2 10853 (Panzer oben rechts), Test-Patch `b5-test-apply.py` (`ZH_TEST_B5`) |
| B6 | **Licht von Explosionen** (LightPulse 65× → echtes Punktlicht pro Pixel auf Boden und Einheiten) | **fertig 2026-12-18, in `dx11` `2b1263116` (Nutzer „Passt, übernehmen“), verteilt Build 44/45**, Einzelheiten unten „B6 Stand“ |
| B7 | **Funken/Trümmer mit Glühen**, längere Glut nach Explosionen | **in `dx11` 2026-12-18, gebaut auf `haupt/fx2` `1dc717149`**, Einzelheiten unten „B7, B9–B12 Stand“ |
| B8 | **Bessere Brand-/Einschlagspuren** (TerrainScorch 47×, `EXScorch01.tga`) | **fertig 2026-12-18, in `dx11` `1b9a69c8e`, verteilt Build 42/43**, Einzelheiten unten „B8 Stand“ |
| B9 | **Mündungslicht** bei schweren Schüssen (Panzer, Artillerie) | **in `dx11` 2026-12-18, gebaut auf `haupt/fx2` `784230b4c`**, unten „B7, B9–B12 Stand“ |
| B10 | **Querschläger-Funken** an Fahrzeugen (MG, Gatling, Vulcan) | **in `dx11` 2026-12-18, gebaut auf `haupt/fx2` `b8dc95185`** (Nutzer „So lassen“) |
| B11 | **Staubfahnen** hinter fahrenden Fahrzeugen, Farbe vom Boden | **in `dx11` 2026-12-18, gebaut auf `haupt/fx2` `604985775`** |
| B12 | **Krater** unter Explosionen (nur Optik, Gelände bleibt) | **in `dx11` 2026-12-18, gebaut auf `haupt/fx2` `10d7a0972`**, braucht neue `EffectsHDZH.big` |

## Teil C — Licht, Schatten, Bild
| # | Vorhaben | aus Grafik-3b |
|---|---|---|
| C1 | Dynamisches Licht pro Pixel | **Haupt-PC, `haupt/licht`: Stufe 1 (Boden, Straßen) `93a9d1726` + Stufe 2 (Einheiten, Gebäude) `c717d5cd0` fertig, verteilt Build 34/35; Stufe 3 (B6) mit Nutzer; [[Plan/Licht-pro-Pixel]]** |
| C2 | Schattenkarten (weiche Schatten) | Stufe 1 fertig auf `haupt/schatten` `90f0b760b`, [[Plan/Schattenkarten]] |
| C3 | Umgebungsverdeckung (SSAO), Farbgebung, Schärfe | **fertig auf `haupt/grafik` `b74cba2fd`**, [[Plan/Grafik-3b]] |
| C4 | Wasser: Spiegelung, Brechung, Schaum | Schritt 7 (geplant) |
| C5 | Kantenglättung als Standard (MSAA/FXAA) | Roadmap-Wunsch |
| C6 | Grafikmenü mit allen Schaltern | Schritt 8 (geplant) |

## Teil D — Gebäudeschaden, nur Optik (Nutzer 2026-12-16)
**Entscheidung des Nutzers:** „nur schön aussehen, die Gebäudefunktion soll dennoch bestehen, bis es halt zu kaputt ist“ → Stufe 1, dazu was von Stufe 2 automatisch geht. **Keine Spieländerung:** Trefferpunkte, Schadensstufen, Besatzung, Wegfindung, Einsturz-Zeitpunkt bleiben, wie sie sind. Spiellogik-Änderungen (Löcher als Durchgang, Deckung) sind ausdrücklich nicht gewollt.

**Grundlage (geprüft 2026-12-16):** Heute tauscht ein Gebäude nur sein ganzes Modell (heil → beschädigt → schwer beschädigt → Trümmer, `MODELCONDITION_DAMAGED/REALLYDAMAGED/RUBBLE`), dazu Feuer/Rauch an festen Knochen. Den genauen Einschlagpunkt kennt die Logik in `WeaponTemplate::dealDamageInternal` (`pos`). Die Grafik liest ihn dort nur mit (Meldung an den `Drawable` des Opfers, nur bei Gebäuden), ohne Logik-Zustand oder Logik-Zufall zu berühren. Achtung: `ActiveBody::doDamageFX` hat eigene Logik-Zustände (`m_lastDamageFXDone`, `m_nextDamageFXTime`, gespeichert) — dort nichts ändern. Alles Neue nutzt Client-Zufall oder einen Hash, nie den Logik-Zufall.

| # | Vorhaben | Automatisch? | Aufwand |
|---|---|---|---|
| D1 | **Trefferspuren am Gebäude** — **fertig** (`dx11` `b6cb75f80`, Einzelheiten unten) | ja, für alle Gebäude, keine Handarbeit | mittel |
| D2 | **Brocken und Staub bei jedem Treffer** — **fertig, in `dx11` `ad75689e2`** (Nutzer 2026-12-16 „Ja, übernehmen“, Einzelheiten unten) | ja | klein bis mittel |
| D3 | **Glut und Rauch an schweren Treffern** — gebaut 2026-12-17 (Einzelheiten unten) | ja | klein |
| D4 | **Schönerer Einsturz**: Staubwalze + Staubwolke bei jedem großen Gebäude, Hochhäuser kippen beim Versinken | ja | **fertig, in dx11 fe96be034** (mit Double für zivile Gebäude) |
| D5 | **(Stufe 2, Probe) In Stücke brechen beim Einsturz**: Ein Werkzeug zerlegt die Modelle vorab automatisch in Bruchstücke (Voronoi), die fallen 2–3 s und verschwinden im Staub, dann Trümmer. Kurz und staubig, daher fallen Schwächen der automatischen Zerlegung (hohle Innenseiten) kaum auf | halb: Zerlegung automatisch, Qualität nur an Proben prüfbar | groß; erst an 3–5 häufigen Gebäuden ausprobieren, Nutzer entscheidet |
| — | Löcher in Wänden zu Lebzeiten | **nein**, braucht modellierte Innenseiten je Gebäude (Handarbeit) | nicht geplant |

**Reihenfolge:** D1 → D2/D3 → D4 → Probe D5.

### D3 Glut und Rauch (gebaut 2026-12-17, Zweig `haupt/glut`)
**Was man sieht:** Nach schweren Treffern bleibt an der Trefferstelle eine kleine Brandstelle: Flämmchen (12 s), aufsteigende Glutfunken (15 s), eine hellgraue Rauchfahne, die der Wind schräg wegträgt (20 s). Klingt von selbst aus.
**Auslöser (`spawnSmolder`, Weapon.cpp, aus `reportDamageMark`):** Feuer/Molotow 30 %; Explosion (Radius ≥ 4) oder Strahl mit Stärke ≥ 0,3: 50 %; sonst Volltreffer mit Stärke ≥ 0,45: 35 %. Client-Zufall. `placeSmolder` hält eine kleine Client-Tabelle (höchstens 48 Stellen, 3 je Gebäude, 7 Einheiten Abstand, Zeit nach Logik-Frame). Die Systeme hängen am Drawable des Gebäudes (`attachToDrawable`, lokale Matrix = Inverse der Gebäude-Matrix × Trefferrahmen): Stürzt es ein, gehen sie mit.
**Daten:** `Gebaeudeschaden.ini` JGSmolderFlame (EXfthrower02, additiv), JGSmolderEmbers (EXSpark01), JGSmolderSmoke (EXSmokePuff, Alpha). DriftVelocity wirkt in Weltrichtung, Gravity positiv steigt.
**Schalter:** `Options.ini` `Smolder`, `-smolder`/`-noSmolder`, Standard an (`m_useSmolder`).
**Befunde:** In vollen Schlachten gehen die Stellen in den Explosionen unter oder das Gebäude stürzt ohnehin ein; sichtbar werden sie an Gebäuden, die den Angriff überleben. Erste Größen zu klein, Rauch zuerst ein dunkler Klumpen (von oben sieht man eine Säule nicht) → heller, durchsichtiger, schräg vom Wind. Test-Patch `smolder-test-apply.py` (Scratchpad, nie committen): `ZH_TEST_SMOLDERAT=<Frame>` setzt Stellen auf bis zu 4 Gebäude im Bild; gute Szene tournament-city 3000 (Kaserne, Nacht), Bilder 3060/3200/3400.

### D1 Trefferspuren (fertig 2026-12-16, `dx11` `b6cb75f80`, Risse `34ae305d4`)
**Was man sieht:** An der Trefferstelle Ruß (fleckig, ausgefranster Rand), ein paar helle Flecken abgeplatzter Putz (grauer Beton) und dünne Risse. Die Spielerfarbe bleibt, nur in den Putzflecken wird sie grau. Bilder: acht-farben-2 10.800 (Kommandozentrale nach vielen Treffern), messung1 16.200.
**Schalter:** `Options.ini` `DamageMarks` (yes/no), `-damageMarks`, `-noDamageMarks`, Standard an (`TheGlobalData->m_useDamageMarks`).
**Aufbau:**
- **Logik meldet nur:** `WeaponTemplate::dealDamageInternal` (GeneralsMD `Weapon.cpp`) ruft nach `attemptDamage` `reportDamageMark`, wenn wirklich Schaden ankam, das Opfer `KINDOF_STRUCTURE` ist und der Schadenstyp Spuren hinterlässt (`damageTypeLeavesMarks`: Explosion, Panzerbrechend, Gewehr, Gatling, Flamme, Laser, Partikelstrahl, Raketen, Minen, Bomben, Molotow, Vulcan; nicht Gift, Strahlung, Heilung, Hacken usw.). Treffpunkt: Bei Detonationen (Rakete, Granate; `pos` vor dem Überschreiben mit dem Opfer-Mittelpunkt gemerkt) der nächste Punkt der Gebäude-Box; bei direkten Schüssen der Eintritt der Linie vom Schützen (halbe Höhe) in die Box, Zielpunkt gestreut über einen Hash aus Opfer-ID, Frame, Schützen-ID, Schaden. **Keine Logik-Zufallszahl, kein Logik-Zustand.** Ohne `Drawable` (headless) passiert nichts.
- **Größe/Stärke:** Radius `clamp(3, max(Primär-, Sekundär-Radius/2)·0,75, 14)`; Stärke `clamp(0,25, 0,25 + 6·Schaden/MaxLeben, 0,95)`.
- **Zeichnung:** `ObjectDrawInterface::addDamageMark` (beide `DrawModule.h`, leer), `W3DModelDraw` hält `RenderDamageMarks` (`WW3D2/damagemarks.h`, max. 16, nahe Treffer verschmelzen: Stärke +0,6·s bis 1, Radius wächst bis 1,6-fach) und setzt sie auf jedes neue Render-Objekt (`RenderObjClass::Set_Damage_Marks`, auch beim Modellwechsel heil → beschädigt). `meshrenderer.cpp` sucht sie über `Get_Container()`, nur für undurchsichtige, sofort gezeichnete Meshes; `Renderer::Set_Damage_Marks` → `D3D11Backend` lädt sie je Zeichnung in Kamera-Koordinaten nach **b4** (`render::DamageMarkConstants`), danach wieder leer.
- **Shader** `W3DMaterial.hlsl` `applyDamage` vor dem Nebel: Rauschen im Weltraum um jede Spur (steht beim Kameraschwenk still). `VSOut` hat dafür `viewPos : TEXCOORD2`.
**Prüfungen (Haupt-PC, AMD, 1280×720, `-captureFastForward`, `-mod` hdfx):**
- `-noDamageMarks` gegen `dx11` `9eeefc9e7`: **21/21 Bilder pixelgleich** aus allen 10 Prüf-Replays.
- Zwei Läufe gleich (an/an, aus/aus je 3/3), Prüf-Replays headless 10/10.
- **Mit Grafik** (dort läuft der Haken): an gegen aus gleiche Prüfsummen bis zum Aufnahmebild, acht-farben-2 119, tournament-city 132, messung1 180.
- Bildrate acht-farben-2 10.250–11.000 (Basis mit Spuren im Bild), `-fps 999`, je 3 Läufe allein: an 127/127/119, aus 109/122/136 — im Rauschen. Diese Szene begrenzt die Logik (Aufnahme-Modus rechnet je Bild einen Logik-Schritt), nicht die Grafikkarte; der Shader-Zweig läuft nur auf Meshes mit Spuren. Gemessen mit lokalem Test-Patch (`ZH_TEST_FPSLOG`, `m_averageFPS` je Sekunde in eine Datei), nicht eingecheckt.
**Befund unterwegs:** Die erste Fassung war viel zu stark (nach vielen Treffern das ganze Gebäude mit Mauermuster überzogen, Spielerfarbe grau), die zweite kaum sichtbar; die dritte ist die eingebaute. Nutzer: „passt“, nur die Risse sah man nicht.
**Risse (`34ae305d4`):** Risse aus Rauschen sind weiche, wurmige Formen (wirkten wie Dreck), egal wie breit. Jetzt **Zellkanten (Voronoi)** im Weltraum, Zellen etwa 4,5 Einheiten (`damageCellEdge`, 27 Nachbarzellen): gerade, kantige, verzweigte Linien, etwa 2 Pixel breit, fast schwarz mit heller Bruchkante, nach dem Ruß, nur in Teilen der Spur (Rauschmaske) und zur Mitte hin. Mit 2,5er-Zellen und ohne Maske war es ein Netz über das ganze Gebäude. Geprüft: aus gegen `dx11` 10/10 pixelgleich, Prüf-Replays 10/10, Bildrate 1920×1080 je 3 Läufe an 120/116/115, aus 131/115/111 — im Rauschen (auch hier begrenzt die Logik).
**Prüfungen je Schritt:** Schalter aus = pixelgleich mit vorher (Aufnahmen mit `-captureFastForward`), zwei Läufe gleich, Prüf-Replays 10/10 (beweist: Logik unberührt), Bildrate in einem großen Gefecht vorher/nachher, Bilder vorher/nachher für den Nutzer.

### D2 Brocken und Staub (fertig 2026-12-16, `dx11` `ad75689e2`)
**Was man sieht:** Kugeln/Granaten: 4–6 Splitter und ein heller Staubhauch aus der Wand, harte Geschosse (Panzerbrechend, Gatling, Vulcan) zu 60 % Funken, andere zu 25 %. Laser/Partikelstrahl: Staub und Funken. Explosionen (Schadensradius ≥ 4): 8–12 Brocken, Staubwolke, Funken; Menge und Größe wachsen mit dem Radius (0,7- bis 1,8-fach). Feuer/Molotow: nichts (D3).
**Schalter:** `Options.ini` `DamageDebris`, `-damageDebris`/`-noDamageDebris`, Standard an (`m_useDamageDebris`).
**Aufbau:** `reportDamageMark` (Weapon.cpp, aus D1) läuft jetzt, wenn Spuren **oder** Brocken an sind; bestimmt die getroffene Seite der Box (Dach, sonst die nächste Wand) und ruft `spawnDamageDebris`: Partikelsysteme per `findTemplate`/`createParticleSystem`, `setLocalTransform` mit Z-Achse aus der Wand (`VelOrthoZ` = von der Wand weg), `setBurstCountMultiplier`/`setSizeMultiplier`. Die Systeme liegen in `GameData/Judgement/ParticleSystem/Gebaeudeschaden.ini` (JGHitChips, JGHitDust, JGHitSparks, JGBlastChunks, JGBlastDust; Original-Texturen EXSmallDirtDebris, EXDirtDebris, EXSmokePuff, EXSpark01).
- **Priorität `WEAPON_EXPLOSION` (niedrigste) mit Absicht:** Bei vollem Topf löscht ein neuer Partikel nur ältere mit *niedrigerer* Stufe (`removeOldestParticles`). Mit `DEBRIS_TRAIL` hätten die Brocken Explosionspartikel verdrängen können.
- INI-Dateien für `judgement_big.py` nur Latin-1 (kein Gedankenstrich), sonst bricht der Bau ab.
**Befunde:** Erste Fassung zu klein und blass (wie die ersten Risse); Staub zuerst zu dunkel (wirkte wie Rauch) → hell 228/218/198, Deckkraft 0,45–0,55. Bilder mit Brocken weichen **überall leicht** ab, weil die neuen Partikel Client-Zufall verbrauchen und danach aller Rauch anders streut — kein Logik-Fehler (Prüfsummen gleich). Gute Prüfszene: acht-farben-2 10600/10785 (Kommandozentrale unter Beschuss); messung1-Treffer liegen unter der Spielerliste. Treffer finden: lokaler Test-Patch `ZH_TEST_D2LOG` (Bild, Bildschirmposition je Treffer), nicht eingecheckt.
**Prüfungen:** `-noDamageDebris` gegen `dx11` `34a590d2e` 8/8 pixelgleich (Standard-Satz), an/an 8/8 gleich, Logik-Prüfsummen mit Grafik an = aus = dx11 (emp-patriot 87, tournament-city 108, acht-farben-2 107, lights-out 12), Prüf-Replays 10/10.

### D4 Einsturz-Staub (fertig, in dx11 0cdc8cce4)
- Nur 12 zivile Hochhäuser (CivilianBuilding.ini) haben einen echten Einsturz-Ablauf (StructureCollapseUpdate), 6 Türme kippen (StructureToppleUpdate). Alle Fraktionsgebäude explodieren und werden sofort Trümmer — in keinem der Prüf-Replays stürzt etwas über den Ablauf ein.
- Deshalb: `Object::onDie` ruft für jedes Gebäude mit Radius ≥ 10 ohne Einsturz-Ablauf `spawnStructureDeathDust` (StructureCollapseUpdate.cpp): Staubwalze `JGCollapseDustWall` sofort (hohler Ring, rollt nach außen), Staubwolke `JGCollapseDustSettle` 40 Frames später. Größe/Menge nach Gebäuderadius (Ring-Radius per setEmissionVolumeCylinderRadius).
- Hochhäuser mit Einsturz: dieselbe Walze beim Fallbeginn, Wolke wenn unten; dazu kippen sie 4–8 Grad beim Versinken (Seite aus Hash der Objekt-ID, in der Drawable-Instanzmatrix, die der Einsturz ohnehin für Zittern/Versinken nutzt); der Trümmerhaufen steht wieder gerade.
- Nur Client-Partikel und Client-Zustand. Schalter `CollapseFX` / `-collapseFX` / `-noCollapseFX`.
- Staub erst zu hell (auf hellem Boden unsichtbar) → dunkler (160/148/128), dichter (Alpha 0,7), größer.
- Geprüft (D3+B5+D4 zusammen gegen d99f75251): Pixelsatz mit `-noSmolder -noCollapseFX` 8/8 gleich, pruef-replays 10/10, CRC mit Grafik acht-farben-2 107/107 und emp-patriot 108/108. Nutzer: „sieht gut aus übernehmen“.
- **Einsturz für zivile Gebäude ohne eigenen Ablauf, in dx11 `fe96be034`** (Nutzer im Spiel: „passt einbauen“; auf seinen Wunsch ohne Prüflauf übernommen — Replay-Prüfung beim nächsten Prüflauf nachholen) (Nutzer: „nur zivile gebäude nicht von fraktion“). Zivil = Vorlage ohne Side oder Side Civilian (alle Fraktionsgebäude haben eine Side). Beim Tod wechselt das Gebäude sofort auf Trümmer; darüber steht 75 Frames ein Client-Double (Drawable ohne Objekt, NO_SAVE, REALLY_DAMAGED-Modell), das zittert, kippt und versinkt (`updateCollapseGhosts` aus GameClient::update, `resetCollapseGhosts` aus GameClient::reset). Klicks auf ein Drawable ohne Objekt zählen überall wie Boden (alle pickDrawable-Aufrufer geprüft). Im Nebel gibt es absichtlich kein Double. Karten mit vielen zivilen Hochhäusern: Tournament City, Tournament Urban, Victory Valley, Bear Town Beatdown, Rocky Rampage, Homeland Alliance.

## Leuchtspuren mit Glow (fertig 2026-12-16, in `dx11` `d99f75251`)
**Wunsch des Nutzers:** Gattling-Stellung, Quad-Kanone, Soldaten mit Gewehr, Humvees, Gattling-Panzer: etwa jeder fünfte Schuss eine Leuchtspur, dazu „Glow-Effekt, dass sie hell erscheinen“.
**Grundlage:** Das Original hat sie schon: FXList-Baustein `Tracer` (`FXList.cpp` `TracerFXNugget`, Client-Zufall, Drawable `GenericTracer` mit `W3DTracerDraw` = `Line3DClass`), aber 0,3 breit (kaum sichtbar), 25–70 %.
**Gebaut:**
- Daten `GameData/Judgement/FXList/Leuchtspuren.txt`: `Probability=0.2`, Breite 0,45–0,55, Länge 22–30, **rot wie eine Phalanx** (Nutzer 2026-12-16 „Leuchtspuren sind ROT!“): `R:255 G:40 B:0`, Heldenstufe `R:255 G:12 B:0` — mit Blau darin wirkte es durch Glow rosa. Effekte: `WeaponFX_GenericMachineGunFire(+WithRedTracers)` (alle Gewehre, auch Scharfschützen), `TechnicalGunFire` (Humvee + Technical), `QuadCannonGunFire`/`HeroicQuadCannonGunFire`, `GattlingTankMachineGunFire(+Red)`, `GattlingCannonMachineGunFire(+Red)` (auch Overlord-/Helix-Gattling).
- `judgement_big.py`: Zeile `<FXList> Tracer <Feld>=<Wert>` (`_` = Leerzeichen); **alle FXList/*.txt zusammen in `JudgementFXList.ini`** — vorher eine Kopie je Datei, die spätere hätte die Zusätze der früheren am selben Effekt ersetzt.
- Glow: additiv (`Line3DClass::Set_Additive`), `Renderer::Set_Glow_Untextured` — **additive Zeichnungen ohne Textur leuchten sonst absichtlich nicht** (Blitz-Schein, `Glow_Pixel_Shader`). Schalter `TracerGlow`, `-noTracerGlow`.
- Reparatur: Leuchtspur flog je gezeichnetem Bild (über 30 FPS zu schnell, über das Ziel hinaus), jetzt je Logik-Schritt.
**Befunde:** Gattling-Spuren (1.200/s) sind nur ein Bild lang zu sehen wie im Original. In vollen Gefechten (acht-farben-2 10370–10445, Helix-Gattling) gehen sie zwischen Explosionen unter; zum Beurteilen Test-Wert `Probability=1` (nur lokal). Erste Abstimmung (Breite 0,9) wurde mit Glow ein dicker weißer Balken. Lokaler Test-Patch `ZH_TEST_TRLOG` (Bild + Bildschirmpunkte je Leuchtspur), nicht eingecheckt.
**Falle beim Prüfen:** Die Vergleichs-exe muss alle anderen Grafik-Zusätze gleich haben — Brocken (D2) verbrauchen Client-Zufall, darum „aus“ = `-noTracerGlow -noDamageDebris` gegen dx11 vor D2. **Falle:** PowerShell `Set-Content -Encoding utf8` schreibt ein BOM, das `judgement_big.py` als FXList-Namen liest.
**Prüfungen:** aus gegen dx11 8/8 pixelgleich, an/an 8/8, Logik-Prüfsummen mit Grafik gleich (4 Replays), Prüf-Replays 10/10.

## Partikel-Limit fest 1 Milliarde (2026-12-16, nach Replay „broken gaymeplay“)
**Meldung des Nutzers:** Flammenwand des Dragon „als würde ich mit 50 % weniger Partikeln spielen“, dazu Atomkanone ohne Mündungsfeuer („kommt einfach eine Kugel raus“), Scorpion, Raptor, Overlord, Inferno-Kanone, Atom-Raketenwerfer.
**Ursache:** In der Options.ini des Nutzers steht `MaxParticleCount = 100` (StaticGameLOD Custom). Gemessen (Test-Patch `ZH_TEST_PCOUNT`, nie committen) braucht seine große Schlacht bis 4934 gleichzeitige Partikel. Ist der Topf voll, verwirft `ParticleSystem::createParticle` neue Partikel. **Falle:** Aufnahmen (`-captureFrames`) schalten auf „Sehr hoch“ (5000) — in Prüfbildern sieht man das Problem darum nicht. Der Flammenstrahl des Kollegen war nicht schuld.
**Gebaut:** Grenze in `ParticleSys.cpp` fest 1.000.000.000 (Nutzer: „erhöhe ihn auf 1b“), die Options-Grenze (Regler, Voreinstellungen, Taste „Details runter“) gilt nicht mehr. Feld-Partikel-Grenze (`MaxFieldParticleCount`) und dynamisches LOD unverändert — Letzteres lässt unter 25 FPS weiterhin Partikel weg.
**Prüfungen:** pixelgleich 8/8 gegen vorher (dort unter 5000 Partikeln), Prüf-Replays 10/10, Logik-Prüfsummen **mit Grafik** gleich (acht-farben-2 107, emp-patriot 108 — headless entstehen keine Partikel, darum zählt nur dieser Vergleich). In `dx11` `d99f75251` (Nutzer: autonom weiterarbeiten). **Nutzer 2026-12-16 nach eigenem Test (ohne FPS-Grenze): „partikel funktioniert super alles geht wieder“** — die ganze Liste lag am Limit.

## Teil E — Partikelkanone wie im Video (Nutzer 2026-12-16)
**Vorbild:** Video „Generals Evolution – Helix-Angriff vs. Partikelkanone“ (beim Nutzer in `Downloads\Video`). Generals Evolution ist eine fremde Mod in einer anderen Engine: **nichts übernehmen** (keine Dateien, kein Code), nur das Aussehen selbst nachbauen. Nutzer: „das sieht geisteskrank gut aus“.
**Zerlegt (aus Einzelbildern):** greller Strahlkern mit breitem blauem Leuchten; waagerechte Lichtstreifen über das Bild; beim Einschlag wird die ganze Umgebung blau angestrahlt; blaue Plasma-Spur am Boden entlang des Strahlwegs; orange Explosionen an getroffenen Gebäuden; viele fliegende Trümmer und Funken; danach glühend verbrannter Boden mit brennenden Resten und Brandringen.

| Stufe | Inhalt | Hängt an |
|---|---|---|
| **E1** (gestartet 2026-12-16, Nutzer „Ja, Stufe 1 starten“) | Strahl (Kern, Leuchten), Linsenreflex, Plasma-Spur, glühender Boden; Trümmer/Glut über D2/D3 | eigene Texturen, Partikel-INI in `JudgementDaten.big`, Zeichencode |
| E2 | Einschlag beleuchtet die Umgebung (blaues Licht auf Boden und Gebäuden) | C1 Licht pro Pixel, B6 Explosionslicht |

### E1 Stand
| Teil | Wer | Stand |
|---|---|---|
| Kanonen-Texturen (Strahl, Funken, Flares) | Kollege, [[Anleitung-Kollege]] Aufgabe 45 | offen |
| **Glühender Boden + Plasma-Spur** (ein System) | Haupt-PC | **fertig, in `dx11` `34a590d2e`** (Nutzer 2026-12-16 „Ja, übernehmen“) |
| **Linsenreflex** (PostEffects, neben dem Glow) | Haupt-PC | **fertig, in `dx11` `34a590d2e`** |
| Trümmer/Staub (D2), Glut-Funken (D3) | Haupt-PC | offen |

**Glühender Boden (`W3DGroundGlow`, Core/GameEngineDevice):**
- Die Logik (`ParticleUplinkCannonUpdate`) meldet pro Frame den Bodenpunkt des Strahls über `GameClient::addGroundGlow` (wie `addScorch`), liest nichts zurück, kein Zufall. Punkte erst ab ¼ Radius Abstand oder 4 Frames; höchstens 600; Leben 30 s (900 Logik-Frames); Alter aus dem Logik-Frame → Aufnahmen wiederholbar.
- Farbe nach Alter auf der CPU: Blitz (0,25 s) → blaues Plasma (~1 s) → orange Glut (ab 0,4–2,5 s, ab 3 s langsam schwächer, Flackern) → ab 20 s ausblenden. Radius = Brandfleck-Radius (≈ 30).
- Gezeichnet wie die Brandflecken als geländetreue Gitter, aber additiv über den Material-Weg (wie die additiven Decals in `flushDecals`), damit das Leuchten sie einsammelt. Rissmuster: selbst erzeugte, kachelbare 128er-Textur (Voronoi-Kanten + Rauschen), gebaut beim Laden der Karte (sonst einmal 4 ms Ruckler beim ersten Strahl).
- Schalter: Options.ini `GroundGlow`, `-groundGlow` / `-noGroundGlow` (Standard an).
- Geprüft: an und aus 16/16 pixelgleich mit dx11 4097e9cd6 (Szenen ohne Kanone), Replays 10/10; volle Probe-Bahn ≈ 0,1 ms CPU pro Bild, leer 0,2 µs.
- **Test ohne Kanonen-Replay:** Test-Patch `glow-test-apply.py` (Scratchpad, nie committen) legt per `ZH_TEST_GLOW=<Frame>` eine künstliche Bahn durch die Bildmitte; Aufnahmen bei emp-patriot ab 3000, lights-out ab 600. Ein echtes Replay mit Kanone fehlt noch (Nutzer oder Kollege `superwaffen.rep`).

**Linsenreflex (`W3DView::addLensFlare`, `PostEffects.hlsl` `lensFlares`):**
- Die Kanone meldet pro Frame den Einschlagpunkt (Stärke = Strahlbreite); W3DView verfolgt bis zu 4 Lichter (ein: 8, aus: 12 Frames, Flackern nach Logik-Frame, aus, sobald das Licht das Bild verlässt). Gezeichnet im Composite: dünner Streifen + Saum waagerecht, Lichthof, 3 Geisterbilder durch die Bildmitte; Größen in Bildhöhen.
- **Verworfen:** Streifen aus dem Leuchtbild (Helligkeitsschwelle) — dann streifen auch große Explosionen und Mündungsfeuer grell über das Bild; Helligkeit trennt die Kanone nicht davon.
- Schalter: `LensFlare`, `-lensFlare`/`-noLensFlare`, `-lensFlareStrength <Prozent>`. Geprüft: 16/16 pixelgleich, Replays 10/10.
- **Strahlfarbe:** Reflex und frisches Plasma nehmen die `OuterColor` des Strahls (`LaserDrawInterface::getLaserOuterColor`): normale Kanone blau, **Superwaffen-General (Alexander) im Original magenta** (`SupW_ParticleUplinkCannon_OrbitalLaser` `R:255 G:0 B:255`) — magenta ist kein Fehler.
- **Kanonen-Replays** `superwaffen.rep` (Strahl wandert, feuert Frame 7622–7981) und `superwaffen-nah.rep` (fester Punkt, 7599–7958), Nutzer 2026-12-16, in `pruefluecken`, Karte **Sandbox Lite** (Nutzerkarte, muss in `Maps` liegen), Superwaffen-General. Gefechte schreiben keine Logik-Prüfsummen → Logik-Gleichheit über Bilder nach dem Effekt (9200, 11000 pixelgleich mit dx11).
- Testordner mit Build-26-Daten: `hdfx\mod26` (`EffectsHDZH.big` `774979bc…` vom eigenen Server, `JudgementDaten.big` frisch aus dem Repo).

**Regeln:** nur Grafik — Objekt-Erzeugung (OCL), Waffen, Schaden und alles, was die Logik liest, bleibt unverändert; neue Partikel nur mit Client-Zufall; jedes Teil einzeln abschaltbar, alles aus = pixelgleich.

## Vorschlag Reihenfolge (größter sichtbarer Gewinn zuerst)
1. **A2 Effekttexturen HD** + **B4 Hitzeflimmern** + **B5 Schuss-Rauch** — Explosionen sind das, was der Nutzer am meisten mag („Die Raketen sehen richtig geil aus“).
2. **C1 Licht pro Pixel** → danach **B6** Explosionslicht.
3. **A1 Modelltexturen HD** (zuerst Gebäude der Fraktionen, dann Fahrzeuge).
4. **C2 Schattenkarten**, **C3 SSAO/Farbe**.
5. **A3/A4 Normal- und Emissiv-Karten**.
6. **C4 Wasser**, **A6 UI**, **C6 Grafikmenü**.
7. **A5 Modelle** nur gezielt, nach Absprache.

## Regeln für alles
- Nur Darstellung; Spiellogik und Modelldaten, die die Logik liest (Knochen, Kollision), bleiben unverändert.
- Jeder Effekt einzeln abschaltbar; alles aus = pixelgleich mit `dx11`.
- Neue Daten als eigene `.big` neben den Originalen; fehlen sie, gilt das Original.
- Jeder Download nur mit OK des Nutzers (Datei, Quelle, Größe, SHA256).

## B8 Stand: Brandflecken (2026-12-18, Haupt-PC, in `dx11` `1b9a69c8e`, verteilt Build 42/43)
- **Wie das Spiel sie zeichnet:** `W3DScorch` legt geländetreue Gitter mit **einem** Atlas `EXScorch01` (Original 256², DXT5) über den Boden: Fleck k in der Zelle ab (k % 3, k / 3) · 1,5 Viertel, ein Viertel breit, geklemmt. Genutzt werden Fleck 0–3 (`TerrainScorch` `RANDOM`, Partikelkanone), Fleck 4 (`SHADOW_SCORCH`) nur per Name, Fleck 5 (Risse) nie. Farbe = Textur × (Gelände-Umgebung + -Licht)/2, Alpha aus der Textur. Höchstens 500 Flecken.
- **Falle:** In `EffectsHDZH.big` lag schon `Art/EffectsHD/EXScorch01.dds` vom Kollegen (512², nur doppelt). Eine zweite `.big` mit derselben Datei gewinnt **nicht**; die Datei muss **in** `EffectsHDZH.big` ersetzt werden (entpacken, ersetzen, `bigpack.py`).
- **Neu:** `scripts/renderer/effecthd/brandflecken.py` (`prep` → Real-ESRGAN auf das Alpha → `finish`): 1024², Form aus dem Alpha des Originals, viermal so scharf (Spritzer, Krümel, körnige Kante); Ruß höchstens ~88 % deckend mit Körnung, sodass der Boden durchscheint; brauner Saum; Kruste aus leicht helleren/dunkleren Platten mit stellenweise feinen Rissen (verbogenes Voronoi). Erste Versuche verworfen: ganz selbst gezeichnete Flecken (zu weich, zu künstlich), sichtbares Pflaster mit grauen Ascheplatten, undurchsichtiger schwarzer Klecks.
- **Filter:** `Begin_Scorches` nimmt mit dem anisotropen Texturfilter (Option, Standard) jetzt auch anisotrop, wie die Bodenkacheln (`e53546910`). Wirkung klein (höchstens 43 Stufen), weil die Kamera die Flecken etwa dreifach gestaucht sieht.
- **Geprüft:** `-textureFilter Bilinear` 8/8 pixelgleich mit `dx11` `950a8fad6`; mit anisotropem Filter nur tournament-city 9000 an einem Fleck (1633 Pixel, höchstens 20); Prüf-Replays 10/10 (`hdfx\modd4`). Im Spiel nah: Test-Patch `scorch-test-apply.py` (Scratchpad `scorch\`, nie committen: `ZH_TEST_SCORCH=<Frame>` setzt 8 Flecken um die Kamera; Kamera bewegt sich im Replay, also Frame knapp vor dem Aufnahme-Frame, z. B. messung1 11995/12000) + `zoom-test-apply.py`. Bilder `Plan/brandflecken-nah.png` (links alt, rechts neu, 1:1 aus 2560×1440), `Plan/brandflecken-textur.png` (oben Kollege 512, unten neu, auf Boden aus der Aufnahme).
- **Für eine Verteilung:** neue `EffectsHDZH.big` (312 Dateien, nur `EXScorch01.dds` getauscht, SHA256 `0a4a0bf3…`, Scratchpad `scorch\mod-neu`) + exe ab `1b9a69c8e`.
- **Ehrliche Einschätzung:** besser (körnig, Boden scheint durch, statt verwaschen), aber nah gestaucht kein riesiger Sprung; mehr ginge nur mit einer Detail-Textur im Shader.

## A1 Stand: HD-Modelltexturen (2026-12-17, Haupt-PC)
- **Anlass:** Nutzer: der Bulldozer sehe nah herangezoomt „extrem kaki“ aus. Der China-Bulldozer (`nvconstdoz.W3D`) hat **eine** Textur mit 256×256 (DXT1, `Textures.big` des Grundspiels) für das ganze Fahrzeug; nah oder in 4K weich und verwaschen.
- **Weg:** wie die Superwaffen-Gebäude des Kollegen: `effecthd.py prep` → Real-ESRGAN `realesrgan-x4plus` → `effecthd.py finish` (512er-Stufe aus Original + nur Feindetail) → `aufwerten_dds.py … =building_strong` (mehr Struktur, Warnfarben kräftiger; alle Stufen aus der neuen obersten, damit wirkt es auch aus normaler Entfernung weniger verwaschen) → `bigpack.py` → **`ModelleHDZH.big`** (`Art/EffectsHD/nvconstdoz.dds`, `nvconstdoz_d.dds`; SHA256 `c0983a5e…`). Das Spiel nimmt `Art/EffectsHD/<name>.dds` für jede Textur (`W3DFileSystem`, Schalter `HdEffects`), kein Code nötig. Liste: `scripts/renderer/effecthd/modelle.txt`.
- **Draußen gelassen:** `NVTreads` (kachelnde Kette, von allen China-Fahrzeugen geteilt), `Housecolor2` (geteilt).
- **Werkzeug:** Real-ESRGAN ncnn-vulkan (GitHub xinntao/Real-ESRGAN v0.2.5.0, `realesrgan-ncnn-vulkan-20220424-windows.zip`, SHA256 `abc02804…`) liegt in `C:\Users\tanki\Tools\realesrgan` (Nutzer-OK 2026-12-17). Ausgabe ist PNG; für `finish` nach 24-Bit-BMP (`x4bmp`) umwandeln.
- **Verglichen:** nah (Test-Patch `zoom-test-apply.py` im Scratchpad `dozer\`, nie committen: `ZH_TEST_ZOOM=0.35`, `ZH_TEST_FOLLOW=ChinaVehicleDozer`, MIRV-Replay Bild 9000, 2560×1440): Original / nur HD / `building` / `building_strong`. Nur HD fast unsichtbar; gewählt `building_strong`. Bilder `Plan/dozer-nah-drei.png` (links Original, Mitte `building`, rechts `building_strong`), `Plan/dozer-4k-original.png`.
- **USA-Bulldozer und GLA-Arbeiter (2026-12-18, `dx11` `950a8fad6`, verteilt Build 40/41):** USA `avconstdoz`, `avconstdoz_d`, `avconstdoz_d1` (je 256², gleicher Weg, `building_strong`). GLA-Arbeiter `zhca_uiworker.tga` (nur **64×64**, 32 Bit, Alpha = Hausfarben-Maske) → 256×256: Farbe per Detailübertragung aus Real-ESRGAN (×4), **Maske unverändert** (nur Pixel vervierfacht), kein zusätzliches Aufwerten (Haut würde orange). Bilder `Plan/dozer-usa-nah.png`, `Plan/arbeiter-nah.png` (links alt, rechts neu).
- **Falle Hausfarbe:** Texturen `zhca*` bekommen die Spielerfarbe **auf der CPU in die Pixel** (`W3DAssetManager::Recolor_Texture_One_Time`, nur 2/4 Byte je Pixel). Als DXT5-`.dds` war der Arbeiter rot statt in Spielerfarbe. Der DDS-Lader kann nur DXT (`DDSFileClass`), darum nimmt `W3DFileSystem` jetzt auch `Art/EffectsHD/<name>.tga` (Schalter `HdEffects`); Skript `scripts/renderer/effecthd/hausfarbe_tga.py` schreibt unkomprimierte 32-Bit-TGA. Ohne `.tga` im Ordner ändert sich nichts (`EffectsHDZH.big` hat nur `.dds`).
- **Geprüft:** ohne neue `.big` 8/8 pixelgleich mit `dx11` `481ebe775`, Prüf-Replays 10/10; nah im Spiel (Test-Patch `zoom-test-apply.py`, Replays MIRV Bild 6000 für USA, `acht-farben-2` Bild 3600/6000 für Arbeiter): Spielerfarbe stimmt, schärfer. `ModelleHDZH.big` mit 6 Dateien (SHA256 `a3bb8f02…`, Scratchpad `dozer\mod-neu2`).
- **Vierfache Auflösung (begonnen, nicht fertig):** Nutzer 2026-12-18: „nur schatten hinzufügen ist keine bessere auflösung … noch weiter hochpixeln?“ (das kräftige Aufwerten wirkt vor allem wie mehr Kontrast). Werkzeug `scripts/renderer/effecthd/modell4.py` (256→1024, Detailübertragung ×4, alle Stufen neu) und `hausfarbe_tga.py` Faktor 8 (Arbeiter 64→512, Real-ESRGAN zweimal) liegen **uncommittet** im Arbeitsordner der Engine; Ergebnis `ModelleHDZH.big` 4,5 MB (Scratchpad `dozer\mod-neu4`). Vergleich im Spiel wurde abgebrochen, Nutzer: „egal vergiss es lad das was fertig ist hoch“. Erst wieder aufnehmen, wenn der Nutzer es will.
- **Alle Gebäude in vierfacher Auflösung (2026-12-22, Kollege, fertig gebaut, nicht verteilt):** Nutzer „4. HD-Modelltexturen“.
  - 530 Texturen: alles, was die Gebäude von USA, China und GLA benutzen (aus INI → W3D gelesen), auch beschädigt, Schnee, Nacht, dazu die Bulldozer. 128er → 512er, 256er → 1024er, 512er → 2048er.
  - Mischung: 40 % Original vergrößert + Feindetail (behält die Körnung), 60 % Real-ESRGAN selbst, auf Farbe und Helligkeit des Originals gezogen (klare Linien, keine DXT-Klötzchen). Kachelnde Texturen werden über den Rand hinweg vergrößert (keine Naht). Zwei neue Stufen, darunter die Originalstufen: von weit weg ändert sich nichts. Superwaffen-Gebäude und Bulldozer behalten `building_strong`.
  - Draußen: reine Lichtverläufe (14), Spielerfarbe `housecolor*`, 9 Abzeichen `zhca_*` (TGA). GLA-Arbeiter bleibt wie verteilt.
  - Werkzeug und Liste: `kollege/hd-gebaeude`, `scripts/renderer/effecthd/modell4.py`, `modelle4.txt`. Archiv `ModelleHDZH.big` **230,6 MB** (vorher 1,1 MB), SHA256 `087fb5ca…`, `D:\ZH-Messung\modelle-hd\mod-neu`. Doppelte Namen in `EffectsHDZH.big` überdeckt es (später geladen); dort könnten sie beim nächsten Bau raus.
  - Geprüft: alle 34 Gebäude im Spiel nah, normal und stark beschädigt nebeneinander (Test-Szene [[Werkzeuge/bau-szene-apply.py]]): Farben, Spielerfarbe, Zäune und Flaggen richtig. Schnee, Nacht und Last: siehe unten.
  - Bilder (links Build 64, rechts neu): ![[gebaeude-4x-usa.jpg]] ![[gebaeude-4x-china.jpg]] ![[gebaeude-4x-gla.jpg]]
  - **Achtfach probiert (2026-12-22, Nutzer „höher skallieren“):** zweiter Real-ESRGAN-Durchgang an 14 Texturen, im Spiel ganz nah (1600×900, Zoom 0.35): Unterschied zu vierfach im Mittel 0,3 von 255, mit dem Auge kaum zu sehen; alle Gebäude achtfach wären etwa 920 MB statt 230 MB. Entscheidung beim Nutzer. Schneller DXT-Packer `bcenc_fast.py` (C++, 30-mal schneller, gleiche Qualität) auf demselben Zweig.
  - **Entschieden: vierfach (Nutzer 2026-12-22), zweite Fassung gilt:** `ModelleHDZH.big` 221,3 MB, 513 Dateien, SHA256 `ac474662…`, `D:\ZH-Messung\modelle-hd\mod-neu2`. Die erste (`087fb5ca…`) nicht verwenden: bei Nacht hatten Fenster der chinesischen Waffenfabrik erfundene Muster („Gesichter“). Jetzt bleiben 18 Nachtfenster-Texturen (`_n`, `_nd`, `_en`, `_fn`) wie bisher, und wo die Hochrechnung auf glatter Fläche Streifen erfindet, nimmt das Werkzeug das Original.
  - Geprüft, je 34 Gebäude: nah, Schnee, Nacht, schwer beschädigt. Schnee und Nacht in der Test-Szene nur an den Gebäuden, nicht auf einer echten Schneekarte.
  - Last (1920×1080, 3 Runden im Wechsel, [[Werkzeuge/gebaeude-last.ps1]]; nebenher lief das Spiel des Nutzers, deshalb nur der Vergleich gültig): Bildrate 63,9 → 63,1 (−1 %), Grafikspeicher 439 → 529 MB, RAM etwa 675 → 822 MB, Laden 5,6 → 5,8 s.
- **Fahrzeuge, Flugzeuge, Infanterie vierfach (2026-12-22, Kollege, nicht verteilt), dritte Fassung gilt:** `ModelleHDZH.big` **518,3 MB**, 1102 Dateien, SHA256 `cc1f66ab…`, `D:\ZH-Messung\modelle-hd\mod-neu3`.
  - **Berichtigung:** „alle Gebäude“ oben stimmte nicht. Das Suchskript hielt `Object = …` in den Bauvoraussetzungen für ein neues Objekt; Gebäude mit Voraussetzungen (Waffenfabriken, Flugplätze …) waren nur zum Teil erfasst. Jetzt nachgeholt, etwa 400 Texturen.
  - Infanterie und Abzeichen: 34 `zhca_*` als TGA, Maske der Spielerfarbe unverändert (`tga4.py`). GLA-Arbeiter bleibt wie verteilt, `zhca_pmnflag2` (24 Bit) ausgelassen.
  - Geprüft in der Test-Szene (`ZH_BAU_EINHEITEN=1`): 65 Einheiten nah, 34 Gebäude nah, Nacht, Schnee, beschädigt. 65 Einheiten auch beschädigt. **Offen:** echte große Partie. Einheiten-Szene (je 2 Runden): Bildrate 60,7 → 61,3 (gleich), Grafikspeicher 439 → 641 MB, RAM 725 → 1081 MB, Laden 5,6 → 6,1 s. Last in der Gebäude-Szene (1920×1080, je 2 Runden, World of Tanks lief mit, nur der Vergleich gilt): Bildrate 62,9 → 63,6 (gleich), Grafikspeicher 435 → 601 MB, RAM 717 → 1011 MB, Laden 5,6 → 5,9 s. Gemessen mit [[Werkzeuge/spiel-versteckt.py]] (Test-Spiel auf eigenem, unsichtbarem Desktop).
  - Bilder (links vorher, rechts neu): ![[einheiten-4x-1.jpg]] ![[einheiten-4x-2.jpg]] ![[infanterie-4x.jpg]]
- **Weiter (offen):** Modell selbst (wenige Polygone) wäre A5.

## B6 Stand: Explosionslicht (2026-12-18, Haupt-PC, in `dx11` `2b1263116`, verteilt Build 44/45)
- **Ausgangslage:** Nur 18 der 431 FXLists haben einen eigenen `LightPulse` (Radius 15–30, gelblich, 0,5 s Abklingen); 148 explosionsartige Listen leuchten gar nicht.
- **Lösung im Code, nicht in der INI** (INI-Prüfsumme bleibt, alte Replays passen): `FXList` fragt beim ersten Abspielen seine Teile (`FXNugget::addToLightInfo`) ab. Licht bekommt eine Liste **ohne** eigenen Lichtpuls, **mit** additivem Partikelsystem (Feuer, Blitz) und dazu Kamerawackeln, Brandfleck oder Name mit detonation/explosion/death/impact. Größe und Dauer nach dem stärksten Wackeln (60/70/90/130/180/250/320 Einheiten, 0,5–2,4 s). Farbe aus dem buntesten additiven System: Grün (Gift) und Blau (EMP) bleiben, weiß/warm/grau wird Feuerorange (1; 0,5; 0,12). Das Licht sitzt ein Viertel des Radius über der Explosion, sonst streift es den Boden nur. Die 18 eigenen Lichtpulse reichen ein Viertel weiter und klingen 1,5× so lange.
- **Nur Darstellung:** `TheDisplay->createLightPulse` → `W3DDynamicLight` (Client), kein Zufall, nichts aus der Logik; hinter derselben Nebel-Prüfung wie der Effekt (`doFXPos`/`doFXObj` brechen davor ab, also verrät das Licht nichts im Nebel). Schalter `Options.ini` `ExplosionLights` (Standard an), `-explosionLights` / `-noExplosionLights`.
- **Geprüft:** `-noExplosionLights` 8/8 pixelgleich mit `1b9a69c8e`; Prüf-Replays 10/10 (modd4); messung1 bis 16200 mit und ohne Licht gleich schnell (63,7 / 63,9 s, je zwei Runden).
- **Testweg:** In den Prüf-Replays schaut die Kamera fast nie auf eine Explosion. Test-Patch `ZH_TEST_FX=<Bild>` + `ZH_TEST_FX_NAMES` (Scratchpad `b6/fx-test-apply.py`, nie committen) spielt FXLists in einer Reihe vor der Kamera ab und überspringt dafür die Nebel-Prüfung.
- **Bilder** (oben aus, unten an; von links: Panzergranate, Panzertod, Giftrakete, EMP, Fass): ![[explosionslicht-nacht.png]] ![[explosionslicht-tag.png]]
- **Stärke** vom Nutzer am Bild abgenommen („Passt“).

## B7, B9–B12 Stand: fünf neue Effekte (2026-12-18, Haupt-PC, in `dx11` `10d7a0972`, Nutzer „Ja, übernehmen“)
Nutzer wählte aus 9 Vorschlägen „1. 4. 5. 6. 8 (optik)“. Alles nur Darstellung, jeder einzeln abschaltbar (Options.ini / Befehlszeile `-x` / `-noX`), Standard an.
- **B9 Mündungslicht** (`784230b4c`, Schalter `MuzzleLights`): `W3DModelDraw::doMuzzleLight` am Ende von `handleWeaponFireFX`, am fxBone sonst muzzleFlashBone. Nur schwere Schüsse: Schaden ≥ 40, oder ≥ 20 bei Nachladezeit ≥ ½ s; Radius/Dauer nach Schaden (45/0,2 s … 110/0,5 s); Farbe aus dem Feuer der FXList (`getMuzzleLightColor`). **Falle:** `WeaponTemplate::getDelayBetweenShots` zieht Logik-Zufall, wenn min ≠ max — nie aus Zeichencode; neu `getMinDelayBetweenShots()`. **Falle:** Die Mündungs-FX der Panzer haben einen eigenen LightPulse Radius 15, den `W3DDisplay::createLightPulse` als zu klein verwirft (< 2·PATHFIND_CELL_SIZE+1); deshalb zählt ein eigener Puls nicht als „schon beleuchtet“. Bild `Plan/fx-muendungslicht.png` (links aus, rechts an).
- **B7 Funken und Glut** (`1dc717149`, Schalter `ExplosionSparks`): Feuer-Explosionen (nicht Gift, EMP) mit additiven Partikeln und (Brandfleck oder Explosionsname oder Wackeln ohne eigenen Lichtpuls). Immer `JGBlastSparks`; am Boden (< 6) dazu `JGBlastGroundEmbers`, `JGBlastGroundGlow`, `JGBlastRisingEmbers`. Größe nach Wackelstufe 0,6…2,8. Bild `Plan/fx-funken-nacht.png` (oben aus, unten an).
- **B10 Querschläger** (`b8dc95185`, Schalter `RicochetSparks`): In `Weapon.cpp dealDamageInternal` nach den Trefferspuren: Schaden > 0 an Fahrzeug, Schadensart SMALL_ARMS/GATTLING/COMANCHE_VULCAN, sichtbar, 55 % (Client-Zufall): `JGRicochetSparks` (3–6) + `JGRicochetFlash` am Eintrittspunkt der Schusslinie in die Box (`damageHitPoint`, aus D1 herausgezogen, unverändert). Bild `Plan/fx-querschlaeger.png` (drei Bilder hintereinander, an).
- **B11 Staubfahnen** (`604985775`, Schalter `VehicleDust`): `Drawable::updateVehicleDust` aus `updateDrawable`: Bodenfahrzeug, Tempo ≥ 0,25/Bild, am Boden, nicht im Wasser, sichtbar; alle 2/3/5 Logikbilder je nach Tempo eine Wolke `JGVehicleDust` hinter dem Fahrzeug, Größe nach Radius; Farbe = Bodenkachel (`getTerrainColorAt`) aufgehellt, über neues `ParticleSystem::tintFromTemplate`; `setSaveable(FALSE)`. Bild `Plan/fx-staubfahne.png` (oben aus, unten an).
- **B12 Krater** (`10d7a0972`, Schalter `Craters`, wirkt nur mit `HdEffects`): Die freien Felder 6–8 des Brandfleck-Atlas `EXScorch01` malt `brandflecken.py` jetzt als Krater (Mulde mit Licht/Schatten, heller Wall, dünner Auswurf mit Brocken); Felder 0–5 bytegleich mit Build 42. `FXList::doCrater` legt bei jeder FXList mit `TerrainScorch` (außer Napalm ohne „nuke“, Molotow, Minen-Entschärfen) **vor** den Nuggets einen Krater so groß wie der Brandfleck (10…130): Brandflecken werden neueste zuerst gezeichnet, so liegt der Krater auf dem Ruß. Erste Fassung mit hellem breitem Auswurf hat den Ruß übermalt — Auswurf jetzt dünn und dunkel. Bilder `Plan/fx-krater.png` (links aus, rechts an, 2×), `Plan/fx-krater-weit.png`.
- **Daten:** neue Partikelsysteme in `GameData/Judgement/ParticleSystem/Explosionen.ini` (erzeugt von Scratchpad `fx2\explosionen_ini.py`) → **neue `JudgementDaten.big`**; Krater → **neue `EffectsHDZH.big`** (312 Dateien, nur `EXScorch01.dds` getauscht, SHA256 `39fb55cd…`, Scratchpad `fx2\mod`). Partikel-INIs sind nicht in der INI-Prüfsumme (ParticleSystemManager ohne xferCRC).
- **Geprüft** (ungesperrte exe aus `10d7a0972`): alle sechs Schalter aus (`-noExplosionLights -noMuzzleLights -noExplosionSparks -noRicochetSparks -noVehicleDust -noCraters`) 8/8 pixelgleich mit `1b9a69c8e` (= `2b1263116` mit `-noExplosionLights`); Prüf-Replays 10/10 mit `hdfx\modd4` und 10/10 mit `fx2\modp` (modd4 + neue `EffectsHDZH.big` + die neuen Partikelsysteme, alle Effekte aktiv), Zeit 140 s statt 141 s.
- **Test-Patches** (Scratchpad, nie committen): `b6\fx-test-apply.py` (FXLists vor der Kamera, `ZH_TEST_FX_HOLD=1` hält die Kamera), `fx2\fxtest.ps1`, `fx2\rico-log-apply.py` (`ZH_TEST_RICO=<Bild>` erzwingt Querschläger an allen sichtbaren Fahrzeugen).
