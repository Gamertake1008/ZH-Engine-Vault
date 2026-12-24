# Alien-Fraktion „Die Splitter“ (Konzept, nicht entschieden)

Vorschlag vom 2026-12-24, ausgearbeitet in der Nachtschicht. **Nichts davon ist gebaut, nichts ist beschlossen.** Zuerst entscheidet der Nutzer, ob ihm die Grundidee gefällt.

## Grundidee
- **Was sie sind:** Wesen aus schwarzem Glas. Ein Körper besteht aus schwebenden Splittern, die ein leuchtender Kern zusammenhält.
- **Ein einziger Gedanke trägt alles:** Splitter setzen sich zusammen und zerbrechen wieder.
	- Drei kleine Einheiten verschmelzen zu einer großen.
	- Eine große zerbricht beim Tod in kleine, die weiterkämpfen.
- **Warum das zum Spiel passt:** Jeder versteht es nach einer Minute, und man sieht es auf dem Schlachtfeld.

## Aussehen
- Schwarzes, scharfkantiges Glas mit Rissen, innen Licht in Spielerfarbe.
- Nichts rollt, nichts hat Beine. Alles schwebt knapp über dem Boden, die Splitter drehen sich langsam.
- Der Boden unter ihren Gebäuden verglast.
- **Abstand zu anderen:** Mercer hat weiße Panzerplatten mit Technik, Donner und Blitz haben Blitze. Hier gibt es keine Maschinen, keine Schrauben, keine Nähte.

## Spielweise
- **Stark:** lange Kämpfe. Was nicht ganz vernichtet wird, setzt sich wieder zusammen.
- **Schwach:** einzelne große Treffer. Glas bricht, Artillerie und Bomben machen mehr Schaden.
- **Langsamer Anfang:** Die ersten Einheiten sind klein, große gibt es nur durch Verschmelzen.

## Regeln
### Verschmelzen
- Drei gleiche Einheiten stehen beieinander, ein Knopf, 4 Sekunden, danach steht eine große da.
- In diesen 4 Sekunden schießen sie nicht. Stirbt eine, bricht es ab.
- Es kostet kein Geld. Die große ist so viel wert wie die drei kleinen zusammen, nicht mehr.

### Zerbrechen
- Eine große Einheit hinterlässt beim Tod **eine** kleine, nicht drei. Sonst wäre jeder Kampf für den Gegner sinnlos.
- Stirbt sie durch Artillerie, Bombe oder Superwaffe, bleibt **nichts** übrig.
- Überfahren tötet die kleinen wie Fußsoldaten.

### Heilung
- Wer 10 Sekunden nicht getroffen wird, heilt langsam von selbst.
- Dafür gibt es keine Werkstatt und kein Lazarett.

### Geld
- Keine Lastwagen. Ein **Prisma** schwebt über dem Nachschublager und schickt die Vorräte als sichtbaren Lichtstrahl zur Basis.
- Je weiter weg, desto weniger kommt an.
- Der Strahl zeigt jedem Gegner, wo gesammelt wird. Das ist der Preis dafür, dass man keine Lastwagen abfangen kann.

### Bauen
- Keine Bauarbeiter. Gebäude fallen als Monolith vom Himmel, nur in der Nähe eigener Gebäude.
- Der Aufschlag macht keinen Schaden, sonst baut jeder in der gegnerischen Basis.
- Beschädigte Gebäude heilen nur, solange das Hauptgebäude steht.

## Einheiten (erste Werte auf Papier)
Der Kampfwert vergleicht Schaden und Leben je Dollar, der chinesische Battlemaster ist 1,0 (`Werkzeuge/fairness.py`).

| Einheit | Preis | Leben | Schaden/s | Kampfwert | Aufgabe |
|---|---|---|---|---|---|
| **Scherbe** | 300 $ | 140 | 12 | 1,0 | Klein, schnell, gegen Fußvolk |
| **Klinge** | 900 $ | 420 | 35 | 1,0 | Drei Scherben. Schneidet mit einem Strahl, gegen Panzer |
| **Monolith** | 2700 $ | 1300 | 105 | 1,0 | Drei Klingen. Langsam, größte Einheit |
| **Dorn** | 800 $ | 260 | 25 (Luft) | – | Flugabwehr, schießt Splitter nach oben |
| **Nadel** | 1200 $ | 200 | 22 | 0,2 | Artillerie, Reichweite 340, muss stillstehen |
| **Prisma** | 1000 $ | 300 | – | – | Sammelt, kann sonst nichts |
| **Schleier** | 700 $ | 180 | – | – | Deckt Getarntes auf, stört Raketen in der Nähe |
| **Schwinge** | 1500 $ | 260 | 30 | 0,2 | Flieger, kehrt nicht zum Flugplatz zurück, lädt über eigenen Gebäuden |

**Beim Rechnen aufgefallen:** Verschmelzen macht trotz gleicher Werte stärker, weil die große Einheit bis zuletzt mit vollem Schaden schießt. Den Ausgleich bringen die 4 Sekunden Pause, das langsamere Tempo und der Bruchschaden.

## Wer schlägt sie womit
- **USA:** Tomahawk und Bomber. Raptoren holen die Prismen.
- **China:** Inferno-Kanone und Nuklearartillerie. Vorsicht, Gatling-Panzer allein reichen nicht.
- **GLA:** Scud-Werfer und Autobomben. Gift wirkt nicht, das ist ein echter Nachteil und muss beim Testen beobachtet werden.
- **Mercer:** Railgun-Artillerie und Sonne. Seine EMP-Zecke lähmt den Kern genauso wie ein Fahrzeug.

## Fähigkeiten für Generalspunkte
- **Rang 1 – Echo:** Eine zerstörte Einheit kommt einmal mit halbem Leben zurück.
- **Rang 3 – Splitterregen:** Scherben fallen auf eine Fläche, danach stehen 4 Scherben dort.
- **Rang 5 – Spiegelung:** Kopiert für 30 Sekunden eine feindliche Einheit. Die Kopie teilt nur halben Schaden aus.

## Superwaffe: Sternenfall
- Ein riesiger Splitter erscheint am Himmel, 10 Sekunden lang ist sein Schatten am Boden zu sehen.
- Er schlägt mit etwa der Wucht einer Atomrakete ein, aber ohne Strahlung.
- Der Splitter bleibt 60 Sekunden als Hindernis stehen. In dieser Zeit können ihn beide Seiten als Deckung nutzen.

## Technik: Was die Engine schon kann
- **Schon da:** zerbrechen beim Tod (`CreateObjectDie`), Selbstheilung (`AutoHealBehavior`), schweben (`HOVER`), Gebäude aus der Luft (wie die Landekapsel von [[General-Mercer]]), Leuchten in Spielerfarbe, Strahlen.
- **Neu zu bauen:** Verschmelzen, Sammeln per Strahl, Bauen ohne Bauarbeiter, Glasboden, Kopieren einer Einheit.
- **Größtes Risiko:** Eine vierte Seite im Menü, in der Auswahl und beim Computergegner. Ein General lässt sich leichter ergänzen als ein ganzes Volk.

## Aufwand
- Etwa so viel wie Mercer: rund 12 Gebäude, 10 Einheiten, neue Effekte und Stimmen.
- **Mein Rat:** zuerst nur Scherbe, Klinge und Monolith mit dem Verschmelzen bauen und spielen. Macht das Spaß, lohnt sich der Rest.

## Andere Richtungen (kurz)
- **Schwarm:** lebende Wesen, die auf eigenem Boden wachsen. Bekannt aus StarCraft, darum weniger eigenständig.
- **Sammler:** Roboter, die Wracks und Gebäude fressen. Zu nah am Schrottbaron und an Mercers Fressdrohne.
