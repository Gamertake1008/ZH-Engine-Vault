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
- In Arbeit: alle Gebäude im eigenen Stil mit einer sichtbaren Aufrüstung je General.
- Neue .big: ChinaLuftwaffeZH, ChinaInfanterieZH, ChinaPanzerZH, dazu die Gebäude. Nicht verteilt.
