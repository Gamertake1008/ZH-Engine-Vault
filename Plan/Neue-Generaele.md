# Zwei neue Generäle: Schrottbaron (GLA) und Donner und Blitz (China)

Zusätzliche Generäle, kein vorhandener wird ersetzt. Grundregeln festgelegt mit dem Nutzer am 2026-12-23 (Fragerunde). Baut: **Kollege**, mehrere Agenten nebeneinander. Umfang wie [[General-Mercer]]: nur eigene Einheiten, eigene Gebäude, eigene Superwaffe, alles mit neuen Modellen.

**Stand 2026-12-23: Konzept vom Nutzer bestätigt, beide Generäle gebaut und spielbar.** Zweig `kollege/neue-generaele` (gepusht, verteilt), sieben neue Modellpakete.

- Geprüft (Szenen ohne Fenster, Fotos): alle Gebäude, Fahrzeuge und Soldaten entstehen, Fabriken liefern, Kräfte und Superwaffen wirken, Start als eigene Fraktion. Gleiche Szene zweimal ergibt das gleiche Protokoll.
- Blitze auf Wunsch des Nutzers viel dunkler, Linsenlicht an der Himmelssäule aus (`LensFlare = 0`).
- Nach dem ersten Spielen des Nutzers: Schaden von Donner rund verdoppelt, Geschosse treffen auch erzwungen angegriffene eigene Ziele, Reichweite des Stromnetzes wird beim Bauen und Auswählen angezeigt (blau mit Strom, rot ohne).
- Bagua-Spiegel als Wappen für Donner, Drachenwappen beim Infanterie-General.
- Auswahl im echten Menü geprüft (2026-12-24): beide Generäle wählbar, Start mit dem Schrottbaron auf der mitgelieferten Karte klappt.
- **Verteilt 2026-12-24 als Build 78 (stable) und 79 (test):** Version `0.1.39-6c698b503`, Ordner `D:\ZH-Messung\release-neu-6c698b503`, 26 .big (zwölf bisherige, sieben China, sieben neue Generäle). Ab diesem Release sind alle 26 Pflicht. `dx11` und die Online-Lobby aus Build 77 (`haupt/relay`) sind enthalten.
- **Fehler in Build 78/79, behoben ab Build 80 (`0fc1f4c0b`):** `BarrageCannonUpdate` und `StrikePathUpdate` (seit `7e1eddbe9`) fehlten im Block mit `OwnNameKeys` in `ModuleFactory::init`. Ihr Name entstand erst mitten in der Partie, auf jedem PC zu einer anderen Zeit; online konnte das zu einem Mismatch führen. **Neue Module immer in diesen Block und in die Namensliste darunter eintragen** ([[Technik-Fallen]]), Prüf-Replays vor jedem Release.
- **Mercer ist ab Build 80 wählbar.** Neue Arbeit bitte auf `haupt/mercer` aufsetzen, sonst fehlt er wieder.
- Offen: Nachschub sammeln und Bauen durch Bauarbeiter, Speichern/Laden, Netzwerkspiel, Töne im Spiel, Anzeige des Schrottlagers, Stimmen, Forschungsbaum, Computergegner, der große Drache ragt aus der Flugplatzhalle.

### Karte „Sandbox Generaele“
Ein Feld je General mit allen seinen Gebäuden und Namen am Boden, dazu 14 freie Felder für spätere Generäle (je Volk bis zu 10), vier Startplätze. Alles gehört dem Gastgeber. Sie kommt mit dem Spiel (in `JudgementDaten.big`, offizielle Karten, Name „Sandbox Generäle“/„Sandbox Generals“, Quelle `GameData/Judgement/Karten`). Skript `scripts/karten/generaele_karte.py`: liest Generäle und Gebäude aus den Spieldaten, nach einem neuen General einfach neu laufen lassen. Seit 2026-12-28 stehen auch Mercers 13 Gebäude da, und **jeder** Spieler (auch der Computer) hat nach einer Sekunde Rang 5, rund 10.000 Generals- oder Forschungspunkte (`map.ini`, Rang 5) und jede Sekunde wieder 9.999.999 $. Als Vorlage dient die fertige Karte selbst. Die Skripte stehen beim Zivilisten, denn nur dessen Seite bleibt im Gefecht erhalten. Verteilt seit Build 98/99. Prüfen: `aod-menue-apply.py` mit `ZH_AODKARTE`.

## Für beide festgelegt
- Von Anfang an so stark wie die vorhandenen Generäle, keine ausgeprägte Schwächephase.
- Computergegner spielen sie auch, aber erst als letzte Etappe.
- China-Vorgaben aus [[China]] gelten weiter: nichts von GLA wiederverwenden, unverkennbar chinesisch, wirklich verschiedene Modelle.

---

## 1. Schrottbaron (GLA)

### Festgelegt
- **Geld** sammelt er ganz normal.
- **Schrott:** Eigene Schrottsammler holen zerstörte Fahrzeuge und bringen sie in ein sichtbares **Schrottlager**. In der Fabrik schaltet man um, ob neue Fahrzeuge Schrott verbrauchen: wenig für Veteran, mehr für Elite, viel für Held.
- **Anbauteile** pro Fahrzeug per Knopf, am Modell zu sehen.
- **Feindtechnik:** Wracks fremder Fahrzeuge geben deren Waffe.
- **Wiederbeleben:** Schweißer flicken ein Wrack zusammen, es fährt mit halbem Leben auf seiner Seite.
- **Superwaffe Schrottregen:** Riesenschleuder wirft Autowracks, Container und Schiffsteile. Was landet, bleibt als Hindernis und als Schrott liegen.
- **Supereinheit Magnetkran:** nur einer zugleich; hebt Fahrzeuge hoch, zerquetscht sie oder wirft sie auf andere.
- ~~Keine Luftwaffe~~ (aufgehoben 2026-12-25, siehe Ausbau), besonders gute Flugabwehr bleibt.
- **Aussehen:** Mad-Max-Wüste gemischt mit altem Militärschrott (Panzerteile, Flugzeugrümpfe, Schiffsgeschütze).

### Vorschlag: Regeln
- Wracks bleiben nur liegen, wenn ein Schrottbaron mitspielt; sie verschwinden nach einigen Minuten. Gegner können sie zerschießen.
- Anbauteile: je Fahrzeug ein Panzerteil und ein Waffenteil. Panzer: Platten oder Rammschaufel. Waffe: zweite Kanone oder Raketen.
- Feindtechnik: Das erste abgelieferte Wrack einer Fraktion schaltet ihr Waffenteil frei: USA Laser gegen Raketen und Infanterie, China Gatling, GLA Giftspritze.

### Vorschlag: Einheiten
| Einheit | Aufgabe |
|---|---|
| Schweißer | Baut, repariert, belebt Wracks wieder |
| Plünderer | Einfache Infanterie mit Sturmgewehr |
| Harpunier | Gegen Panzer; die Harpune bremst das Ziel |
| Mutter Rost (Heldin) | Nietenkanone; macht ein beschädigtes Feindfahrzeug zum Wrack, ohne es zu sprengen |
| Abschlepper | Schrottsammler mit Kranarm |
| Stachelbuggy | Schneller Späher, überfährt Infanterie |
| Flickenpanzer | Kampfpanzer aus Teilen dreier Armeen |
| Kampfbus | Transporter, Soldaten schießen heraus |
| Feuerlaster | Tanklaster mit Flammenrohren, explodiert groß |
| Flakwagen | Vierlings-Schiffsflak gegen Flugzeuge |
| Raketenorgel | Artillerie aus alten Hubschrauber-Raketenbehältern |
| Abrissbirne | Gegen Gebäude und Mauern |
| Magnetkran | Supereinheit |

### Vorschlag: Gebäude
Zentrale im Flugzeugrumpf, Schrottpresse (Lager), Nachschublager, Wellblechkaserne, Werkstatt, Basar (Forschung und Aufrüstungen), Schiffsflak-Turm, Panzerturm-Bunker, Schrottwall, Riesenschleuder. Kein Strom, wie bei der GLA üblich.

### Vorschlag: Generalspunkte
Rang 1 Schnelle Schweißer, Plünderfahrt (alle Wracks im Gebiet sofort ins Lager). Rang 3 Buggy-Konvoi vom Kartenrand. Rang 5 Auferstehung (alle Wracks im Gebiet fahren für den Baron), Freischaltung des Magnetkrans.

### Ausbau (2026-12-25, Etappen 1 und 2 gebaut, nicht verteilt)
Anlass: Nutzer findet ihn mit drei Infanteristen „echt mau“. Bestand vorher: 3 Soldaten und Schweißer, 9 Fahrzeuge, 10 Gebäude, 3 Aufrüstungen, 5 Generalspunkte. Schrott dient bisher fast nur den Veteranenstufen, die Infanterie nutzt ihn gar nicht, am Anfang gibt es kaum welchen.

**Festgelegt (zwei Fragerunden):**
- **Schrott ist das zweite Geld**, der Bestand steht neben dem Geld. Quellen: Wracks, ein großer Schrotthaufen bei jeder Zentrale, eigene Einheiten zerlegen, Tausch gegen Geld im Basar.
- **Neue Soldaten:** Werfer (Sägeblätter, Batterien), Sprengmeister (macht Wracks zu Fallen), Schrottroboter, Bluthunde.
- **Umfang riesig:** zweite Fabrik mit etwa 10 Maschinen, Luftwaffe mit eigenem Flugplatz, eigener Forschungsbaum.
- **Flieger als wilder Mix:** 2 bis 3 Luftschiffe und 2 bis 3 geflickte Jets, Flugplatz aus Flugzeugträger-Teilen.
- **Forschungsbaum mit drei Clans:** Rostfresser (Wracks, Wiederbeleben), Stahlschädel (Panzer, Monster), Aasgeier (Tempo, Plündern).
- **Koloss aus drei Teilen:** Rumpf, Waffen und Antrieb einzeln bauen und zusammensetzen.

**Vorschlag (Nutzer 2026-12-25: „Ja, bauen“):**
- Geld bezahlt alles Einfache, Schrott alles Besondere (Roboter, Umbauten, große Maschinen, Koloss). Ohne Schrott bleibt er spielbar. Der Haufen leert sich nie ganz, liefert aber immer langsamer. Zerlegen gibt etwa die Hälfte des Werts als Schrott. Tausch mit Verlust in beide Richtungen.
- Soldaten zusätzlich je Clan einer: Rostfresser Seuchenschweißer (belebt gefallene Roboter und Wracks im Kampf), Stahlschädel Türschild (schützt andere mit Autotüren), Aasgeier Motorradreiter. Zusammen 10 Soldaten, 8 davon je Partie.
- Monsterwerft: Sägewalze, Bohrwurm (gräbt sich durch), Landschiff, Laufkran, Müllfresser (frisst Wracks, heilt sich), Magnetschild (fängt Raketen), Nagelwerfer, Presslufthammer (Beben gegen Gebäude), Schrottkatapult, Lautsprecherwagen (macht Truppen schneller).
- Flugdeck: Kanonenzeppelin, Tragschrauber, Bombenballon; Flickenjäger, Schrottbomber, Magnetgreifer (hebt ein Fahrzeug hoch).
- Gebäude: Monsterwerft, Flugdeck, Clanhalle (Forschung), Magnetturm, Sägeblattwerfer, Kolosswerk.
- Koloss: je drei Rümpfe, Waffen und Antriebe (27 Kombinationen), nur einer zugleich; jeder Clan bekommt ein viertes Sonderteil. Der Magnetkran bleibt als normale Supereinheit.
- Etappen: 1. Schrott als Geld samt Anzeige, 2. Soldaten, 3. Monsterwerft, 4. Flugdeck, 5. Koloss, 6. Clanbaum, 7. Computergegner. Nach jeder Etappe spielbar.
- Regel für alle Modelle: wirklich verschieden, nichts von den vorhandenen GLA-Modellen.

**Stand Etappen 1 und 2** (`662e764132` auf `kollege/neue-generaele`, noch nicht gepusht):
- `ScrapCost` an Objekten und Aufrüstungen, Bezahlen, Erstatten, Warnung „Nicht genug Schrott“; Vorrat mit Zahnrad links neben dem Geld.
- Schrottberg neben jeder Zentrale eines Schrottsammlers: 2000 Vorrat, 8 je Fuhre, bis viermal langsamer, wird sichtbar kleiner. Zwei Abschlepper brachten im Test rund 48 Schrott je Minute.
- Basar: 1000 $ gegen 50 Schrott, 50 Schrott gegen 500 $. Presse: Zerlegen gibt Preis/20 plus halben Schrottpreis; Hunde sind ausgenommen (drei zum Preis von einem).
- Sägewerfer 350 $, Sprengmeister 450 $ (Wrackfalle), Schrottroboter 400 $ und 40 Schrott, drei Bluthunde 300 $ und 25 Schrott. Anbauteile kosten nur noch Schrott, der Magnetkran 3500 $ und 80 Schrott.
- Geprüft: Rechnung, Kampf, Falle, Speichern und Laden, zwei gleiche Läufe ohne Abweichung. **Nicht geprüft:** Netzwerkspiel, Nacht, Töne, Balance im echten Spiel, andere Karten als Bitter Winter und die Sandbox.
- `SchrottInfanterie.big` und `JudgementDaten.big` sind neu, es bleiben 26 Pflichtdateien.

---

## 2. Donner und Blitz (China)

### Festgelegt
- **Blitze lähmen Fahrzeuge:** genug Treffer legen ein Fahrzeug einige Sekunden lahm. Kein Kettenblitz, kein Stromausfall bei Gebäuden, kein Aufladen.
- **Stromnetz mit Masten:** volle Kraft nur in der Nähe eigener Hochspannungsmasten. **Außerhalb halber Schaden und keine Lähmung.** Fahrende Masten bringen das Netz mit in den Angriff.
- **Superwaffe Himmelssäule:** Ein Turm schießt einen Dauerblitz in die Wolken, der am Ziel als wandernde Säule herunterkommt; man lenkt sie.
- **Supereinheit Donnertrommel:** nur eine zugleich; fahrender Tempel mit Trommel zwischen zwei Spulentürmen, jeder Schlag lässt im Umkreis Blitze einschlagen. Zugleich fahrender Mast.
- **Aussehen Donnergott-Tempel:** Pagoden mit Kupferspulen, goldene Trommeln, Isolatoren aus blauem Porzellan, Drachen mit zuckenden Blitzen.

### Vorschlag: Regeln
- Ein Mast wirkt, wenn er über andere Masten mit einem Kraftwerk verbunden ist; zwischen verbundenen Masten hängen sichtbare Leitungen. Fällt ein Mast, ist alles dahinter tot.
- Bei Strommangel gilt überall „außerhalb des Netzes“.
- Die Himmelssäule muss sich vom Partikelstrahl der USA unterscheiden: gezackter Blitz aus kreisender Gewitterwolke, lähmt Fahrzeuge am Rand.

### Vorschlag: Einheiten
| Einheit | Aufgabe |
|---|---|
| Leitungsbauer | Baufahrzeug, stellt Masten besonders schnell auf |
| Lastträger | Nachschubwagen |
| Funkengardist | Infanterie mit Blitzstab |
| Blitzspeer | Wirft geladene Speere gegen Panzer und Flugzeuge |
| Erdungsmönch | Hebt Lähmung bei eigenen Fahrzeugen auf, heilt Soldaten |
| Tochter des Donners (Heldin) | Ruft einzelne Blitze auf ein Ziel, springt von Mast zu Mast |
| Mastwagen | Fahrender Mast, klappt zum Betrieb aus |
| Spulenpanzer | Kampfpanzer |
| Donnergong | Druckwelle gegen Infanterie |
| Kugelblitzwerfer | Artillerie; langsame, wandernde Kugelblitze |
| Wolkenfänger | Flugabwehr |
| Blitzreiher | Jäger |
| Gewitterdrache | Bomber, zieht eine Blitzspur |
| Donnertrommel | Supereinheit |

### Vorschlag: Gebäude
Palast des Donners (Zentrale), Donnerkraftwerk, Hochspannungsmast, Kaserne, Spulenwerk (Fabrik), Nachschubhof, Wolkenhof (Flugplatz), Trommelhalle (Forschung), Blitzturm, Wolkenturm (Flugabwehr), Himmelssäule.

### Vorschlag: Generalspunkte
Rang 1 Bessere Isolatoren (größere Mastreichweite), Blitzschlag. Rang 3 Mastabwurf per Fallschirm. Rang 5 Überspannung (Netz 30 s lang deutlich stärker), Freischaltung der Donnertrommel.

---

## Etappen (Vorschlag)
1. **Technik**, von einer Hand, weil dieselben Engine-Dateien betroffen sind: Wracks, Schrottlager, Anbauteile, Wiederbeleben, Magnet; Mastennetz, Lähmung, Himmelssäule.
2. **Modelle**, mehrere Agenten nebeneinander, je General Gebäude, Fahrzeuge und Infanterie getrennt.
3. **Daten:** beide in der Auswahl spielbar, zuerst mit geliehenen Modellen, dann mit eigenen.
4. Knopfbilder, Töne, Stimmen, Forschungsbaum.
5. Computergegner.

Der Einbau in die Generalauswahl folgt dem Muster von `haupt/mercer`; mit dem Haupt-PC abstimmen, damit beide Zweige zusammenpassen.
