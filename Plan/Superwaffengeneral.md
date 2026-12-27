# Superwaffengeneral: Raketenwerk, Stellungs-Dozer, neue Stellungen und neues Aussehen

Auftrag des Nutzers (27.12.2026): neue Waffenfabrik, neuer Dozer nur für Stellungen, Stellungen Atlas (nach Contra, aber eigene), Tomahawk, Longrange-Turm, Bunker, alles mit neuen Modellen. Werte hat Claude festgelegt, siehe [[Offene-Fragen]].

| Bau | Preis | Zeit | Strom | Leben | Braucht | Wirkung |
|---|---|---|---|---|---|---|
| Raketenwerk | 2500 $ | 20 s | −2 | 3000 | Waffenfabrik | baut alle Fahrzeuge der alten Fabrik und den Stellungs-Dozer |
| Stellungs-Dozer | 1200 $ | 8 s | | 400 | | baut nur Stellungen, auch EMP-Patriot und Feuerbasis; kommt aus Kommandozentrale und Raketenwerk |
| Atlas-Geschütz | 3500 $ | 50 s | −10 | 3000 | Strategiezentrum, Rang 3 | 2 Granaten zu 350 Schaden mit großem Umkreis, alle 9,5 s; Reichweite 150–650, nur Boden |
| Tomahawk-Stellung | 2000 $ | 35 s | −5 | 1500 | eine Waffenfabrik | 4 Marschflugkörper zu 180, dann 14 s laden; Reichweite 120–550, nur Boden |
| Longrange-Turm | 1600 $ | 30 s | −4 | 1200 | Kraftwerk | 8 Raketen zu 45, 4 s laden; Boden 425, Luft 600; sieht 450 weit, entdeckt Getarnte bis 300 |
| Bunker | 800 $ | 20 s | 0 | 2500 | Kraftwerk | 8 Soldaten schießen geschützt hinaus |

- Daten: `GameData/Judgement/superwaffen_general.py`, Texte `Texte/Superwaffen.txt`. Die alte Waffenfabrik bleibt; ihre Fahrzeuge brauchen eine der beiden Fabriken.
- Modelle: `scripts/models/superwaffen/stellungen.py` (Wüstensand, `JGX…`), Pakete `SuperwaffenZH*.big` (Pflicht in jedem Release). Knopfbilder: `knopf.py` daneben.
- **Geprüft im Spiel** (`Werkzeuge/stellung-szene-apply.py`): Dozer baut einen Bunker fertig, Fabrik fertigt einen Dozer, je eine Stellung und ein besetzter Bunker vernichten 11 von 12 Panzern und 3 Helixe ohne eigenen Verlust. Leisten, Knopfbilder und beide Schadensstufen sind im Spiel angesehen (`aod-menue-apply.py` mit `ZH_AODLEISTE=1`). Fünf Computerpartien laufen durch. Schneefassungen und Mehrspieler sind nicht geprüft.
- Der Computergegner baut die neuen Sachen noch nicht.

![[Superwaffengeneral-Bilder.jpg]]

## Neues Aussehen aller Gebäude (2026-12-27, noch nicht verteilt)

Auftrag: alle elf Gebäude des Superwaffengenerals neu gestalten. Erster Entwurf war dem Nutzer „zu sehr nach Playmobil“, der zweite im feinen Maßstab ist bestätigt („Ja, genauso bauen“). Nur das Aussehen: Preise, Werte, Maße, Waffen und Fähigkeiten sind unverändert (mit den Originalobjekten Zeile für Zeile verglichen).

- **Stil:** sandfarbener Panzerstahl, Betonplatten, Schüttkörbe, echtes Militärgerät, wenige schmale Leuchten; Leuchten und Tafeln in Spielerfarbe.
- **Modelle:** `scripts/models/superwaffen/`: `lager.py` ist der Baukasten (Wände, Dächer, Schüttkörbe, Netze, Container …), `festung.py` und `festung2.py` die Gebäude. Gebaut in 2,5- bis 3-facher Größe, beim Schreiben verkleinert.
  - **Falle:** Beim Schreiben werden auch die Wege der Bewegungen verkleinert. Bewegungen aus `../mercer` stehen in Spielmaß und müssen durch `festung2.weit()`.
  - Kleinteile werden vor dem Einbrennen zu einem Netz verbunden (`fein_eins`), sonst dauert es sechsmal so lange.
- **Daten:** `LOOK` in `superwaffen_general.py`. Partikelkanone: `JGXPKA` ist das Gebäude mit den fünf Knoten, `JGXPKK` die ausfahrende Kanone; die Strahlen des Originals setzen auf denselben Orten auf.
- **Knopfbilder:** `knopf.py`, je Gebäude eine Gefechtsszene. Der Bauknopf des Dozers hat einen eigenen Bildeintrag in `CommandButton.ini` (`neue_knopfbilder`), das Bild am Objekt reicht nicht.
- **Pakete:** `SuperwaffenZH.big`, `SuperwaffenZH2.big`, `SuperwaffenZH3.big` (zusammen 364 MB, je höchstens 130 MB). Alle drei sind ab dem nächsten Release Pflicht, dann 35 `.big`. `paket.py` teilt selbst.
- **Rechnen, während gespielt wird:** `ZH_NUR_CPU=1` lässt die Grafikkarte frei.
- **Testwerkzeug:** `Werkzeuge/aod-menue-apply.py` stellt mit `ZH_AODBAUTEN` beliebige Bauten hin und kann Schäden, Baustelle, Schnee, Modellzustände und Gegner zeigen. Die Bauten müssen im Spielablauf entstehen, nicht beim Zeichnen: Sonst fehlen die Knochen der Waffen, und der erste Schuss stürzte ab. Die Absturzstelle ist jetzt zusätzlich gesichert (`W3DModelDraw::handleWeaponFireFX`), dafür braucht das Release eine neue exe.
- **Geprüft im Spiel:** alle elf Gebäude heil und auf Schnee, zehn davon beschädigt; Baustellen von Feuerbasis, Zentrale, EMP-Patriot, Nachschub und Abwurfzone; Feuerbasis und EMP-Patriot schießen; drei Schlachtpläne; Kanone fährt aus und ein; Flugplatztore öffnen. Partikelkanone feuert mit Strahlen; Humvee, Raptor, Chinook und Dozer kommen heraus; Kraftwerk zeigt den Ausbau. Drei Computerpartien zu je 15 Spielminuten ohne Absturz: Der Computer baut alle elf Gebäude, feuert die Kanone und bekommt seine Abwürfe. **Noch nicht geprüft:** Mehrspieler, alte Spielstände.
- **Testversion:** `Desktop/MercerProbe` enthält diesen Stand (2026-12-27). Verteilt wird erst, wenn der Nutzer es gesehen hat.

![[Superwaffengeneral-Neues-Aussehen.jpg]]
