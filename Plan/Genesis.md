# Genesis (Fraktion mit Urzeitbestien)

Wunsch des Nutzers vom 2026-12-29: eine außergewöhnliche neue Fraktion. Aus mehreren Vorschlägen gewählt („2 klingt gut“), danach „übernimm den ganzen general bitte namen geben“. Baut: **Haupt-PC**. Die Namen hat Claude vergeben, der Nutzer kann sie ändern.

**Stand 2026-12-30 (Zweig haupt/mercer, gepusht, nicht verteilt):** Alles ist gebaut und im Spiel geprüft, auch Computergegner, Speichern/Laden und Mehrspieler. Es fehlt das Paket für die Verteilung. Wählbar ist die Seite nur im Testbau mit `JUDGEMENT_DAZU=genesis`, nie in einer Verteilung.

## Hier geht es weiter
**1. Etappe 7, Paket (noch nicht begonnen):** `scripts/models/mercer/paket.py` packt nur `JG[MX]*`, es fehlen `JGN*` (aus `build-genesis/gen2`) und `GenesisSYMB`. Die Töne kommen schon über `genesis.py` in die Daten. Danach den vollen Datenbau (`daten5.sh`, seit Tönen, Säure und Balance nicht mehr gelaufen) und das fertige Paket testen. Hochladen erst nach dem Ja des Nutzers.

**2. Balance, noch offen:** Der Computergegner Genesis ist zu stark. Nach der Anpassung in 14 Partien (Schwer, höchstens 16:40 Minuten) 3 Siege, 1 Niederlage, 10 offen, dort aber meist rund 34 zu 12 Gebäude. Zum Vergleich ChinaNukeGeneral: 2 Siege, 3 Niederlagen, 9 offen und etwa ausgeglichen. Vermutung, nicht geprüft: Trupps, Sammler (4) und Bauliste in `genesis_ki.py`, denn die Gruppenkämpfe passen (Tabelle unten).

**3. Kleinigkeiten:** Die Tierlaute hat noch niemand angehört (berechnet, nur Spektren geprüft). Großgehege, Voliere, Urschacht, Turm und Zaun haben fast zerstört keine neuen Einschläge. Übergang Stehen/Laufen/Angriff nach dem Umbau der Modelle nicht gezielt angesehen.

## Geprüft
- Packtier baut alle zwölf Gebäude und bringt etwa 600 $ je 30 Sekunden; alle Einheiten kommen heraus, der Tyrann nur mit seiner Wissenschaft
- alle fünf Wissenschaften, Fähigkeiten und drei Forschungen; Fressen, Wachsen, Brüllen; Behemoth volle 60 Sekunden
- Turm gegen Boden und Luft, Kettenbestie, Zaun als Linie, Schützen auf dem Langhals, Wärter erobert, Betäuber bremst (Tempo 0,40), Schneekarte
- Computergegner: baut, forscht, nutzt alle Fähigkeiten, Tyrann und Superwaffe
- Laden: zweimal 900 Bilder bildgleich. Mehrspieler: zwei Menschen und zwei Computergegner, 3000 Bilder, kein Mismatch

Gruppenkämpfe für 6000 $ (`arena.sh`, Mittel gegen neun Einheiten des Originals; Originalpanzer liegen bei etwa +15 bis +27): Rammhorn 39, Bollwerk 35, Säurespucker 22, Hochwacht 27, Tyrann 26, Sturmschwinge 50 (Comanche 75). Raketensoldaten schlagen alle großen Tiere.

## Wie es gebaut ist
- Modelle: `scripts/models/genesis/`. `bestie.py` = Baukasten für Tiere, `bauten.py` und `gebaeude.py` = Gebäude, `packtier.py`, `behemoth.py`, `symbole.py` = Knopfbilder, `wappen.py`. Der Aufruf steht oben in jeder Datei. `zeige.py` macht Bilder von fertigen Modellen: `-- <Modellordner> <Zielordner> <Breite> <Proben> <Namen>`.
- Daten: `GameData/Judgement/genesis.py`, Texte in `Texte/Genesis.txt`. Der Weg je Laufrunde in `BESTIEN` ist `WEG` aus der Modelldatei, sonst rutschen die Füße.
- Computergegner: `genesis_ki.py` lädt `mercer_ki.py` ein zweites Mal mit eigenen Tabellen. `BRAUCHT` gibt den Bauskripten die Voraussetzungen mit, sonst steht die Bauliste still.
- Töne: `scripts/models/genesis/laute.py` (berechnet), Ereignisse in `genesis.py` (`toene`), Säure in `teilchen`.
- Nach jedem Backen von `gebaeude.py`: `aufhellen.py <Modellordner>`, sonst sind fast zerstörte Gebäude beinahe schwarz.
- Engine: `BeastGrowthUpdate` (Fressen, Wachsen, Brüllen) und `RampageUpdate` (Behemoth), Anschluss in `Object::scoreTheKill`.

## Werkstatt zum Testen
Ordner `Desktop/ZH-Mercer/build-genesis` (nicht in Git, **nicht löschen**: `gen2` enthält die fertigen Modelle).
- `testexe3.sh` baut das Prüfprogramm, vorher muss alles committet sein. `messexe.sh` baut mit eigenen Messzeilen und setzt danach die genannten Dateien zurück.
- `genbig.py` packt Daten und Modelle in 10 Sekunden als `genmod/ZGenesisTest.big`. `TAUSCH='alt=>neu'` ändert einen Wert nur für den Test, danach ohne neu packen.
- `drehexe.sh` baut das Prüfprogramm (erst committen), `t.sh dreh/<Drehbuch>.txt` spielt ein Drehbuch ab (Befehle in `Werkzeuge/drehbuch-apply.py`), `--bild` mit Fotos.
- `kilauf.sh <Name> <Seiten> [Ende] [Saat] [Geld]` = eine Computerpartie, `kidaten.py` packt nur Bauliste und Skripte neu, `arena.sh` = Gruppenkämpfe, `netzexe.sh` = Prüfprogramm für den Mehrspieler.
- `netztest.py` nur mit `--karte "twilight flame"` (genug Plätze, eigene Ordner) und ohne `timeout`, sonst räumt es nicht auf.
- `daten5.sh` = voller Datenbau (etwa 104 Sekunden, mit `JUDGEMENT_DAZU=genesis`), danach `ohne.py`, damit das kleine Paket zählt.
- `jagd.sh <ordner> <Einheit> <Feind> <zoom> [Bildabstand] [Bauten]` = Kampf mit Fotos und Leben. `kraft.sh <ordner> <Kraft> <Quelle> [Ziel]` = Fähigkeit auslösen. Immer nur ein Spiel gleichzeitig, etwa 45 Sekunden.

## Fallen
- Ein Ziel mitten im Angriff (`aiMoveToPosition` mit `CMD_FROM_AI`) wird überschrieben: vorher `aiIdle`.
- Schadensart MELEE wirkt nur gegen Soldaten: Jede Fahrzeug- und Gebäudepanzerung nimmt 0 %, und die Einheit bleibt dann stehen. Die großen Tiere nehmen EXPLOSION.
- `SquishCollide` schaut nicht auf `CrushableLevel`: Damit wurde der Tyrann von einem Panzer überfahren. Nur kleine Tiere bekommen es.
- `MinimumAttackRange` nur mit Bedacht: Der Tyrann lief damit erst vom Ziel weg. Beim Behemoth ist sie ebenfalls heraus.
- Neue Engine-Module brauchen auch einen Eintrag in `GameMemoryInitPools_GeneralsMD.inl`, sonst Absturz beim Kartenstart.
- Festgehaltene Einheiten (`DISABLED_HELD`) werden nicht aktualisiert. Ein Modul, das dabei laufen soll, muss `getDisabledTypesToProcess` überschreiben.
- Einheiten eines Menschen verfolgen ein selbst gewähltes Ziel (`CMD_FROM_AI`) nur mit `setAllowedToChase(TRUE)`, sonst stehen sie still.
- Die Superwaffe feuert nicht ohne genug Strom (drei Bioreaktoren reichen).
- Offen: Das Prüfprogramm blieb zweimal stehen, in acht Wiederholungen danach nicht mehr. Ursache unbekannt, nicht an Genesis gebunden.

## Grundidee
Die Forschungsfirma **Genesis** hat Urzeittiere zurückgeholt und zu Waffen umgebaut. Als die Armee das Labor schließen wollte, öffnete die Leiterin **Dr. Helena Voss** die Käfige.

- **Aussehen:** echte, schwere Tiere mit Narben, angeschraubten Panzerplatten, Kabeln und Geschützen. Betonlabore, Stahlkäfige, Brutbecken. Leuchtendes in Spielerfarbe.
- **Fressen und wachsen:** Bestien fressen besiegte Soldaten und heilen sich dabei. Drei Stufen, am Modell zu sehen: Jungtier, ausgewachsen, Alphatier. Das Alphatier brüllt: Eigene Tiere in der Nähe greifen schneller an, feindliche Infanterie läuft kurz weg.
- **Stark:** Nahkampf, gegen Infanterie, lange Kämpfe. **Schwach:** Feuer, Gift, Flugzeuge, Beschuss beim Anrücken.

## Einheiten
| Name | Was es ist | Aufgabe |
|---|---|---|
| Wärter | Soldat mit Gewehr | erobert Gebäude |
| Betäuber | Soldat mit Betäubungsgewehr | macht Fahrzeuge und Soldaten langsamer |
| Reißer | Raptor-Rudel | schnell, billig, gegen Infanterie |
| Stachelwerfer | Stachelechse | schießt Stacheln auf Flugzeuge |
| Säurespucker | Echse mit Säuredrüsen | Artillerie gegen Panzer und Gebäude |
| Rammhorn | Triceratops | wirft Panzer um, bricht Mauern |
| Bollwerk | Panzerechse | hält viel aus, schützt andere |
| Wachturm | Langhals | trägt Soldaten, die von oben schießen |
| Sturmschwinge | Flugsaurier | greift Infanterie, wirft Bomben |
| Tyrann | T-Rex mit zwei Kanonen | Supereinheit, nur einer zugleich |

## Gebäude
Hauptlabor (Zentrale), Brutstation (kleine Tiere), Großgehege (schwere Tiere), Umbauhalle (Platten und Waffen, danach am Tier zu sehen), Elektrozaun, Wachturm, angekettete Bestie.

## Superwaffe „Der Ausbruch“
Boden bebt und reißt auf, das Urzeitmonster **Behemoth** bricht heraus, wütet 60 Sekunden, gehorcht niemandem und gräbt sich wieder ein. Der Gegner kann es vorher töten.
