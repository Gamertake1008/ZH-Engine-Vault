# Etappe 5 — Logik (Plan)

Angelegt vom Kollegen 2026-12-14 nach dem Auftrag des Nutzers: „jetzt gehen wir die Logik an. Schritt für Schritt, mehr Kerne anstelle 1 Kern“.

## Grundregel
Lockstep: Jeder PC rechnet **bitgleich**. Jeder Schritt muss die Logik-Kennzahlen aller Prüf-Replays unverändert lassen (Tabelle in [[Plan/64-Bit]]), und `messung1-neu` muss ohne `-ignoreReplaySyncErrors` bis zum Ende laufen. Das gilt für x86 und x64. Ein Schritt, der das Ergebnis ändert, ist falsch, auch wenn er schneller ist.

## Messung (2026-12-14, `messung1-neu`, 33:54 Spielzeit = 61.031 Ticks, headless, Zeitmess-Test-Patch, RTX-3060-PC)
| | x86 | x64 |
|---|---|---|
| Laufzeit gesamt | 715 s | 692 s |
| Logik je Tick, Mittel / Median | 11,7 / 3,8 ms | 11,3 / 3,6 ms |
| 95 % / 99 % / Höchstwert | 30 / 209 / 1436 ms | 29 / 208 / 1324 ms (Laden) |
| Wegfindung (Anteil Logik) | 65 % | 66 % |
| Objekt-Updates | 26 % | 25 % (davon `AIUpdateInterface` 11 %) |
| Partition (quer) | 12 % | 11 % |
| Skripte / AIPlayer | 2,5 % / 1,3 % | 2,6 % / 1,3 % |

- x64 ist etwa 3 % schneller als x86.
- **Die Ruckler sind fast nur Wegfindung:** 2.890 Ticks über 33 ms (davon 2.203 über 100 ms). In diesen Ticks sind **96–97 % Wegfindung**.
- **Eine einzelne Pfadsuche dauert bis 592 ms** (`findPath`, Schnitt 7,4 ms bei 53.558 Aufrufen; `findClosestPath` bis 45 ms). Die schlimmsten Ticks (bis 614 ms) sind also **eine** Suche, nicht viele.
- Folge: Mehrere Suchen gleichzeitig auf mehrere Kerne zu verteilen hilft gegen den Durchschnitt, aber **nicht** gegen die schlimmsten Ruckler. Dagegen hilft nur, die einzelne Suche schneller zu machen.

## Code-Lage (Analyse 2026-12-14)
- Pfad-Anfragen laufen über eine Warteschlange (`Pathfinder::queueForPath`, 512 Plätze), abgearbeitet einmal je Tick in `processPathfindQueue`, bis 5.000 Zellen verbraucht sind (Zähler fließt in die Kennzahl).
- Die Suche schreibt ihre Zwischenstände **in das gemeinsame Gitter** (`PathfindCell::m_info` aus einem globalen Vorrat von 30.000 Einträgen, Open/Closed-Listen, `m_isTunneling`, `m_ignoreObstacleID`, Zonen-Flags, `m_blockedByAlly`). Ergebnisse werden sofort angewendet (`updateGoal`, `moveAllies`), und die nächste Suche sieht das. → So wie der Code ist, kann man Suchen **nicht** einfach parallel laufen lassen.
- Die Open-Liste ist eine sortierte Liste mit Einfügen durch Durchlaufen (bis 5.000 Einträge) → bei großen Suchen quadratisch. Wahrscheinlich die Ursache der 600-ms-Suchen (prüfen).
- Objekt-Updates: ein globaler Zufallsgenerator, IDs fortlaufend, Schaden sofort, Reihenfolge aus dem Heap. → **Nicht** sinnvoll parallelisierbar.
- Es gibt im Logik-Code keine Threads, keinen Job-Mechanismus. Werkzeug zum Prüfen: `ReplaySimulation` kann Replays in mehreren Prozessen gleichzeitig prüfen.

## Schritte
**Entscheidung Nutzer 2026-12-14:** L1 nach zwei Teilen (−24 % Gesamtzeit, Spitzen halbiert) vorerst ruhen lassen und mit den nächsten Schritten weitermachen (L2, L3 …); **ganz am Ende weiter optimieren** (Rest von L1; eine nicht bitgleiche, deutlich schnellere Wegfindung wäre eine eigene Grundsatzentscheidung des Nutzers). Schätzung des Kollegen, bitgleich noch erreichbar: L1-Rest 10–20 %, Mehrkern 25–35 % weniger Logikzeit; nicht bitgleich 5–10× schnellere Wegfindung.

Jeder Schritt: eigener Zweig `kollege/logik-<n>`, messen vorher/nachher mit `messung1-neu`, Kennzahlen aller Prüf-Replays gleich, dann Nutzer fragen.

- [x] **L0 Messen** (oben)
- [ ] **L1 Eine Pfadsuche schneller, ein Kern** — Stand 2026-12-14 (Kollege, `kollege/logik-1` `307e40f37`, gepusht):
  - Zähllauf: offene Liste höchstens 1.079 lang, 262 Mio. Einfügungen mit Schnitt 31 Schritten. **Hauptursache der langen Suchen ist nicht die Liste**, sondern 3.755 Suchen, die 20.000–30.000 Zellen durchgehen (fast der ganze Vorrat von 30.000), etwa 20 µs je Zelle (vermutlich unerreichbare Ziele; pro Nachbarzelle `validMovementPosition` + `checkForMovement`).
  - Erster Teil erledigt: **Kosten-Index für die offene Liste** (`PathfindOpenIndex`, 16-Bit-Kosten → letzte Zelle je Kosten + dreistufige Bitmaske). Gleiche Liste, gleiche Reihenfolge. Bitgleich: 10 Prüf-Replays x86 und x64 gleiche Kennzahlen, `messung1-neu` ohne Mismatch (x64 und x86). **x64 headless `messung1-neu`: 564 s → 506 s (−10 %).**
  - Profil (2026-12-14, eigener Stichproben-Profiler `D:\ZH-Messung\werkzeuge\stichprobe.py`, ohne Adminrechte; WPR braucht Admin): **53 % der Logik in `examineCellsCallback`**. Jede ausgebaute Zelle geht die gerade Linie bis zum Ziel ab (`iterateCellsAlongLine`), alle Linien treffen sich am Ziel. Selbstzeit: `checkForMovement` 23 %, `examineCellsCallback` 11 %, `costToGoal` 11 % (Speicherzugriffe), `clipIsPassable` 5 %. `computeAttackPath` 31 % inklusiv.
  - Zweiter Teil erledigt (`0bef2e76c`): **`checkForMovement` je Zelle für eine Suche merken** (`MovementCacheScope` in `internalFindPath`). Während einer Suche schreibt nichts die Einheiten-Marken des Gitters (nur `updateGoal`/`updatePos`/`remove*`, außerhalb). Bitgleich: 10 Prüf-Replays x86/x64, `messung1-neu` ohne Mismatch. **x64 504 → 428 s, x86 565 → 452 s. Mit Teil 1 zusammen: x64 564 → 428 s (−24 %).**
  - Spitzen nachgemessen (Zeitmess-Patch, x64, `messung1-neu`, je Tick, vorher `D:\ZH-Messung\logik1\x64.csv` → L1 `D:\ZH-Messung\logik2\x64-l1b.csv`): Logik je Tick Mittel 11,3 → **7,3 ms (−36 %)**, Median 3,6 → 2,7, 95 % 29 → 17, 99 % 208 → **127**, 99,9 % 227 → 140, Höchstwert 617 → **276 ms**. Ticks über 33 ms 2.889 → 2.466, über 100 ms 2.202 → 1.539, über 250 ms 19 → 1. Schlimmster Tick 45559: 617 → 185 ms. **Die Spitzen sind etwa halbiert, aber noch 1.539 Ticks über 100 ms** (= sichtbare Ruckler).
  - Offen in L1: dieselbe Merk-Hilfe auch in `findClosestPath`/`findAttackPath`; die Linien selbst (bitgleich schwer).
  - Alter Plantext: — herausfinden, warum einzelne Suchen 600 ms brauchen; Open-Liste als Heap mit **genau derselben** Reihenfolge bei Gleichstand (Kosten, dann Einfügereihenfolge) und derselben 5.000er-Grenze. Ziel: die Ruckler. Ergebnis bitgleich.
- [x] **L2 Suchzustand aus dem Gitter lösen, ein Kern** — Entwurf Kollege 2026-12-14:
  - Ziel: Während einer Suche schreibt die Suche **nichts** mehr ins gemeinsame Gitter. Alles, was sie schreibt, liegt in einem `PathfindSearchContext`. Dann können in L3 mehrere Suchen gleichzeitig mit je eigenem Kontext laufen.
  - Bestand (Zugriffe in `AIPathfind.cpp`): fast alles läuft über Methoden von `PathfindCell` (`allocateInfo` 28, `releaseInfo` 82, `getXIndex` 43, `getOpen`/`getClosed` je 26, Listen 51, Kosten 38, Eltern 22), dazu `m_isTunneling` 46, `m_ignoreObstacleID` 12, Aufräumen 48, Zonen-Durchlass-Marken 19, `setBlockedByAlly` 8. Die Aufrufstellen bleiben; geändert werden die Methoden dahinter.
  - Teilschritte, **jeder einzeln bitgleich geprüft** (10 Prüf-Replays x86/x64, `messung1-neu` ohne Mismatch):
    - **L2a** Zellen kennen ihre eigene Position und eine laufende Nummer (heute steht die Position nur in der Zellinfo). Voraussetzung für Kontext-Arrays je Zelle.
    - **L2b** Such-Kontext-Objekt: offene/geschlossene Liste samt Index, `m_isTunneling`, `m_ignoreObstacleID`, Zellzähler. Endwerte werden in die Pathfinder-Felder zurückgeschrieben (stehen in der Kennzahl).
    - **L2c** Zonen-Durchlass-Marken (`clearPassableFlags`/`setPassable`/`isPassable`) als Bitfeld im Kontext.
    - **L2d** `blockedByAlly` im Kontext.
    - **Stand 2026-12-14 (Branch `kollege/logik-2`, gepusht):** L2a `83a6cabdc`, L2b `0e5850fa9`, L2c `69aea9ca3`, L2d `62475d98f`. Jeder Schritt einzeln geprüft: 10 Replays × x86/x64 Kennzahlen gleich (20/20), messung1-neu ohne `-ignoreReplaySyncErrors` auf beiden bis 33:54 ohne Mismatch.
    - **Fund bei L2a (Original-Eigenheit):** `getMoveAwayFromPath` verschiebt `startPos.x` zweimal (y war gemeint); die Startzelle bekommt so eine Zellinfo mit x+1, und die Suche rechnet damit weiter. Deshalb antwortet `getXIndex`/`getYIndex` bei Zellen mit Info weiter aus der Info, sonst aus der eigenen Position. Erst so bitgleich (vorher 3 von 10 Replays abweichend).
    - L2b ohne Rückschreiben gelöst: Pathfinder hält genau einen Kontext, `search()` gibt ihn zurück; die Felder stehen dort, die Kennzahl liest sie über `search()`. L2c als ein Byte je Zonenblock (gleiche Grenzprüfungen). L2d: Marke bleibt an der Zelle (spätere Suchen lesen sie), aber Schreiben/Lesen läuft über den Kontext.
    - **L2e** Zellinfo teilen: Suchfelder (Kosten, Eltern, offen/geschlossen, Listenzeiger) in ein Kontext-Array je Zelle mit Generationsnummer; dauerhafte Felder (Ziel-/Positions-Einheit, Hindernis) bleiben im Vorrat. **Fallen:** Der Vorrat von 30.000 begrenzt die Suche (Grenze = 30.000 minus dauerhaft belegte Infos, muss exakt gleich enden); Zellen mit dauerhafter Info tragen alte Suchwerte weiter (`hasInfo()` ist dort schon wahr) — wo der Code solche alten Werte liest, muss der Kontext sie genauso liefern.
    - **L2e fertig 2026-12-14 (`c367a51ab`, gepusht):** anders gelöst als oben entworfen: keine Teilung der Zellinfo, sondern eine **Überlagerung je Suche** (`PathfindInfoOverlay`): erste Berührung kopiert die Gitter-Info, neue Infos aus eigenem Vorrat, der freie Gitter-Vorrat wird mitgezählt (gleiche Erschöpfung), `apply()` schreibt am Suchende zurück (erst freigeben, dann belegen, Verweise auf Gitter-Infos umsetzen). Zellnummer aus der Adresse (Boden-Block + Ebenen-Blöcke), kein Feld in der Zelle.
      - **Messung:** jede Überlagerungs-Abfrage in den Zugriffen kostet ~10 % der Wegfindung, auch ohne aktive Überlagerung (L2d 509 s, ohne Abfrage 519 s, Abfrage als Aufruf 563 s; Ursache: `costToGoal` 107 → 797 Byte, Registersicherung wegen möglicher Aufrufe). Deshalb **Bauschalter `PATHFIND_INFO_OVERLAY` (0)**; für L3 einschalten (dann sucht der Haupt-Thread kaum noch selbst).
      - **Geprüft:** ohne Überlagerung 20/20 und messung1-neu x64/x86 ohne Mismatch, gleich schnell wie L2d (454/460 s); mit Überlagerung (gebaut mit 1, `ZH_PATHFIND_OVERLAY=1`) 20/20 und messung1-neu x64/x86 ohne Mismatch. Test-Zähler (`l2e-test-apply.py`): 0 Verweise auf freigegebene Infos, 0 nicht geleerte Listen, Vorrat immer gleich, max. 28.953 berührte Zellen je Suche.
      - Nebenbei: Zähler `s_shiftedCount` für Infos mit verschobener Position (nur die x/y-Eigenheit); solange 0, antwortet `getXIndex` ohne Info.
  - Danach ist das Gitter während einer Suche nur noch Lesestoff → L3.
  - Alter Plantext: — Zwischenstände einer Suche (Zellinfos, Listen, Flags, Zähler) in einen eigenen `SearchContext`. Vorrats-Grenze, Reihenfolge und Endwerte bleiben exakt. Ohne Threads; Voraussetzung für L3.
- [ ] **L3 Mehrkern: Pfadsuchen auf Arbeits-Threads** — Arbeiter rechnen die nächsten Anfragen der Warteschlange vorab (ohne etwas zu verändern, mit Liste dessen, was sie gelesen haben). Der Haupt-Thread wendet in Warteschlangen-Reihenfolge an und nimmt ein vorab gerechnetes Ergebnis nur, wenn sich seither nichts Gelesenes geändert hat; sonst rechnet er neu. Die 5.000er-Grenze zählt der Haupt-Thread. Fallen: FPU-Modus je Thread (`setFPMode`), Speicher-Vorrat mit globaler Sperre, Debug-Ausgaben.
  - **Machbarkeitsmessung L3a (Kollege 2026-12-14, Test-Patch `l3-mess-apply.py`, Auswertung `l3-auswertung.py`, Daten `D:\ZH-Messung\l3`):** jedes `doPathfind` der Warteschlange lief in einer eigenen Überlagerung (wie ein Arbeiter), gemessen: Dauer je Eintrag, gelesene Zellen, Konflikte mit Schreibvorgängen früherer Einträge im selben Frame. Bitgleich (messung1-neu ohne Mismatch, tournament-city/acht-farben-2 Kennzahl gleich).
    - **Ergebnis: L3 wie geplant lohnt nicht.** messung1-neu: 66.007 Einträge, 426 s; nur 29 % der Zeit in Frames mit ≥ 2 Einträgen; Obergrenze mit 8 Kernen **1,01×** (ohne Konflikte), mit Neuberechnung der Konflikt-Einträge 0,98×. tournament-city 1,12× / 0,94×, acht-farben-2 1,27× / 0,95×. Konflikte: 12 % der Einträge (meist Zellinfo, 3,7 % Einheit-Ziel/Position, 3,4 % blockedByAlly).
    - **Grund:** Die 5.000-Zellen-Grenze je Frame lässt in schweren Frames genau **eine** große Suche laufen (schwerste Frames: je 1 Eintrag, 250–308 ms). Die Zeit steckt in einzelnen Suchen, nicht in vielen.
    - In einer großen Suche läuft für jede ausgebaute Zelle `iterateCellsAlongLine` bis zum Ziel und geht durch Zellen weiter, die schon mit besseren Kosten auf einer Liste stehen — Hauptkosten, streng nacheinander.
    - **Entscheidung Nutzer 2026-12-14: große Suche bitgleich beschleunigen** (statt Mehrkern über Einträge).
  - **Große Suche (Kollege 2026-12-14, `kollege/logik-3`, gepusht):** Zähl-Patch `l3b-zaehl-apply.py` auf messung1-neu: 225 Mio. Linien-Läufe, **8,5 Mrd. Schritte**, 93 % finden die Zelle schon billiger auf einer Liste (ändern nichts), 1,3 % setzen neue Kosten; 99,98 % der Läufe enden an einer Zelle, die den Lauf stoppt; Länge meist 4–255.
    - **L3c `9e297457d` Linien-Lauf ohne Rückruf** (`l3c-linie.py`): eigene Schleife (gleiche Zellen/Reihenfolge wie `iterateCellsAlongLine`), Schritt inline, `costToGoal` nur bei neuen Kosten, Info nur belegen wenn keine da. 508 s statt 565 s.
    - **L3d `f51f0a827` Linien-Prüfungen im Bewegungs-Cache** (`l3d-linie-cache.py`): ob eine Zelle den Lauf stoppt, ist je Suche konstant → Bits im Cache-Eintrag (eigenes „bekannt“-Bit auch für checkForMovement); Scope merkt zusätzlich Oberflächen, isHuman, ignorierte Hindernis-ID. 442 s statt 508 s.
    - Geprüft L3c+L3d: 20/20, messung1-neu x64 417 s / x86 432 s ohne Mismatch. Zusammen messung1-neu ~**−22 %** gegenüber L2e (565 → 442 s nebeneinander). Wegfindung im Profil 61 % → 42 % der Laufzeit.
    - Verworfen: L3e (blockedByAlly inline, nur schreiben wenn gesetzt) — kein messbarer Gewinn (449/452 s).
    - Rest im Profil (`D:\ZH-Messung\l3\profil-l3e.txt`): `examineCellsAlongLine` 19 % Selbstzeit (Speicherzugriffe Zelle, Cache-Eintrag, Info), `computeCheckForMovement` 5 %, `getClosestObjects` 7 %.
- [ ] **L4 Mehrkern: Partition-Update** (ca. 4 %) — Zellen je Objekt parallel berechnen, Kontakte/Sicht der Reihe nach anwenden.
  - **Messung vor L4 (Kollege 2026-12-14, Profil nach L3d, `D:\ZH-Messung\l3\profil-l3e.txt`):** `PartitionManager::update` 7,3 % inklusiv, davon Kontaktliste/`onCollide` 3,2 % (Reihenfolge zählt), `updateCellsTouched` 2,7 %, darin Sicht/Bedrohung (`handlePartitionCellMaintenance`, Reihenfolge zählt) bis 2,2 %. Parallel rechenbar bleibt nur die Zellgeometrie, **≤ 0,5 % der Laufzeit** → L4 lohnt nicht.
    - Größere serielle Posten jetzt: Wegfindung ~40 % (Linien-Lauf 24 %), **`getClosestObjects` 12 %** (fast alles aus `AI::findClosestEnemy` über `iterateObjectsInRange`), `computeCheckForMovement` aus `linePassableCallback` 2,7 %.
  - **Gegnersuche (Kollege 2026-12-14, `kollege/logik-3`):** Zähl-Patch `g1-zaehl-apply.py` auf messung1-neu: 4,2 Mio. Aufrufe von `getClosestObjects` (3,9 Mio. als Iterator mit Prioritäten, 0,26 Mio. „nächstes“), zusammen 1,22 Mrd. Zellen (73 % leer), 525 Mio. Einträge, 148 Mio. Objekte, 112 Mio. in Reichweite, 25 Mio. durch alle Filter; der erste Filter (lebende Feinde) lehnt 81 Mio. ab.
    - **G2 `d9023187a` Belegt-Byte je Zelle** (`g2-belegt.py`): `PartitionCell` ist einige hundert Byte groß; die Suche liest jetzt erst ein Byte „hat Einträge“ und nur belegte Zellen. Gepflegt in `friend_addToCellList`/`friend_removeFromCellList`. 20/20, messung1-neu x64 422 s / x86 432 s ohne Mismatch; nebeneinander 499/502 s gegen 507/528 s (~2–3 %).
    - Idee offen: Abstand erst nach dem ersten Filter rechnen (spart ~81 Mio. Wurzeln, geschätzt ~1,5 %); geht nur, wenn die Filter nebenwirkungsfrei sind — für alle Aufrufer nachzuweisen.
- [ ] **L5 Logik und Bild entkoppeln** (eigenes Vorhaben) — Grafik auf eigenen Takt/Thread, FPS-Limit weg. Ändert die Logik nicht, aber viel Client-Code liest Logik-Daten.
  - **Messung L5 (Kollege 2026-12-14, Test-Patch `l5-mess-apply.py`, Lauf `l5-lauf.ps1`, Auswertung `l5-auswertung.py`, Daten `D:\ZH-Messung\l5`):** messung1-neu sichtbar, x64, 1920×1080, RTX 3060, Replay mit aufgezeichnetem 60-FPS-Limit (Logik jedes Bild), einmal Kamera an der Startbasis, einmal der aufgezeichneten Kamera folgend (`ZH_L5_CAM`). Logik-Kennzahlen gleich in beiden Läufen.
    - Je Bild (Kamera folgt): Logik Mittel 6,9 ms (Median 3,8, p99 77), Zeichnen 1,6 ms (p99 4,1), Present 0,07 ms, übriger Client 0,8 ms, Rest (Radar, Ton, Netz) 0,5 ms. Bild-Seite zusammen **2,5 ms**.
    - Grafik und Logik nebeneinander: Obergrenze **1,34×** (Kamera an Startbasis 1,27×). Bei echtem Spiel (Logik 30/s): 60 FPS kosten ~150 ms Bild + ~205 ms Logik je Sekunde, ein Kern reicht im Mittel bis ~200 FPS.
    - **Das eigentliche Problem sind Spitzen:** 3,6 % der Logik-Takte > 33 ms (ab Minute 12 5–7 %), in **52 % aller Spielsekunden** mindestens einer; nicht periodisch (Wegfindung). In diesen Takten steht das ganze Bild (Kamera, Maus, Oberfläche).
    - Schon im Code (TheSuperHackers vor Stichtag): Logik-Takt von der Bildrate getrennt (`FramePacer`, `m_logicTimeAccumulator`), `getLogicFramePhase`, Partikel und Federung (`applyPhysicsXform`) zwischen den Takten weich. **Fehlt:** Lage der Einheiten (`Drawable::draw` liest `Object::getTransformMatrix`), ~15 Client-Dateien lesen Positionen zusätzlich direkt (Lebensbalken, Seile, Wegpunkte, Kamera-Verfolgung).
    - Eigener Grafik-Thread: Die Logik schreibt direkt in die Grafik — in `GameLogic/` ~240× `getDrawable()`, ~100× Partikel, ~60× FX, ~250× Ton, ~110× InGameUI, ~60× Radar (> 100 Dateien). Jede Stelle bräuchte Warteschlange oder Sperre → sehr groß.
    - Vorschlag: **L5a** Einheiten weich zwischen den Takten (ein Thread, Bild flüssig bei 60–240 FPS, Logik unverändert). **L5b** Grafik-Thread erst danach und nur, wenn die Spitzen nach weiterer Wegfindungs-Arbeit noch stören.
- Nicht geplant: Objekt-Updates, Skripte, KI parallel (Zufall, IDs, Reihenfolge).
- Danach: Spielstand-Format (siehe [[Plan/Roadmap]]).
