# Genesis (Fraktion mit Urzeitbestien)

Wunsch des Nutzers vom 2026-12-29: eine außergewöhnliche neue Fraktion. Aus mehreren Vorschlägen gewählt („2 klingt gut“), danach „übernimm den ganzen general bitte namen geben“. Baut: **Haupt-PC**. Die Namen hat Claude vergeben, der Nutzer kann sie ändern.

**Stand 2026-12-29 (Zweig haupt/mercer, nicht verteilt, Seite noch nicht wählbar):** Sechs Bestien sind fertig modelliert, bewegt und einzeln im Spiel gegen einen Gegner geprüft: Reißer, Tyrann, Rammhorn, Bollwerk, Stachelwerfer, Säurespucker. Es fehlen: Wärter, Betäuber, Langhals, Sturmschwinge, alle Gebäude, Fressen und Wachsen, Superwaffe, Knopfbilder, Texte, Tierlaute.

## Wie es gebaut ist
- Modelle: `scripts/models/genesis/`. `bestie.py` = Baukasten (Haut aus Ketten, Gelenke, Panzerplatten, Malerei), `reisser.py` und `tyrann.py` = Zweibeiner, `vierbeiner.py` = Skelett und Gang für die anderen. Aufruf steht oben in jeder Datei; fertig mit Bildgröße 2048 und 24 Proben, etwa 1 Minute.
- Daten: `GameData/Judgement/genesis.py` (`teile(ini)`), noch **nicht** in `NEUE_GENERAELE`. Der Weg je Laufrunde in `BESTIEN` ist `WEG` aus der Modelldatei, sonst rutschen die Füße.
- Prüfen: `Werkzeuge/aod-menue-apply.py` mit `ZH_AODJAGD` (jede Einheit greift ihren Gegner an, Fotos und Leben im Protokoll).

## Fallen
- Schadensart MELEE wirkt nur gegen Soldaten: Jede Fahrzeug- und Gebäudepanzerung nimmt 0 %, und die Einheit bleibt dann einfach stehen. Die großen Tiere nehmen EXPLOSION.
- `SquishCollide` schaut nicht auf `CrushableLevel`: Damit wurde der Tyrann von einem Panzer überfahren. Nur kleine Tiere bekommen es.
- `MinimumAttackRange` an der Kanone des Tyrannen: Er läuft dann erst vom Ziel weg. Ohne wählt er nah von selbst den Biss.
- Offen: Das Prüfprogramm blieb zweimal stehen (einmal im Menü, einmal nach dem Kampf), in acht Wiederholungen mit Wächter danach nicht mehr. Ursache unbekannt, nicht an Genesis gebunden.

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
Boden bebt und reißt auf, das Urzeitmonster **Behemoth** bricht heraus, wütet etwa 45 Sekunden, gehorcht niemandem und gräbt sich wieder ein. Der Gegner kann es vorher töten.

## Offen
- Baufahrzeug, Nachschub, Strom, Flugplatz und Fähigkeiten der Ränge sind noch nicht festgelegt.
- Kosten und Werte sind vorläufig, Balance offen.
- Säure fliegt als dünne grüne Tropfen, braucht einen eigenen Effekt. Stacheln nutzen noch das Harpunenmodell des Schrottbarons.
- „Wachturm“ heißen Langhals und Turm: einer braucht einen anderen Namen.
