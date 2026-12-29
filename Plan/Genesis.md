# Genesis (Fraktion mit Urzeitbestien)

Wunsch des Nutzers vom 2026-12-29: eine außergewöhnliche neue Fraktion. Aus mehreren Vorschlägen gewählt („2 klingt gut“), danach „übernimm den ganzen general bitte namen geben“. Baut: **Haupt-PC**. Die Namen hat Claude vergeben, der Nutzer kann sie ändern.

**Stand 2026-12-30 (Zweig haupt/mercer, gepusht, nicht verteilt):** Alles ist modelliert und eingebaut: zehn Einheiten, Packtier (baut und holt Nachschub), Behemoth, zwölf Gebäude, Knopfbilder, Wappen, Texte, Fähigkeiten, Forschung. Wählbar ist die Seite nur im Testbau mit `JUDGEMENT_DAZU=genesis`, nie in einer Verteilung.

## Hier geht es weiter
**Im Spiel geprüft:** Kampf der sechs ersten Bestien; alle zwölf Gebäude heil, beschädigt und fast zerstört; Auswahl im Menü; Stromanzeige; Reißer, Sturmschwinge und Wärter kommen aus ihren Gebäuden; Superwaffe: Beben zerstört Panzer, Behemoth gräbt sich aus, jagt selbst (Overlord besiegt), läuft weiter, gräbt sich wieder ein. Die Wutzeit war dabei auf 14 statt 60 Sekunden gekürzt: `jagd.sh` tötet den Jäger bei Bild 750, also nach 25 Sekunden. Die vollen 60 Sekunden sind noch ungeprüft.

**1. Noch im Spiel prüfen:**
- Packtier baut Gebäude und holt Nachschub; Rammhorn kommt aus dem Großgehege
- Rudelruf, Wachstumsschub, Schwarm, Abrichtung, alle Forschungen
- Fressen, Wachsen, Brüllen (`BeastGrowthUpdate`)
- angekettete Bestie und Turm schießen, Elektrozaun als Linie ziehen
- Soldaten schießen vom Langhals, Wärter erobert, Betäuber macht langsamer
- Schneekarte, Computergegner mit Genesis, Speichern und Laden, Mehrspieler, Balance

**2. Danach (Auftrag des Nutzers):** jedes Modell selbst ansehen und verbessern, mit `zeige.py` und im Spiel. Schon bekannt: Bei den Knopfbildern der Soldaten sind die Füße leicht abgeschnitten (`zeige.py`, `BILDER`: Abstand etwa 38, Höhe etwa 8, dann `symbole.py`).

**3. Offen:** Tierlaute (im Original gibt es keine), eigener Effekt für die Säure, Stacheln nutzen noch das Harpunenmodell des Schrottbarons. `mercer/paket.py` packt nur `JG[MX]*`: Für eine Verteilung müssen `JGN*` und `GenesisSYMB` dazu.

## Wie es gebaut ist
- Modelle: `scripts/models/genesis/`. `bestie.py` = Baukasten für Tiere, `bauten.py` und `gebaeude.py` = Gebäude, `packtier.py`, `behemoth.py`, `symbole.py` = Knopfbilder, `wappen.py`. Der Aufruf steht oben in jeder Datei. `zeige.py` macht Bilder von fertigen Modellen: `-- <Modellordner> <Zielordner> <Breite> <Proben> <Namen>`.
- Daten: `GameData/Judgement/genesis.py`, Texte in `Texte/Genesis.txt`. Der Weg je Laufrunde in `BESTIEN` ist `WEG` aus der Modelldatei, sonst rutschen die Füße.
- Engine: `BeastGrowthUpdate` (Fressen, Wachsen, Brüllen) und `RampageUpdate` (Behemoth), Anschluss in `Object::scoreTheKill`.

## Werkstatt zum Testen
Ordner `Desktop/ZH-Mercer/build-genesis` (nicht in Git, **nicht löschen**: `gen2` enthält die fertigen Modelle).
- `testexe3.sh` baut das Prüfprogramm, vorher muss alles committet sein. `messexe.sh` baut mit eigenen Messzeilen und setzt danach die genannten Dateien zurück.
- `genbig.py` packt Daten und Modelle in 10 Sekunden als `genmod/ZGenesisTest.big`. `TAUSCH='alt=>neu'` ändert einen Wert nur für den Test, danach ohne neu packen.
- `daten5.sh` = voller Datenbau (etwa 104 Sekunden, mit `JUDGEMENT_DAZU=genesis`), danach `ohne.py`, damit das kleine Paket zählt.
- `jagd.sh <ordner> <Einheit> <Feind> <zoom> [Bildabstand] [Bauten]` = Kampf mit Fotos und Leben. `kraft.sh <ordner> <Kraft> <Quelle> [Ziel]` = Fähigkeit auslösen. Immer nur ein Spiel gleichzeitig, etwa 45 Sekunden.

## Fallen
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
