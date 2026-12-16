# Judgement-Daten (eigene Spieldaten)

Stand 2026-12-16, Engine `dx11` `0b49159b7`.

## Wie es gebaut wird
- Quelle im Engine-Repo: `GameData/Judgement/`. Daraus baut `judgement_big.py` die Datei **`JudgementDaten.big`**:
  `python -I GameData/Judgement/judgement_big.py <Spielordner mit INIZH.big> build/win64/GeneralsMD/Release/JudgementDaten.big`
- **Vor jedem `release` ausführen**, damit die .big im Release-Ordner liegt ([[Anleitung-Veroeffentlichen]]); `release` bricht ab, wenn die laufende Version eine .big hat, die fehlt.
- Original-Daten von EA stehen nicht im Repo: Das Skript liest sie beim Bauen aus `INIZH.big` und `WindowZH.big` und schreibt nur die nötigen Teile neu. Gleiche Eingaben → gleiche Bytes (CRLF, sortiert), geprüft.
- Der Launcher (ab 0.0.3) startet das Spiel mit `-mod <Versionsordner>`; die .big überschreibt gleichnamige Originaldateien (`BIGFileSystem::loadMods`, overwrite).
- Inhalt:
  - `<Ordner>/*.ini` → `Data\INI\<Ordner>\Judgement<Name>.ini` (das Spiel lädt den Ordner nach der Original-INI).
  - `FXList/*.txt`: Zeilen `<FXList> <Partikelsystem>`; die Original-FXList wird mit dem Zusatz neu geschrieben (eine spätere Definition ersetzt die frühere ganz).
  - `Window\Menus\LanGameOptionsMenu.wnd` mit dem Geschwindigkeits-Regler.
- **Folgen für Prüfsummen:** FXList und Multiplayer gehen in die INI-Prüfsumme (`m_iniCRC`). Alle Spieler holen dieselbe .big über den Launcher, also kein Problem im LAN. Alte Replays zeigen „andere Version“ wie bei jedem Update. Die Spiellogik bleibt gleich (Prüf-Replays 10/10 mit und ohne .big).

## LAN-Spielgeschwindigkeit
- Gastgeber stellt im LAN-Spielmenü (Zeile unter „Startgeld“) 15–60 Takte/s ein, 30 = normal. Mitspieler sehen den Wert, können ihn nicht ändern, und müssen nach einer Änderung neu bestätigen.
- Übertragung in den Spieleinstellungen als `GS=<n>;` (nur wenn nicht 30, sonst bleibt die Zeichenkette wie vorher). Gespeichert in `Network.ini` (`GameSpeed`).
- Netz: `ConnectionManager` deckelt den Netz-Takt auf die Geschwindigkeit statt auf 30 (und weiter auf die eigene Bildraten-Grenze `-fps`). Die Bildraten-Historie (`FrameMetrics`, 30 Werte à 1 s) startet mit der Geschwindigkeit, sonst lief jede Partie die ersten ~30 s mit 30 (gemessen: vorher 1,5-fach in den ersten 26 s, danach 1,7–1,8-fach ab Start bei 54).
- `MSG_NEW_GAME` des LAN-Spiels bekommt die Geschwindigkeit als 4. Argument wie im Gefecht; das Replay spielt mit derselben Geschwindigkeit ab.
- Logik höchstens einmal je gezeichnetem Bild: Geschwindigkeit 60 braucht 60 Bilder/s (Launcher gibt `-fps 60`).
- Ohne die .big fehlt der Regler; der Gastgeber spielt dann mit 30.
- Offen: Test zu zweit über Radmin. Zwei Testspiele auf einem PC (Radmin-IP gegen Heimnetz-IP, Test-exe mit Mehrfachstart) kamen nicht zusammen („Connection timed out“), vermutlich Firewall für die neue exe.

## Startgeld
- `Multiplayer/Startgeld.ini`: 75 000, 150 000, 500 000, 1 000 000 zusätzlich zu 5 000–50 000 (Nutzerwunsch, zum Testen). Gilt in LAN und Gefecht.

## Schuss-Rauch
- `ParticleSystem/SchussRauch.ini`: `JG_MuzzleSmokeSmall` (Gewehre/MGs), `JG_MuzzleSmokeMedium` (Gatling, Vierlingskanone, Comanche/A10/Spectre). Priorität `WEAPON_EXPLOSION` (fällt bei niedriger Partikelqualität zuerst weg), Client-Zufall, keine Logik.
- Bewiesen mit knallroter Test-Variante: Bild 9600 in `messung1` zeigt sie nur mit der .big, das Geld aller Spieler gleich.
- Noch nicht mit der echten (grauen, dezenten) Variante im Spiel angesehen und mit dem Nutzer abgestimmt.

## Flammenwerfer (Kollege 2026-12-16, `kollege/effekte-hd` `9cdfc74faf`)
- `ParticleSystem/Flammenwerfer.ini`: `FlameThrowerSpray`, `FlameThrowerTrail02`, `FlamethrowerTarget` (je auch `Upgraded`) zeichnen `JGFlameExplo.tga` statt `EXexplo03.tga`. Eine spätere `ParticleSystem`-Definition gleichen Namens ändert nur die genannten Felder (`INI::parseParticleSystemDefinition` nimmt die vorhandene Vorlage). Partikelsysteme gehen nicht in die INI-Prüfsumme.
- Die Textur liegt in `EffectsHDZH.big`: `Art/EffectsHD/JGFlameExplo.dds` (Flamme 45 %), `Art/Textures/JGFlameExplo.dds` (Original, für HD aus). Werkzeug: `aufwerten_dds.py … "EXexplo03=fire_darker>JGFlameExplo"`. Damit bekommt `EXexplo03` für alle anderen Explosionen (auch die Atombombe) wieder die kräftige Fassung aus Build 22. Muster für eigene Superwaffen-Texturen.
- Mit HD aus: flammenpanzer 3750 586 Pixel um 1 Stufe anders als ohne Datei (Original-DDS aus Generals `Textures.big` statt der Zero-Hour-Textur), mit dem Auge nicht zu sehen.

## Superwaffen (Kollege 2026-12-16, `d5612abe58`)
- `ParticleSystem/Superwaffen.ini`: `NukeMushroomRing`, `ParticleUplinkCannon_Fire`, `ParticleUplinkCannon_Magma`, `ScudMissleExplosion` → `JGSWFire.tga` (EXexplo03 `fire`); `NukeMushroomExplosion`, `ScudMissleExplosionTrail` (eingefärbt) → `JGSWFireS.tga` (`fire_structure`); `NukeMushroomCloudRing`, `NukeMushroomStem`, `NukeShockwave`, `NukeShockwaveInverted` → `JGSWCloud.tga` (EXCloud01 `smoke`); `ScudMissleExplosionTrailSmoke`, `ScudMissleSmoke` → `JGSWSmoke.tga` (EXSmokNew1 `smoke`). Die Systeme gehören nur zu `FX_Nuke`, `SupW_FX_Nuke`, `WeaponFX_CINEConvoyNuke`, Scud-Sturm und Partikelkanone.

## Werkzeuge
- `Werkzeuge/pruef-replays.ps1 -Mod <ordner>` lädt die .big mit.
