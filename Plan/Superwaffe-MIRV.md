# Superwaffe MIRV — „Skyfire Protocol“ (Nuklear-General)

Wunsch des Nutzers 2026-12-16: Die Atomrakete des Nuklear-Generals (Tsing Shi Tao) trifft nur einen Punkt, in großen 3v3-Partien mit verteilten Basen zu schwach. Ersatz durch den **Thermonuklearen MIRV-Silokomplex** mit der Fähigkeit **„Skyfire Protocol“**. Festgelegt im Gespräch mit dem Kollegen (Fragerunde 2026-12-16).

## Festlegungen des Nutzers
| Punkt | Entscheidung |
|---|---|
| Wer | **Nur Nuklear-General**; normales China, Panzer- und Infanterie-General behalten die alte Atomrakete |
| Gebäude | **Komplett neues 3D-Modell, baut der Haupt-PC**; Kollege fängt erst an, wenn das Modell da ist (kein Platzhalter) |
| Name | Fähigkeit „Skyfire Protocol“ (auch im Superwaffen-Timer oben rechts), Gebäude „Thermonuklearer MIRV-Silokomplex“ |
| Aufladen | **7 Minuten** (vorher 6) |
| Kosten/Bauzeit/Strom | **+50 %** gegenüber dem heutigen Atomsilo des Nuklear-Generals |
| Anzahl | **immer höchstens 1** je Spieler, unabhängig von der Superwaffen-Einstellung |
| Zielen | **4 Klicks nacheinander**: Hauptziel, dann 3 Nebenziele; Nebenziele höchstens so weit vom Hauptziel wie der **heutige Explosionsradius der Atomrakete**. Abbruch (Rechtsklick/Esc) vor dem 4. Klick: **nichts wird abgefeuert**, Waffe bleibt geladen |
| Gegner-Warnung | **keine Markierung** der Einschlagpunkte; Ansage beim Abschuss **hören alle** wie heute |
| Flug | Rakete teilt sich kurz vor dem Boden **sichtbar** (Blitz, vier Köpfe fliegen auseinander) |
| Reihenfolge | **Nebenköpfe zuerst**, dann der Hauptkopf |
| Hauptkopf | **~125 %** der heutigen Atomrakete des Nuklear-Generals (Schaden und Radius) |
| Nebenköpfe | je **die Hälfte** des Schadens der heutigen Atomrakete (Nutzer 2026-12-17, vorher ein Drittel), Radius ×0,58 |
| EMP | beim Aufprall, Ring bis **1,5× Explosionsradius**, lähmt **gegnerische Fahrzeuge und Verteidigung/Gebäude** 4 s (Infanterie und Flugzeuge nicht) |
| Strahlung | alle vier Einschläge ergeben eine zusammenhängende Zone, **1,5× so lange** wie heute; **nur eigene Einheiten** sind abgeschirmt (Verbündete nehmen Schaden) |
| Spuren | Krater + Brandflecken an allen vier Punkten (Hauptkopf groß wie heute, Nebenköpfe kleiner), dazu Glut/Brocken |
| Ton | **nur der Standard** beim Abschuss (Sirene am Ziel, übliche Meldung); die eigene Computer-Ansage ist raus (Nutzer 2026-12-17, „nur die standard will ich behalten“); vier hörbare Einschläge |
| KI | nutzt die Waffe; Hauptziel wie bisher, **Nebenziele automatisch** auf die wertvollsten Gebäude im Umkreis |

## Umsetzung (Entwurf Kollege, noch nicht begonnen)
- Daten in `JudgementDaten.big` (Nuklear-General-Objekte `Nuke_ChinaNuclearMissileLauncher`, Spezialfähigkeit, Waffen, OCL, Texte DE/EN, Ton).
- Code (hinter Schalter, logisch deterministisch): Zielen mit 4 Punkten im Steuerungsbefehl (Netzwerkbefehl braucht 4 Positionen), Abschuss mit 4 Zielen, Teilung des Geschosses, EMP-Ring nur für Fahrzeuge/Gebäude, Strahlung mit Eigentümer-Ausnahme, KI-Zielwahl, Höchstzahl 1.
- Alte Replays mit Atomraketen des Nuklear-Generals passen danach nicht mehr; alle Spieler brauchen dieselbe Version (Launcher).

## Offen
- 3D-Modell vom Haupt-PC (Name der W3D-Datei und Animationen für Öffnen/Abschuss mitteilen).

## Stand Code (Kollege 2026-12-16, Zweig `kollege/mirv` `59c5d80e6`, gepusht, Basis `kollege/fahr-ki` = Build 30)
- **Fertig, gebaut:** `OCLSpecialPower` kennt `MirvTargets`, `MirvRadius`, `MirvOCL` (INI). Abschuss: erst die Neben-OCLs, dann das Haupt-OCL. Nebenziele = geklickte Punkte (auf `MirvRadius` begrenzt); fehlen welche (KI, Skript, altes Spiel), nimmt die Logik die teuersten gegnerischen Gebäude im Umkreis (feste Reihenfolge, Mindestabstand 0,3 × Radius), sonst Punkte auf einem Kreis → **KI-Zielwahl damit erledigt**.
- Netzwerk: `MSG_DO_SPECIAL_POWER_AT_LOCATION` hängt die Nebenziele als weitere Orts-Argumente an; `GameLogicDispatch` liest sie (nur Orts-Argumente nach dem Quellobjekt) und reicht sie über `OCLSpecialPower::setPendingExtraTargets` weiter.
- Zielen: `CommandXlat` sammelt Hauptziel + Nebenziele (Klick außerhalb des Radius wird ignoriert), der Zielmodus bleibt bis zum letzten Klick an; Verlassen des Zielmodus (`InGameUI::setGUICommand`) vergisst die Klicks = **Abbruch feuert nichts**.
- Geprüft: ohne MIRV-Daten Logik-Prüfsummen aller 10 Prüf-Replays gleich wie Build 30.
- **Stand 2 (2026-12-16 spät, `a4a3b0670e`, gepusht):** Spieldaten über neuen Baustein `GameData/Judgement/Ableitungen/Mirv.txt` (Daten-Bauer kann jetzt „Kopie“ und „Aendere“ von Original-Definitionen; geänderte Original-Dateien `NukeGeneral.ini` und `CommandButton.ini` ersetzen per `-mod` das Original). Silo: 6750 $, 90 s Bauzeit, Strom −15, höchstens 1, Fähigkeit `JudgementSkyfireProtocol` (7 min). Hauptkopf 125 % Schaden und Radius, Nebenköpfe ⅓ Schaden und ⅓ Fläche (Radius × 0,58), Nebenköpfe schlagen ~1 s vor dem Hauptkopf ein. EMP-Ring (neue `EMPUpdate`-Felder `OnlyAffectEnemies`, `DoesNotAffectAirborne`): 393 bzw. 183, 4 s, nur gegnerische Fahrzeuge/Gebäude. Strahlung 45 s, neues Waffen-Flag `NOT_OWN`: nur eigene Einheiten abgeschirmt.
- **Geprüft (Prüfszene `werkzeuge/mirv-szene-apply.py`, TEST-ONLY):** automatische Nebenziele treffen die teuersten Gebäude (Scud Storm, Waffenhändler, Schwarzmarkt), Hauptkopf das Ziel; zu weit geklicktes Nebenziel genau auf 210 begrenzt; EMP lähmt feindliche Fahrzeuge ~4 s, eigener Laster frei; im Strahlungsfeld überlebt der eigene Laster mit voller Gesundheit, verbündeter und feindlicher sterben; ohne MIRV-Daten alle 10 Prüf-Replays CRC-gleich Build 30. Mit den neuen Daten weichen Replays ab (andere INI-Prüfsumme) — alle brauchen dieselbe Version.
- Nebenbefund Prüfszene: ein direkt erzeugter Overlord stürzte beim ersten Schuss in `W3DModelDraw::handleWeaponFireFX` (Rückstoß-Liste leer, `W3DModelDraw.cpp:3767`, headless). Ursache ist die Szene: Objekte erst innerhalb von `inUpdateLatch` in `GameLogic::update` erzeugen, sonst stimmt die Zählung der Rohre nicht. Im normalen Spiel kommt das nicht vor; Werkzeug `werkzeuge/dump-stelle.py` liest Crash-Dumps mit Symbolen (dbghelp aus den Windows Kits).
- **Stand 3:** Beim Zielen bleiben die schon geklickten Punkte markiert (nur beim Schützen, `InGameUI::handleRadiusCursor`, Hauptziel volle Größe, Nebenziele 0,47). Texte DE/EN über neuen Baustein `GameData/Judgement/Texte/Mirv.txt` → `Data\German|English\generals.csf` in `JudgementDaten.big` (`csf.py` liest/schreibt CSF, Rundweg byte-gleich geprüft): Timer „Skyfire Protocol“, Gebäude „Thermonuklearer MIRV-Silokomplex“, Abschuss-Knopf, Bau-Knopf, Tooltips; im Spiel geprüft (englische Texte, Label-Abfrage in der Prüfszene).
- **Stand 4:** Eigene Computer-Ansage beim Abschuss **wieder entfernt** (Nutzer 2026-12-17: zweite Stimme stört), `dx11` `9a0c8f815`, verteilt Build 36/37: kein `InitiateSound` mehr, `SoundEffects/Mirv.ini`, `Audio/jskyfire.wav` und `audio_mirv.py` gelöscht. Geprüft mit dem MIRV-Replay des Nutzers: Bilder bis zum Ende pixelgleich mit den alten Daten. Einschläge: jeder Kopf hat den normalen Atom-Effekt mit Knall (vier hörbare Einschläge).
- **Offen:** im echten Spiel prüfen: Zielen mit 4 Klicks, Markierung, Texte, Ton (Nutzer); Test im Gefecht. Teilung und Modell sind erledigt (siehe unten).

## Übergabe an den Haupt-PC (Kollege 2026-12-16)
Der Nutzer will, dass der Haupt-PC ab hier weiterarbeitet.
- **Zweig `kollege/mirv`** (`b45fde8657`, gepusht). Er baut auf `kollege/fahr-ki` auf: Fahr-KI (WIP-Commits, Schalter `PRESERVE_RETAIL_GROUP_VEHICLE_*`) plus `dx11` bis `fe96be034d`. Für einen MIRV-Zweig ohne Fahr-KI die Commits ab `59c5d80e61` („MIRV: Superwaffe mit Haupt- und Nebenzielen …“) bis `b45fde8657` auf `dx11` übernehmen (cherry-pick).
- **Code:**
  - `OCLSpecialPower` (`MirvTargets`, `MirvRadius`, `MirvOCL`, automatische Nebenziele);
  - `SpecialPowerModuleInterface::getExtraTargetCount/Radius`;
  - Netzwerkbefehl: zusätzliche Orts-Argumente in `CommandXlat::issueSpecialPowerCommand` und `GameLogicDispatch::onDoSpecialPowerAtLocation`;
  - Markierung: `InGameUI::handleRadiusCursor`;
  - `EMPUpdate`: `OnlyAffectEnemies`, `DoesNotAffectAirborne`;
  - Waffen-Flag `NOT_OWN`.
- **Daten:** `GameData/Judgement/Ableitungen/Mirv.txt`, `ObjectCreationList/Mirv.ini`, `Texte/Mirv.txt`. `judgement_big.py` kann „Kopie“/„Aendere“, Texte (CSF) und Audio (`Audio/**.wav`, derzeit keine). Die `JudgementDaten.big` ist rund 2 MB größer als ohne Texte (beide `generals.csf`).
- **Prüfen:**
  - `Werkzeuge/mirv-szene-apply.py` (TEST-ONLY, nie committen: anwenden, bauen, `git checkout -- .`).
  - Start: `ZH_FAHR_KARTE=Maps\Winding River\Winding River.map`, `ZH_MIRV_SZENE=<log>`, optional `ZH_MIRV_KLICKS=1`; dann `generalszh.exe -setCwd <Spiel> -headless -mute -mod <Ordner mit der neuen JudgementDaten.big>`.
  - Crash-Dumps lesen: `Werkzeuge/dump-stelle.py <dump> <exe> <pdb-Ordner>`.
- **Nicht im Launcher.** Noch nicht veröffentlichen, solange Teilung, Modell und der Test im echten Spiel fehlen.
- **Nächste Schritte:**
  1. 3D-Modell einsetzen (W3D-Name und Animationen im Silo-`Draw` über `Aendere Object Nuke_ChinaNuclearMissileLauncher`).
  2. Sichtbare Teilung (nur der Träger startet, über dem Ziel Blitz und Abwurf der Nebenköpfe; Flugsteuerung `NeutronMissileUpdate`, etwa 1–2 h; günstige Alternative: versetzter Start + Lichtblitz am Scheitelpunkt).
  3. Test im echten Spiel: 4 Klicks, Markierung, deutsche Texte, Ton.

## Haupt-PC übernimmt (2026-12-17): Zweig `haupt/mirv` `292f9a0b1` (gepusht, Basis `dx11` `fe96be034`)

Geprüft am Code des Kollegen, vier Befunde, alle behoben:
1. **Die KI feuerte nicht mehr.** Die Gefechts-KI (`SkirmishScripts.scb`) und Karten-Skripte rufen die Fähigkeit über den Namen
   `SuperweaponNeutronMissile`, das Silo hatte nur noch `JudgementSkyfireProtocol` (`ScriptActions.cpp` sucht das Modul per Vorlage).
   Neu: Feld `ScriptAlias` in `SpecialPower` und `Object::getSpecialPowerModuleForScript` (erst genau, dann Alias); 6 Stellen in
   `ScriptActions.cpp`, 1 in `ScriptConditions.cpp`. `Mirv.txt`: `ScriptAlias = SuperweaponNeutronMissile`. Geprüft: ein
   Computer-Atom-General mit fertigem Silo feuert sofort (Bereit-Frame springt auf die nächste Ladezeit); ohne Alias findet die
   Skript-Suche das Modul nicht.
2. **Zweig enthielt die halbe Fahr-KI.** Die 9 MIRV-Commits sauber auf `dx11` übernommen (cherry-pick, ohne Konflikt).
3. **Überschneidung mit dem Silo-Modell:** auf die Ableitungen umgestellt ([[Plan/Atomsilo-Modell]]), beide Änderungen im Block geprüft.
4. **Replays:** exe allein 10/10 gleich; neue Daten verändern alte Replays (erwartet, auch ohne Atom-General, siehe [[Technik-Fallen]]).
   Daten-Bauer: fehlt `GermanZH.big` (englische Installation), gibt es nur einen Hinweis statt Abbruch.

Nächste Schritte: Test im echten Spiel (4 Klicks, Markierung, Texte, Ton, Teilung); später eigene, kleinere Rakete für die Nebenköpfe (heute dasselbe Modell wie die alte Atomrakete).

## Sichtbare Teilung, Zeitablauf und Zielkreise (Haupt-PC 2026-12-17, in `dx11` `1cc7255bd`, verteilt in Build 32/33 `0.1.15-4a8143afe`)
Nutzer: „die secondären zuerst einschlagen lassen und 3sekunden später erst die große“, „die sekundären zielekreise kleiner
machen“, danach „passt alles, weiter machen“ → sichtbare Teilung gebaut.
- **Nur der Träger (Hauptkopf) startet.** Er stürzt wie die alte Atomrakete aus 500 senkrecht aufs Hauptziel und teilt sich
  **180 über dem Boden**: Blitz (`FXList/Mirv.ini` `JudgementMirvTeilung`: Licht, `FlashBangNormal`, Feuerring, leichtes
  Wackeln, Knall `NukeCannonWeapon`), je Nebenziel ein Nebenkopf, der seitlich herausgeworfen wird und **0,8 s** später
  einschlägt; der Hauptkopf sinkt gebremst weiter und schlägt **5,0 s nach ihnen** ein (Nutzer: „2 sekunden länger delay bis
  zum dicken“, `SplitMainTime 6200`, gemessen 150 Bilder).
- **Code:** `NeutronMissileUpdate` neue Felder `SplitWarhead`, `SplitHeight`, `SplitFX`, `SplitWarheadTime`, `SplitMainTime`,
  `SplitEndHeight`, `SplitDecalRadius`. `OCLSpecialPower` `MirvSplit = Yes`: gibt die Nebenziele über
  `NeutronMissileUpdate::setPendingSplitTargets` an den Träger, den es im selben Aufruf abfeuert (kein `MirvOCL` mehr).
  Die Bahn nach der Teilung hängt nur an der Bildnummer (seitlich 1−(1−s)², abwärts gleichmäßiger Anteil mit der
  Sturzgeschwindigkeit plus beschleunigter Anteil s²) → auf allen Rechnern und nach dem Laden gleich. Spielstand-Version 2
  speichert Nebenziele, ihre Zielkreise (nur der Besitzer sieht sie) und die Bahn. `LaunchDelay` und die 5-s-Luke sind
  wieder weg (überholt).
- **Kamera:** Mit dem Ziel in der Bildmitte sieht man bei normaler Höhe nur die untersten ~150 über dem Boden. Darum Teilung
  bei 180 und Explosion schon 30 über dem Boden ausgelöst (`HeightDieUpdate TargetHeight`, Original 100; die Explosion sitzt
  wie immer am Boden). Nebenköpfe ohne die 1-s-Sperre (`InitialDelay 0`), sie sind nach 0,8 s unten.
- **Zielkreise:** Nach dem Klick aufs Hauptziel schrumpft der Kreis am Mauszeiger auf die Wirkung eines Nebenkopfs
  (`MirvMarkRadius = 122` im Silo, auch für die Markierungen). Im echten Spiel noch nicht gesehen (Nutzer testet).
- Nebenköpfe sind **keine** vollen Atomraketen: je **½ Schaden** (Nutzer „die nebenköpfe stärker machen“, vorher ⅓; innen 1750),
  Radius × 0,58 (122 statt 210, Kreise sollen klein bleiben), Strahlung und kleiner EMP-Ring.
- **Geprüft:** Teilung 3593, Nebenköpfe 3616/3617, Hauptkopf 3706 bei 3 s bzw. 3767 bei 5 s (Ziel 900 vom Silo, Nebenziele gestreut); Bilder der
  Teilung angesehen. Speichern mitten im Flug (3600) → laden → sofort speichern: Raketen byte-gleich; geladenes Spiel schlägt
  in denselben Bildern ein. Prüf-Replays mit der exe allein 10/10.
- **Testfallen:** Atomraketen sterben über `HeightDieUpdate` (nicht `detonate()`), danach 3,5 s Explosionsablauf; Einschläge
  über `onDie` protokollieren. `onCollide` mit dem Boden bewirkt bei ihnen nichts (kein Collide-Modul), darum ruft das Ende
  der festen Bahn `detonate()`. Im Test-Patch Zielhöhe auf den Boden setzen; Kamera aufs Ziel: `ZH_TEST_SILO_LOOK` im
  Scratchpad-Patch. Spielstand aus einem **Mehrspieler-Replay** lässt sich nicht laden ([[Technik-Fallen]]), Speichertests
  mit `blitze`.

## Nebenköpfe ohne Schaden behoben (Kollege 2026-12-23, `kollege/china`)
- **Fehler:** Nach dem Aufschlag flog der tote Kopf mit seiner Fallgeschwindigkeit unter die Erde weiter. Der Schaden kommt erst bis zu 1 s später und wird in 3D ab dem Kopf gemessen, die Nebenköpfe trafen darum nichts (nur Strahlung und EMP).
- **Jetzt** bleibt der Kopf am Einschlagpunkt (`NeutronMissileUpdate::update`). Gemessen an den Nebenzielen: Strategiezentrum, Schwarzmarkt und Paladine sofort zerstört, SCUD-Sturm 4000 → 2600; vorher 0. Normale Atomrakete unverändert.
- Ändert die Logik: alle Spieler brauchen dieselbe Version. Noch nicht verteilt.
