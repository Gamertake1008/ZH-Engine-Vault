# China: neue Luftwaffe, Infanterie, Panzer, Gebäude und Forschung (Kollege)

Wunsch des Nutzers 2026-12-23: alles, was die GLA bekommen hat, jetzt für alle vier China-Fraktionen. **Vorgabe: nichts von der GLA wiederverwenden.** Eigene Modelle, Oberflächen, Einheiten, Waffen, Aufrüstungen, Forschungsfelder. Gemeinsam ist nur das Rechnen mit Formen (`form.py`) und das Schreiben der Spieldateien.

Zweig `kollege/china`, Modelle `scripts/models/china`, Spieldaten `GameData/Judgement/china*.py`.

| General | Stil | Aufrüstung der Gebäude |
|---|---|---|
| China | Heeresgrün mit Tarnflecken, rote Ziegeldächer, Gold | Lautsprecher: heilen eigene Truppen in der Nähe |
| Panzer | blanker Stahl, Nieten, Orange, graue Dächer | Panzerplatten: weniger Schaden |
| Infanterie | Khaki, Sandsäcke, rote Banner, grüne Dächer | Dachposten: Maschinengewehr auf dem Dach |
| Atom | hellgrau, gelb-schwarze Streifen, blaues Leuchten, ockergelbe Dächer | Reaktorkern: strahlt Angreifer in der Nähe an |

| Teil | China | Panzer | Infanterie | Atom |
|---|---|---|---|---|
| Jäger | J-20 Himmelsdrache | J-16 Stahlfalke | J-7 Volksjäger | J-36 Weißer Kaiser |
| Bomber | H-6 Donnervogel | JH-7 Fliegender Leopard | Y-5 Napalm-Doppeldecker | Weißer Phönix |
| Drohne | Wing Loong | GJ-11 Scharfes Schwert | Tandemdrohne | WZ-7 Ringdrache |
| Hubschrauber | Z-10 Roter Wolf | Eisentiger | Z-9 Steppenadler | Weißer Hai |
| Kopter | Lautsprecher (heilt) | Schwebekran (repariert) | Gatling-Drohne | Urankugel |
| Sondergerät | Drachenluftschiff | Y-20 Kanonenflugzeug | Z-18 Sturmkranich | H-20 Sonnenwagen |
| Infanterie | Flammenwerfer, Fahnenträger, Rote Tigerin | Panzerknacker, Feldmechaniker, Stahlfaust | Sturmgardist (Schild), Granatschütze, Roter Drache | Strahlenschütze, Uranwerfer, Doktor Sonne |
| Panzer (Stahlwerk) | Luchs, Mammut, Himmelsgewitter, Lauscher | Dachs, Nashorn, Belagerer, Adlerauge | Stier, Salamander, Hagel, Trommler | Funke, Isotop, Halbwert, Geiger |
| Superpanzer | Ewiger Kaiser | Titan | Eiserner Marsch | Supernova |

## Stand 2026-12-23

- Fertig und im Spiel geprüft: Luftwaffe (24 Muster), Infanterie (12 neue Soldaten, alte neu eingekleidet), Stahlwerk mit 20 Fahrzeugen, Forschungsbaum (drei Wege, eigene Fähigkeiten: Satellit, Drohnenschwarm, je General ein eigener Schlag), Computergegner (`china_ki.py`).
- KI-Partie mit fünf China-Gegnern zweimal gerechnet: 181 Prüfsummen, Protokolle gleich. Alle bauen das Stahlwerk und neue Einheiten.
- Gebäude fertig (12 je General, vier Fassungen, je eine sichtbare Aufrüstung, 500 $): alle geladen, Wirkung und Produktion gemessen. Nicht geprüft: Andocken an der Versorgung mit Dachposten, Nachtlichter, Bildrate mit vielen Gebäuden. Computergegner kaufen die Gebäude-Aufrüstungen nicht.
- Falle: ein Netz mit mehr als 21845 Dreiecken (65535 Eckverweise) bricht das Spiel ab; `bauten_aus.py` teilt bei 20000.
- Engine: `W3DModelDraw::replaceIndicatorColor` merkt sich die Spielerfarbe jetzt auch, solange kein Modell da ist (sonst weiße Fahnen an Aufrüstungen).
- Neue .big: ChinaLuftwaffeZH, ChinaInfanterieZH, ChinaPanzerZH, ChinaBautenZH, ChinaBauten2ZH bis ChinaBauten4ZH, zusammen rund 720 MB. Nicht verteilt.

## Superwaffen (2026-12-23)

Jeder General hat statt der Atomrakete eine eigene Superwaffe. Der Atom-General behält das Skyfire Protocol ([[Superwaffe-MIRV]]).

| General | Waffe | Ablauf | Bauwerk |
|---|---|---|---|
| China | Taifun | 2 Klicks: Wirbelsturm zieht 20 s vom ersten zum zweiten Punkt, dazu Blitze | Wettermaschine (goldene Armillarsphäre) |
| Panzer | Riesen-Schienenkanone | 1 Klick: sechs Geschosse, das erste auf den Punkt, die anderen auf die teuersten Gebäude im Umkreis von 260 | Bastion mit drehbarem Geschütz |
| Infanterie | Drachenfeuer | 2 Klicks: Feuerdrache fliegt die Linie entlang, der Boden brennt 40 s | Drachenfestung mit Feuerschale |

- Preis, Bauzeit, Energie und Countdown (6:00) wie beim alten Atomsilo.
- Engine: `StrikePathUpdate` (Objekt auf einer Linie, feuert unterwegs), `BarrageCannonUpdate` (Geschützturm auf einem Gebäude ohne KI-Modul), `OCLSpecialPower: StrikeObject`, `SpecialPower: EvaText` (Textmeldung statt der Atom-Ansage). Daten: `china_superwaffen.py`; Modelle: `bauten_super.py`, `superwaffen.py`.
- `ScriptAlias` macht sie für die KI-Skripte zur Atomrakete. Ohne zweiten Klick sucht das Spiel das Ziel selbst.
- Gemessen: Schaden an Gebäuden und Fahrzeugen; KI-Partie mit je einem Bauwerk: Countdown läuft ab, alle fünf Gegner feuern selbst, zwei Läufe mit 181 gleichen Prüfsummen. Wird das Bauwerk zerstört, feuert die Kanone nicht weiter; Sturm und Drache laufen zu Ende.
- **Drachenfeuer, zweite Fassung:** Der Drache fliegt aus dem Maul des Drachen am Gebäude zum Ziel (mindestens gut 6 s, quer über eine große Karte bis 28 s; gemessen: erster Schaden 11 s nach dem Abschuss bei Entfernung 1280). Über der Schale braut es sich ab 10, 40 und 70 % des Countdowns zusammen (`ChargeStages`, Modelle `JCSBRAU1..3`). Flug: `ApproachSpeed`, `ApproachMinTime`, `ApproachHeight`, `LaunchOffset` in `StrikePathUpdate`.
- Nicht geprüft: die zwei Zielklicks mit der Maus, Speichern und Laden während des Angriffs, ob KI-Gegner das Bauwerk selbst errichten (in 10 Minuten Partie tat es keiner).
- **General Mercer:** die Schild-Merkmale (`IsSuperweapon`, `IgnoresShield`) gibt es in diesem Zweig noch nicht. Beim Zusammenführen müssen die drei neuen Kräfte sie bekommen.
- Fehler des Originals behoben: Die Schnellleiste des Atom-Generals zeigte den Knopf der alten Atomrakete statt Skyfire.

**Bauleiste:** Alle Bulldozer und Arbeiter (20 Leisten) haben 27 statt 14 Plätze in drei Reihen zu neun. `ExtraSlots = Yes` in der CommandSet, Lage in `ControlBar::layoutCommandWindows`, Daten in `bauleiste.py` (läuft als letztes). Plätze 15 bis 21 dritte Reihe, 22 bis 24 achte Spalte, 25 bis 27 neunte. Andere Einheiten behalten 14 Plätze. Die Seite Tastenbelegung zeigt sie auch, aber sie ist im Spiel noch nicht angesehen.

Weitere Änderungen am selben Tag: Infanterie-Kraftwerk ist jetzt Wind und Sonne statt Staudamm, Hangartore richtig zugeordnet, Supernova feuert nicht mehr dauernd, die Nebensprengköpfe von Skyfire machen wieder Schaden.

**Schwarzes Napalm und Lautsprecher (2026-12-23, `b2124adb7b`):**

- Flammenwerfer, Drache, Salamander, Hagel und Napalm-Bomber wechseln mit der Aufrüstung auf eine zweite Waffe mit blauer Flamme oder Explosion und rund 25 % mehr Schaden (`china_napalm.py`, läuft nach den Bauten). Vorher stieg nur der Schaden; Bomber und Drachensalve hatten gar keine Wirkung.
- Flammen aus der Hand flogen waagerecht über jedes Fahrzeug hinweg: 0 Schaden. `MissileAIUpdate: AimDownAtTarget = Yes` zielt nach unten; Originalflammen unverändert.
- Lautsprecher: 4 % des Lebens pro Sekunde (vorher 4 Punkte), Radius 260, mit Schallwelle und grünen Funken (`AutoHealBehavior: HealingPercent`).
- Gemessen: Panzer und Soldaten von 40 % auf voll in höchstens 15 s; KI-Partie zweimal mit 181 gleichen Prüfsummen.
