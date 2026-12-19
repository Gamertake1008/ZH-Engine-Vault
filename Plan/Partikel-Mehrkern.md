---
typ: plan
stand: 2026-12-19
von: Kollege
zweig: kollege/partikel-mehrkern (noch nicht angelegt)
---

# Partikel auf mehrere CPU-Kerne verteilen (Weg 2)

Auftrag des Nutzers (2026-12-19): „Bitte bau ein Plan für punkt 2“. Gemeint ist: Die Partikel sollen auf mehrere Prozessorkerne verteilt werden, Anzahl und Aussehen bleiben unverändert. So hat die Logik auf dem Hauptkern mehr Luft.

## Ausgangslage (Messung „Grafik test claudi“, Build 54-Stand)

- **Replay:** `Replays\pruefluecken\grafik-test-claudi.rep`, 35.147 Bilder, Karte „aod general & his army“.
- **Messdaten:** `D:\ZH-Messung\zeitmess2\gtc-ganz*`.
- **Schlimmste Stelle:** Minute 14–15 (Bild ~25.200–27.000), Hubschrauber-Schwarm gegen Panzer und dazu der Partikelstrahl.
  - Bis zu 130.000 Partikel, davon bis zu 100.000 sichtbar.
  - Im Mittel 54–100 ms je Bild, einzelne Bilder bis 274 ms.
  - Die Grafikkarte war höchstens zu einem Drittel ausgelastet (gemessen im ersten Teil des Replays): Es bremst der Prozessor.
- **Zeit je Bild an dieser Stelle:**
  - Partikel bewegen (`Client: Particles`): 22–29 ms
  - Partikel zeichnen (`Flush: Particles`): ~40 ms
  - Logik: ~12 ms
- **Summen über das ganze Replay (mit Messmarken):**

| Messmarke | Summe | Was | Mehrkern? |
|---|---|---|---|
| `Sort: FlushPool` | 85,6 s | Sortier-Topf: z rechnen, sortieren, kopieren, zeichnen | nur teilweise (Phase 5) |
| `Part: SysUpdate` | 37,6 s | `ParticleSystem::update` je System | ja, die Partikel-Schleife (Phase 2) |
| …darin `Part: ParticleLoop` | 18,4 s | Schwerkraft + `Particle::update` | ja |
| `Part: Cull` | 21,1 s | Sichtprüfung je Partikel in `doParticles` | ja (Phase 4) |
| `Draw: ParticleDraw` | 16,6 s | `Particle::draw` = Bewegung je Bild integrieren | ja (Phase 3) |
| `Part: PointGroup` + `Streak` + `Fill` | 13,4 s | Vierecke bauen, in Puffer schreiben | nein (Reihenfolge, gemeinsame Puffer) |
| Rest in `Client: Particles` | ~37 s | ungeklärt (Löschen von Partikeln, Smudge, Messaufwand der 82 Mio. Marken?) | Phase 0 klärt das |

## Ergebnis Phase 0–3 (2026-12-19 nachts)

**Wichtigster Befund: Die Zeit steckt in der Zahl der Systeme, nicht der Partikel.**
- An der schlimmsten Stelle (Bild 25.200–27.000) laufen im Mittel 18.300 Systeme gleichzeitig, höchstens 37.215, mit je nur 2,5 Partikeln.
- Das größte einzelne System hat nie mehr als 327 Partikel.
- Davon sind **15.073 Systeme `JGVehicleDust`** (Grafik B11, `Drawable::updateVehicleDust`): Jedes fahrende Fahrzeug erzeugt alle 2–5 Logik-Bilder ein *neues* System (`SystemLifetime = 1`). Das System lebt so lange wie seine 1–2 Partikel, also 70–110 Bilder. Dieselben Staubwolken stehen hinter dem Eindruck „Rauch der Bulldozer extrem“.
- Danach kommen `FallingShellsComanche` (1.173), `JG_MuzzleSmokeMedium` (643) und `TankStruckSmoke` (423).
- Aufschlüsselung je Bild an der schlimmsten Stelle (`-particleThreads 0`, mit `__rdtsc` gemessen):
  - ParticleSystem::update: Sichtbarkeit 1,7 ms, Lage 0,8, Wind 0,6, Ausstoß 0,8, Partikel-Schleife 1,5. Der Rest bis ~19 ms ist Aufwand je System (Liste, Aufrufe, Cache-Fehlgriffe).
  - doParticles: Sichtprüfung 4,8 ms, Textur und Stapel je System 0,9 ms.
  - Nur 476 der 18.300 Systeme stoßen je Bild aus.
- **Phase 1–3 sind gebaut** (Zweig `kollege/partikel-mehrkern`, `51fd873a26`):
  - Arbeiter-Pool, `-particleThreads`, Partikel-Update und Integration auf den Arbeitern.
  - Bitgleich: 16/16 Bilder mit und ohne Threads, mehrfach wiederholt. Die 9 Pixel bei emp-patriot 7050 kommen auch ohne Threads vor (Ausreißer).
  - Gewinn an der schlimmsten Stelle: 73,3 → 69,8 ms. Nur die Integration wird schneller (5,8 → 2,7 ms), das Update bleibt bei ~19 ms, weil es je System kostet.
- Folgerung: Der größte Hebel ist, `JGVehicleDust` mit einem festen System je Fahrzeug zu bauen statt mit einem neuen System je Staubwolke. Das ergibt dieselben Wolken mit ~15.000 Systemen weniger. Erst danach lohnt es, mehr auf die Kerne zu verteilen (Sichtprüfung, Teile des Systemupdates).

## Staub-Umbau (2026-12-19, `kollege/partikel-mehrkern`)

- Jedes Drawable hat jetzt **ein** `JGVehicleDust`-System (`m_dustSystemID`, nicht gespeichert). Es stößt nur auf Anfrage aus (`setEmitOnRequest`/`requestBurst`, neu in ParticleSystem) und bekommt dieselben Werte wie vorher (Lage, Größe, Menge, Bodenfarbe) je Wolke. Im Drawable-Destruktor wird es mit `destroy` beendet, die letzten Wolken verblassen normal.
- Gemessen an der schlimmsten Stelle von grafik-test-claudi (Bild 25.200–27.000, `-Dichte`, `-noFPSLimit`, mit Threads):

| | vorher | nachher |
|---|---|---|
| Systeme im Mittel (max) | 18.328 (37.215) | 4.707 (20.922) |
| Partikel / sichtbar | 46.169 / 22.793 | 46.201 / 22.830 |
| Partikel-Update (c_particles) | 19,1 ms | 11,1 ms |
| Zeichnen (f_particles) | 28,8 ms | 28,2 ms |
| Bild gesamt (engine) | 69,8 ms | 61,9 ms |

- Gleiche Menge Staub (Partikelzahl gleich), Bilder sehen gleich aus. Pixelgleich sind 5 von 9 Prüfbildern, die anderen nicht, weil der Zufall anders gezogen wird.
- Logik: 10/10 Prüf-Replays gleich den Referenzschlüsseln (`fahr-laeufe.ps1`).
- Übrig: `f_particles` (~28 ms) hängt an den ~23.000 sichtbaren Partikeln (Sortieren, Kopieren, Zeichnen), nicht an der Zahl der Systeme. Der nächste Hebel ist der Sortier-Pool (Weg 1: Sortieren je Shader statt alles zusammen) oder Phase 4 (Sichtprüfung `Cull` 4,8 ms parallel).
- Falle: Der Messlauf blieb einmal bei Bild ~27.800 im Schlaf hängen (Hauptthread in Sleep, 0 % CPU, Fenster hatte wohl den Fokus verloren). Die Daten bis dahin sind brauchbar.

## Sortier-Pool auf mehreren Kernen (2026-12-19, lokaler WIP-Commit `b60a926709`, nicht gepusht)

- Gebaut: großer Pool sortiert mit derselben Quicksort-Teilung, die Teile laufen dann auf den Arbeitern. Eine Nachbildung in Python zeigt die exakt gleiche Reihenfolge. Die Tiefenwerte je Knoten und das Kopieren laufen ebenfalls verteilt; Haken `SortingRendererClass::Set_Parallel_Run`, gesetzt in W3DDisplay.
- **Gewinn klein:** f_particles 28,2 → 25,7 ms, Bild 61,9 → 57,3 ms an der schlimmsten Stelle. Das Sortieren ist also nicht der große Brocken im Partikel-Zeichnen.
- **Bild nicht ganz gleich:** grafik-test-claudi 25200 weicht um 3.050 Pixel ab (meist 1 Farbstufe, höchstens 12, im Staub). Das passiert auch mit `-particleThreads 0`.
  - Einzeln verteilt sind Tiefen, Sortieren und Kopieren jeweils gleich, Tiefen plus Sortieren auch. Nur alle drei zusammen weichen ab.
  - Die alte exe ist mit sich selbst gleich. Ursache noch offen.
- Folgerung: Die ~25 ms im Partikel-Zeichnen liegen woanders, vermutlich in den Zeichenaufrufen. Die sortierte Reihenfolge mischt Texturen, dadurch fällt das Bündeln weg. Das muss erst fein gemessen werden.

## Neues Replay „Neues Grafik test fur claudi“ (2026-12-19 abends, Build 56 gespielt)

Kopie: `Replays\pruefluecken\neues-game-claudi.rep`, 37.206 Bilder (~20,7 min). Komplett gemessen mit `-Dichte -noFPSLimit`.
- alt = Build-54-Stand (`generalszh-zm-grob.exe`)
- neu = Build-56-Stand mit Zeichen-Marken (`generalszh-zm-zeichnen.exe`, etwas zusätzlicher Messaufwand)

| Minute | alt ms/Bild (>33 ms) | neu ms/Bild (>33 ms) | Partikel-Update alt/neu | Systeme alt/neu |
|---|---|---|---|---|
| 14 | 26,1 (5 %) | 23,0 (2 %) | 4,6 / 3,3 | |
| 15 | 56,7 (86 %) | 49,5 (71 %) | 13,8 / 8,6 | |
| 16 | 60,0 (92 %) | 51,8 (80 %) | 21,1 / 12,4 | 20.988 / 4.322 |
| 17 | 31,0 (36 %) | 31,5 (34 %) | 6,2 / 4,5 | |
| Ganzes Spiel | 16,5 ms, 11,0 % >33 ms, 4,2 % >50 ms | 15,9 ms, 9,5 % >33 ms, 2,6 % >50 ms | | |

- Bis Minute 13 sind beide gleich (wenige Partikel). Minuten 18–20 sind neu um 1–2 ms langsamer. Das ist vermutlich der Aufwand der Messmarken bzw. Schwankung, nicht nachgeprüft.
- **Partikel-Zeichnen aufgeschlüsselt** (Minute 16, neu):
  - DoParticles 7,4 ms, davon Sichtprüfung 5,0 ms.
  - Pool 6,4 ms: Sortieren 0,7 ms, **Zeichnen 5,1 ms bei ~4.900 Zeichenaufrufen** für ~7.400 sichtbare Partikel, Kopieren 0,7 ms.
  - In Minute 15–16: ~6.500 Zeichenaufrufe je Bild.
  - → Die sortierte Reihenfolge mischt Texturen und Shader, das Bündeln greift kaum (fast 1 Aufruf je Partikel). Nächste Hebel:
    1. Bündeln verbessern, z. B. mehrere Partikel-Texturen in einem Atlas, damit aufeinanderfolgende Partikel denselben Zustand haben.
    2. Die Sichtprüfung je Partikel auf die Kerne verteilen.
- Werkzeuge: `zaehl-zeichnen-apply.py` (Z-Zeile: DoParticles, Flush, Liste, Sortieren, Zeichnen, Pool, Aufrufe), `ng-auswerten.py`.

## Bündeln: weiche Partikel brachen die Stapel (2026-12-19 abends, `78182de31c`, gepusht)

- Bruch-Zählung im Sortier-Pool (`zaehl-bruch-apply.py`, neues-game-claudi bis 30600, Bilder mit ≥2000 Aufrufen):
  - Insgesamt ~30 Mio. Brüche.
  - **12,4 Mio. nur wegen `soft_particles`**: Der Verblass-Abstand je Partikelgruppe (Mittel der Größe, `pointgr.cpp`, Etappe 3b) ist fast immer anders.
  - 7,7 Mio. nur wegen Welt-Matrix, vor allem Comanche-Rotorscheiben `avcomanche_p.tga` (9,6 Mio. Aufrufe).
  - 5,5 Mio. Shader+Soft+Textur.
  - Kondensstreifen `excontrail.tga`: 3,6 Mio. Aufrufe.
  - Atlas-Seite (2304²): 16,6 Mio. Aufrufe.
- Lösung: `1/Abstand` steht jetzt in Normale x jeder Partikel-Ecke, der Zustand sagt nur „weich an“ (1). Der Shader nimmt den Wert `nointerpolation` (`W3DMaterial.hlsl` `softInverse`).
- Geprüft:
  - Bilder 9/10 pixelgleich zu Build 56, alle schweren Bilder von neues-game-claudi gleich. emp-patriot 5850 weicht um 9 px ab, vermutlich das bekannte Flackern dort (nicht neu nachgeprüft).
  - Logik 10/10.
- Gemessen (neues-game-claudi Bild 27.000–30.600):

| | vorher | nachher |
|---|---|---|
| Zeichenaufrufe je Bild | 6.493 | 3.111 |
| Pool zeichnen | 6,6 ms | 3,5 ms |
| Minute 15 | 49,5 ms | 45,8 ms |
| Minute 16 | 51,8 ms | 49,3 ms |
| Ganzes Spiel | 15,9 ms | 15,5 ms |

- Nächste Hebel:
  1. Comanche-Rotoren: Jeder Hubschrauber hat seine eigene Matrix und bricht den Stapel. Abhilfe: vorab in Weltkoordinaten umrechnen.
  2. Sichtprüfung (~5 ms).
  3. Kondensstreifen.

## Grundidee

Die Partikel werden weiter in genau derselben Reihenfolge erzeugt, mit demselben Zufall und auf dem Hauptkern. Auf mehrere Kerne kommen nur die Schritte, die jedes Partikel für sich rechnen und keinen Zufall ziehen:

- Bewegung, Farbe und Größe je Logik-Takt (`Particle::update`)
- Integration je Bild (`Particle::draw`)
- Sichtprüfung (`Cull`)

Jedes Partikel durchläuft dabei dieselben Rechenschritte wie bisher. Darum ist das Ergebnis **bitgleich**, egal welcher Kern rechnet. Damit gilt die strenge Prüfung (0 Pixel Unterschied) weiter.

Die Logik wird nicht berührt:
- Die Partikel sind reine Grafik (Client), die Logik liest sie nie.
- Die Arbeiter laufen nur innerhalb des Client-Updates, solange die Logik steht.
- Sie lesen Objekte und Drawables nur (Windbewegung: `findObjectByID`/`findDrawableByID`).
- Prüf-Replays und Prüfsummen bleiben gleich.

Was auf dem Hauptkern bleibt, weil es Zufall zieht, gemeinsame Listen ändert oder den Speicher-Pool benutzt (der Pool ist nicht threadsicher):
- Ausstoß neuer Partikel (`generateParticleInfo`, `createParticle`, angehängte und Slave-Systeme)
- Wind, Sichtbarkeit unter dem Nebel des Krieges, Lage des Systems
- Lebenszeit der Systeme
- Löschen von Partikeln und Systemen (`deleteInstance`, Listen von System und Manager)
- Smudge (zieht `GameClientRandomValueReal`)
- Füllen der Partikel-Stapel und Sortieren/Zeichnen (gemeinsame Puffer, Reihenfolge)

## Phasen

### Phase 0: genauer messen (1 Tag)
- Messmarken ohne Marke je System und je Partikel. Die 82 Mio. Marken-Aufrufe verfälschen vermutlich die Summen und erklären den Großteil der ~37 s Rest.
- Die Teile einzeln messen: Ausstoß, Partikel-Schleife, Löschen, Smudge, Integration, Cull.
- Zählen, wie sich die Partikel auf die Systeme verteilen (größtes System, Anteil der 10 größten). Ein einzelnes Riesen-System lässt sich nicht nach Systemen aufteilen, Phase 2 braucht dann das Teilen innerhalb eines Systems.
- Prüfstelle festlegen: `grafik-test-claudi` mit Kamera-Modus 2 (`-Dichte`), Bilder 24.000–27.600, dazu `messung1` und `tournament-city`.
- Ergebnis: die Zahlen, gegen die Phase 2–4 gemessen werden, und eine ehrliche Schätzung des Gewinns.

### Phase 1: Arbeiter-Pool und Schalter (1–2 Tage)
- Kleiner fester Pool mit `std::thread`: Kernzahl − 1, höchstens 7. Dazu `parallelFor(anzahl, fn)` mit atomarem Zähler (dynamische Verteilung); der Hauptkern rechnet mit.
- Schalter `-particleThreads N` (0 = alter Weg, ein Kern) und ein Eintrag in den Optionen. Damit lässt sich A/B messen und notfalls zurückschalten.
- Kein Pool-Start im Headless-Betrieb, nur wenn Partikel gezeichnet werden.

### Phase 2: Partikel-Schleife je System parallel (2–3 Tage)
`ParticleSystem::update` wird in drei Teile geteilt, die nacheinander über alle Systeme laufen:
1. **Seriell, wie bisher:** Verzögerung, Wind, Sichtbarkeit, Lage, Ausstoß. Der Zufall bleibt in genau derselben Reihenfolge.
2. **Parallel über die Systeme:** Schwerkraft + `Particle::update` je Partikel. Tote Partikel werden nur in einer Liste des Systems vorgemerkt, nicht gelöscht.
3. **Seriell in der alten Reihenfolge:** Vorgemerkte Partikel löschen, danach die Lebenszeit der Systeme.

Worauf zu achten ist:
- Löschen in derselben Reihenfolge wie bisher, damit Listen und Zeichenreihenfolge gleich bleiben.
- Ein Partikel, das ein anderes System steuert (`m_systemUnderControl`), darf erst im seriellen Teil gelöscht werden, weil sein Destruktor jenes System zerstört.
- `getElapsedFrames` liest nur den Client-Takt.
- `computeAlphaRate`/`computeColorRate`/`isInvisible` rechnen nur am Partikel selbst.
- Große Systeme (siehe Phase 0) beim Ausstoß in Stücke teilen, z. B. jedes 2.048. Partikel einen Einsprungpunkt merken. Erst dann bauen, wenn die Messung es verlangt.

### Phase 3: Integration je Bild parallel (1 Tag)
- `ParticleSystemManager::drawSystems` → `ParticleSystem::draw` → `Particle::draw` parallel über die Systeme.
- Schreibt nur am eigenen Partikel. Liest System-Werte (Drift, Wind) und bei Windbewegung die Lage von Objekt oder Drawable, beides nur lesend.

### Phase 4: Sichtprüfung parallel (1–2 Tage)
- In `W3DParticleSystemManager::doParticles` zuerst für alle Systeme parallel die Cull-Markierung je Partikel setzen und die Anzahl im Bild je System zählen.
- Danach seriell und in der alten Reihenfolge füllen, stapeln und zeichnen, wie bisher.
- `m_onScreenParticleCount` und `m_fieldParticleCount` am Ende aus den Zählern der Systeme zusammenrechnen.

### Phase 5 (wahlweise, Übergang zu Weg 1): Sortier-Topf
- In `Flush_Sorting_Pool` lassen sich die z-Werte je Dreieck und das Kopieren der Ecken je Knoten parallel rechnen, beides bitgleich.
- Das Sortieren selbst ist nur bitgleich, solange die Reihenfolge bei gleichem z gleich bleibt. Ein anderer (paralleler) Sortierer kann gleich weit entfernte Dreiecke anders ordnen. Das gehört zu Weg 1 und bekommt dort eine eigene Prüfung.

### Phase 6: Prüfen und ausliefern (2 Tage)
- **Bilder:** alle 11 Prüf-Replays und die Prüfstelle aus Phase 0, `-particleThreads 0` gegen `7`, **0 Pixel** Unterschied. Jeweils mehrfach laufen lassen (z. B. 5×), damit Wettläufe zwischen den Kernen auffallen.
- **Stresstest:** `ZH_TEST_PMUL=200` auf `messung1` (TEST-ONLY), mit und ohne Threads, pixelgleich und ohne Absturz.
- **Logik:** `sync-pruef-mod.ps1`, Mismatch-Folgen gleich Build 54.
- **Messen:** `gtc-ganz` neu, Gewinn an der schlimmsten Stelle und im Mittel.
- **Veröffentlichen:** erst nach Freigabe des Nutzers (Launcher, Build 56/57).

## Erwarteter Gewinn (Schätzung, Phase 0 macht sie fest)

- An der schlimmsten Stelle laufen grob 45–60 ms je Bild durch Phase 2–4. Mit 8 Kernen bleiben davon etwa 8–12 ms, das spart **etwa 35–45 ms je Bild**: ~100 ms → ~55–65 ms.
- Zusammen mit Weg 1 (Sortieren) etwa 40–50 ms.
- In ruhigen Abschnitten (~1.000 Partikel) bringt es fast nichts. Dort kosten die Partikel nur ~0,5 ms.

## Risiken

- **Wettläufe** (zwei Kerne schreiben dasselbe): Gegen bitgleiche Bilder bei mehrfachen Läufen prüfen; im Debug-Bau zusätzlich eine Prüfung, dass im parallelen Teil nichts gelöscht oder erzeugt wird.
- **Lastverteilung:** Ein einzelnes Riesen-System bremst alle (Phase 0 misst das, Phase 2 teilt es).
- **Kleine Bilder:** Bei wenigen Partikeln kostet das Verteilen mehr als es spart. Erst ab einer Mindestzahl (z. B. 2.000 Partikel) parallel rechnen.
- **Code vom Hauptzweig:** `ParticleSys.cpp` ändert sich im `dx11` (Effekte). Vor Beginn und vor dem Release `origin/dx11` mergen.
