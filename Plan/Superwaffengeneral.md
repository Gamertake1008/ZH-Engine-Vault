# Superwaffengeneral: Raketenwerk, Stellungs-Dozer und neue Stellungen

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
- Modelle: `scripts/models/superwaffen/stellungen.py` (Wüstensand, `JGX…`), Paket `SuperwaffenZH.big` (108 MB, Pflicht in jedem Release). Knopfbilder: `knopf.py` daneben.
- **Geprüft im Spiel** (`Werkzeuge/stellung-szene-apply.py`): Dozer baut einen Bunker fertig, Fabrik fertigt einen Dozer, je eine Stellung und ein besetzter Bunker vernichten 11 von 12 Panzern und 3 Helixe ohne eigenen Verlust. Leisten, Knopfbilder und beide Schadensstufen sind im Spiel angesehen (`aod-menue-apply.py` mit `ZH_AODLEISTE=1`). Fünf Computerpartien laufen durch. Schneefassungen und Mehrspieler sind nicht geprüft.
- Der Computergegner baut die neuen Sachen noch nicht.

![[Superwaffengeneral-Bilder.jpg]]
