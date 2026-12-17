# Neues Atomsilo-Modell (Atom-General)

Quelle: `C:\Users\tanki\Downloads\MIRV_Silo_Complex.glb` (three.js-Export, 451 Knoten, 243 Netze, 36 Materialien, 6 PNG-Texturen, Animation `Hatch_Open` = zwei Lukenhälften fahren seitlich auseinander) und Video `Downloads\Video\Chinese MIRV silo 3D model.mp4` (6 s: Luke öffnet, grün leuchtender Schacht, Dampf, weiße Blinklichter).

## Entscheidungen des Nutzers (2026-12-17)
- **Nur der Atom-General** bekommt das neue Silo; China, Panzer- und Infanterie-General behalten das alte.
- **Gleich groß** wie das alte Silo.
- **Hitbox an das Modell anpassen** („mir egal hauptsache die hitbox wird angepasst“) → Geometrie ändert sich, **das ist eine Logik-Änderung**: alte Replays mit Atom-General-Silo laufen auseinander, alle Spieler brauchen denselben Stand. Wie beim Retail-Schalter dokumentieren und messen.
- **Rakete:** zuerst die alte Rakete aus dem neuen Schacht; **später eigene Rakete** im Stil des Modells als eigener Schritt.
- **Luke offen, wenn die Waffe bereit ist**, schließt nach dem Abschuss.
- **Teamfarbe:** die roten Balken auf den Luken; gelb-schwarze Warnstreifen bleiben.
- **Eigene Schadensstufen** (beschädigt, schwer beschädigt, Trümmer) aus dem Modell.
- **Extras:** grünes Leuchten im Schacht (Glow), Dampf beim Öffnen, weiße Blinklichter beim Öffnen, Bauanimation wie Originalgebäude.
- **Neuer Luken-Ton** (schwerer Hydraulik-/Metallton aus den Spieldateien).
- **Vorschau:** Test-exe starten, Nutzer baut das Silo selbst.

## Weg
1. Altes Silo des Atom-Generals untersuchen (Objekt, Modelle, Zustände, Animationen, Geometrie).
2. Werkzeug GLB → W3D schreiben (gibt es noch nicht): Netze, Materialien, Texturen (→ DDS/TGA), Knoten-Hierarchie, Animation (HLod + Hierarchie + Animation).
3. Modell zuschneiden auf die Plattform, auf die alte Größe skalieren, Teamfarbe, Schadensstufen, Trümmer.
4. INI nur für den Atom-General: Modell-Zustände, Luke-Zustände, Effekte, Ton, Geometrie.
5. Test-exe für den Nutzer; danach Logik-Messung und Doku.

## Stand 2026-12-16 spät (angehalten auf Wunsch des Nutzers)

- Werkzeuge fertig und hochgeladen in haupt/glut 20746c441 (scripts/models: w3dlib, gltf, pngtga, mirv_silo).
- mirv_silo.py baut 9 Modelle (JGMIRV, _A2, _A3, je D und E) und 8 Texturen. Der Schacht wird
  über die Sortierstufen nach dem Gelände gezeichnet (Wand Stufe 3 mit Tiefentest ALWAYS, Deko 2, Rest 1).
  Im Spiel ist das noch NICHT geprüft.
- Offen: judgement_big.py um Binär-Dateien (Art\W3D, Art\Textures) und den Ersatz des Silo-Blocks
  in Data\INI\Object\NukeGeneral.ini erweitern; GLB dauerhaft ablegen (liegt nur in Downloads);
  INI-Block (Modelle, Knochen, Hitbox, Effekte, Luken-Ton); erster Test im Spiel.
- Im Spiel ist noch nichts davon, dx11 bleibt fe96be034.

## Stand 2026-12-17: im Spiel, zusammen mit dem MIRV auf `haupt/mirv` (zuletzt `3ac44d999`, gepusht, noch nicht in `dx11`)

- Nutzer nach dem Probespielen: „sieht verdammt geil aus“.
- **Daten über den Weg des Kollegen** (Ableitungen, wie [[Plan/Superwaffe-MIRV]]), nicht mehr über einen eigenen
  `Objekte/`-Ordner: Beide schrieben sonst `Data\INI\Object\NukeGeneral.ini`, die spätere hätte gewonnen.
  - `GameData/Judgement/Ableitungen/Atomsilo.txt`: `Aendere Object Nuke_ChinaNuclearMissileLauncher` mit
    `Entferne ModuleTag_01` (altes Modell), `Entferne ModuleTag_05` (alte Blinklichter),
    `Anhaengen Atomsilo-Zeichnen.ini` (neues Zeichen-Modul `ModuleTag_JG01`), Luken-Ton, Geometrie 38,5 / 64,5 / 30.
  - Neue Befehle im Daten-Bauer: „Entferne <ModuleTag>“, „Anhaengen <Datei>“. Mehrere Aendere derselben
    Definition wirken nacheinander (Dateinamen-Reihenfolge, `Atomsilo.txt` vor `Mirv.txt`); Kopie liest das Original.
  - `Modelle/MIRV_Silo_Complex.glb` → `Art\W3D\JGMIRV*.w3d` und `Art\Textures\JGMirv*.tga` (`scripts/models/mirv_silo.py`;
    die alte Rakete kommt aus `NBNMissle_A2.W3D` in `ZH_Generals\W3D.big`), Luken-Ton `jgsilo*.wav` (`mirv_sound.py`).
  - Effekte: `ParticleSystem/Atomsilo.ini` (Blinklicht, grünes Leuchten), `FXList/Atomsilo.ini`, `SoundEffects/Atomsilo.ini`.
- **Im Spiel geprüft** (acht-farben-2, Test-Patch): geschlossen, Luken auf mit grünem Leuchten und Dampf, alte Rakete fährt hoch,
  Abschuss, Schließen, Stufen D (Ruß) und E (Rauch), Teamfarbe auf den Lukenbalken, Blinklichter.
- **Logik:** Die exe allein ist gleich (Prüf-Replays 10/10 mit nur `EffectsHDZH.big`). Mit den neuen Daten weichen alte
  Replays ab, auch solche ohne Atom-General ([[Technik-Fallen]] „Neuer Name in den Daten“). Zwei Läufe mit denselben
  Daten sind gleich (10/10 dieselben Kennzahlen) → alle Spieler brauchen dieselbe `JudgementDaten.big`.
- **Offen:** eigene Rakete (Nutzer: „später eigene Rakete“); Trümmerstufe mit fehlenden Teilen; Schacht-Darstellung mit
  Einheiten davor ansehen.
