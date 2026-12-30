# Genesis (Fraktion mit Urzeitbestien)

Wunsch des Nutzers vom 2026-12-29: eine außergewöhnliche neue Fraktion. Aus mehreren Vorschlägen gewählt („2 klingt gut“), danach „übernimm den ganzen general bitte namen geben“. Baut: **Haupt-PC**. Die Namen hat Claude vergeben, der Nutzer kann sie ändern.

**Stand 2026-12-30 (Zweig haupt/mercer, gepusht, nicht verteilt):** Alle sieben Etappen sind fertig. Das Paket liegt bereit und ist getestet, hochgeladen wird erst nach dem Ja des Nutzers. Bis dahin ist die Seite nur mit `JUDGEMENT_DAZU=genesis` im Bau.

## Wenn der Nutzer Ja sagt
1. `'genesis'` in `NEUE_GENERAELE` (`judgement_big.py`) aufnehmen, committen, pushen.
2. `judgement_big.py` bauen, dann `Werkzeuge/deutsche-texte.py` mit der laufenden Version (die deutsche `generals.csf` fehlt sonst).
3. `py scripts/models/genesis/paket.py build-genesis/gen2 build-genesis/GenesisSYMB.tga GenesisZH.big` ergibt `GenesisZH.big` (128 MB) und `GenesisZH2.big` (14 MB). Damit sind es 37 `.big` statt 35.
4. exe **mit Launcher-Sperre** aus `haupt/mercer` bauen, sie muss neu sein (Wachsen, Behemoth). Weiter nach [[Anleitung-Veroeffentlichen]].

Der geprüfte Stand liegt in `build-genesis/paket`: `neu` (alle 37 `.big`), `alt` (Build 98), `exe` (sauberes Programm ohne Sperre). Die übrigen `.big` sind Hardlinks auf die Installation des Nutzers: nie an Ort und Stelle ändern, nur ersetzen.

**Noch offen:** Die Tierlaute hat noch niemand angehört (berechnet, nur Spektren geprüft). Großgehege, Voliere, Urschacht, Turm und Zaun haben fast zerstört keine neuen Einschläge.

## Geprüft
- Packtier baut alle zwölf Gebäude und bringt etwa 600 $ je 30 Sekunden; alle Einheiten kommen heraus, der Tyrann nur mit seiner Wissenschaft
- alle fünf Wissenschaften, Fähigkeiten und drei Forschungen; Fressen, Wachsen, Brüllen; Behemoth volle 60 Sekunden
- Turm gegen Boden und Luft, Kettenbestie, Zaun als Linie, Schützen auf dem Langhals, Wärter erobert, Betäuber bremst (Tempo 0,40), Schneekarte
- Computergegner: baut, forscht, nutzt alle Fähigkeiten, Tyrann und Superwaffe
- Laden: zweimal 900 Bilder bildgleich. Mehrspieler: zwei Menschen und zwei Computergegner, 3000 Bilder, kein Mismatch

- Paket gegen Build 98: bei den anderen Seiten keine Zeile geändert oder entfernt, vier Partien ohne Genesis Ereignis für Ereignis gleich. Mit Genesis: Computerpartien, Laden (900 von 900 Bildern), Mehrspieler (kein Mismatch), Replay im sauberen Programm

**Computer gegen Computer** (Schwer, 14 Partien bis zur Entscheidung): 7 Siege, 4 Niederlagen, 3 offen; vorher 11 zu 2. Zum Vergleich ChinaNukeGeneral 5 zu 8. Gebäudezahlen täuschen: Genesis baut viele billige, in Dollar gleich viel. Was es ausmachte: das Geldgeschenk des Ausbau-Skripts (4000 $ je Außenlager, jetzt 2000 $).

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
- `kilauf.sh <Name> <Seiten> [Ende] [Saat] [Geld]` = eine Computerpartie, `kidaten.py` packt nur Bauliste und Skripte neu, `arena.sh` = Gruppenkämpfe, `liga2.sh` = Liga, danach `tausch.sh`, `verlauf.py` (Ausgaben je 5 Minuten) und `jeeinheit.py` (Schaden je Dollar), `zeigki.py <Muster>` = Skripte des Computergegners lesbar, `netzexe.sh` = Prüfprogramm für den Mehrspieler.
- `netztest.py` nur mit `--karte "twilight flame"` (genug Plätze, eigene Ordner) und ohne `timeout`, sonst räumt es nicht auf.
- `daten5.sh` = voller Datenbau (etwa 104 Sekunden, mit `JUDGEMENT_DAZU=genesis`), danach `ohne.py`, damit das kleine Paket zählt.
- `jagd.sh <ordner> <Einheit> <Feind> <zoom> [Bildabstand] [Bauten]` = Kampf mit Fotos und Leben. `kraft.sh <ordner> <Kraft> <Quelle> [Ziel]` = Fähigkeit auslösen. Immer nur ein Spiel gleichzeitig, etwa 45 Sekunden.

## Fallen
- Das Wachhaus braucht absichtlich kein Kraftwerk, und die ersten Trupps sind reines Fußvolk: Der Giftgeneral setzt nach 30 Sekunden Rebellen in die Basis, und solange Feinde dort stehen, baut der Computer nichts. Ohne Soldaten stand Genesis für immer still.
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
