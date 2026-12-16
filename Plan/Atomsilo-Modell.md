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
