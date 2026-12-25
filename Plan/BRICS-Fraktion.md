# BRICS-Fraktion (Etappe 3 gebaut)

Vierte Seite neben USA, China und GLA. Wunsch des Nutzers vom 2026-12-25, baut der Kollegen-PC. Hat nichts mit [[Alien-Fraktion]] zu tun.

## Festgelegt vom Nutzer
- **Stil des Spiels behalten**, realistische Länder statt Science-Fiction.
- **BRICS ohne China, sechs Länder** (Nutzer: „Die sechs nehmen“): Russland, Brasilien, Indien, Südafrika, Iran, Ägypten. China bleibt die eigene Fraktion. Name im Spiel: **BRICS**.
- **Ein General mit gemeinsamen Grundeinheiten.** Während der Partie wählt man **zwei von sechs Ländern** als Partner, sie schalten ihre Spezialeinheiten frei (15 Kombinationen).
- **Aufgaben:** Russland Artillerie, Brasilien Dschungel, Indien Präzisionsraketen und Störtechnik, Südafrika schnelle minensichere Radfahrzeuge und Söldner, Iran Drohnenschwarm, Ägypten Panzermasse.
- **Basisbau wie gewohnt** mit Baufahrzeug, **nur normales Geld**.
- **Superwaffe:** gut aussehende Rakete aus einem Silo, mit Animation und Partikeln. Einschlag realistisch wie eine Vakuumbombe, danach 5 Sekunden EMP auf alles im Umkreis, auch Eigenes.
- **Umfang:** volle Grundfraktion, etwa 10 Gebäude, 6 Soldaten, 10 Fahrzeuge, 4 Flieger, Superwaffe, Supereinheit. Weitere Generäle später.

## Stand Etappe 1 (2026-12-25)
Gebaut und im Spiel geprüft: Wappen, Ladebild, Hauptquartier, Kraftwerk, Nachschubhof, Kaserne, Schütze, Panzerjäger, Pionier, Sanitäter, Pionierpanzer, Laster. Entwürfe vom Nutzer freigegeben.
- **Wappen:** bunte Torte und drei Entwürfe abgelehnt; gewählt „Schriftzug + Militärabzeichen, edel in Gold“ (`scripts/models/brics/wappen.py`).
- **Daten:** `GameData/Judgement/brics.py`, `Texte/Brics.txt`. Pakete BricsInfanterie, BricsFahrzeuge, BricsBauten: beim nächsten Release Pflicht, noch nicht verteilt.
- **Soldaten:** Der Pionier läuft mit dem Skelett der Roten Garde, spricht aber wie der Ranger. Minenfeld ohne Zielpunkt nutzt `SPECIAL_SCRAP_LEVEL`, weil `SPECIAL_CLUSTER_MINES` ein Ziel verlangt. Es hält zwei Minuten.
- **Falle Bewegung:** Hat ein Fahrzeug nur in einem Zustand eine Bewegung, läuft sie danach weiter. Der Ruhezustand braucht dieselbe Bewegung mit `MANUAL` und `START_FRAME_FIRST`.
- **Geprüft:** Partie über das Menü mit Bauen, Radar, Nachschub (300 $ je Fahrt), Ausbilden, Speichern und Laden; Erobern, Minen und Heilen in der Testszene; Gleichlauf mit 117 gleichen Prüfsummen.
- **Fairness, je 1800 $ (Battlemaster 2400 $):** Schütze verliert gegen Ranger und Rote Garde, gleichauf mit Rebellen. Panzerjäger schlägt Panzer, ist nach Rechnung aber schwächer als der chinesische (Duell 20,5 gegen 23,7).
- **Nicht geprüft:** online, Nacht, Töne, Computergegner (kommt in Etappe 7).

## Vorschlag (als Ganzes am 2026-12-25 mit „Ja, bauen“ freigegeben)
### Rechnung
Immer da: 4 Soldaten, 6 Fahrzeuge, 2 Flieger. Je Land 1 Soldat, 2 Fahrzeuge, 1 Flieger und eine Fähigkeit. Mit zwei Partnern sind das genau 6, 10 und 4. Zu bauen sind 10 Soldaten, 18 Fahrzeuge und 8 Flieger.

### Gemeinsam
- **Gebäude:** Hauptquartier, Gasturbinen-Kraftwerk, Nachschubhof, Kaserne, Panzerwerk, Flugplatz, Gipfelhaus (Partnerwahl und Forschung), Geschützturm, Flugabwehrstellung, Vakuum-Silo.
- **Soldaten:** Schütze, Panzerjäger, Pionier (erobert Gebäude, legt und räumt Minen), Sanitäter.
- **Fahrzeuge:** Baufahrzeug, Nachschublaster, Kampfpanzer, Schützenpanzer (Transporter), Flakpanzer, Spähwagen (deckt Getarntes auf).
- **Flieger:** Mehrzweckjäger, Transporthubschrauber.

### Länder
| Land | Soldat | Fahrzeuge | Flieger | Fähigkeit |
|---|---|---|---|---|
| Russland | Flammschütze mit Vakuumrohr | Raketenwerfer (Fläche), schwere Haubitze (weit, langsam) | gepanzerter Erdkampfjet | Trommelfeuer |
| Brasilien | Dschungeljäger, im Stehen unsichtbar | Schwimmpanzer, Luftkissen-Transporter | leichter Propeller-Angreifer | Tarnnetz über eine Fläche |
| Indien | Zielmarkierer (Laser, lenkt Raketen ins Ziel) | Überschall-Raketenträger, Störwagen (lähmt kurz) | Deltaflügler mit Lenkraketen | Radarsturm: Gegner ohne Radar |
| Südafrika | Söldner-Scharfschütze | minensicherer Mannschaftswagen, schneller Radpanzer | wendiger Kampfhubschrauber | Söldner per Fallschirm |
| Iran | Drohnenlenker | Drohnenlaster (startet Schwärme), Raketen-Lkw mit kleiner Salve (kein zweiter Scud) | unbemannte Kampfdrohne | großer Drohnenschwarm |
| Ägypten | Wüstengardist, gräbt sich ein | günstiger schwerer Panzer für die Masse, Flugabwehrraketen auf Ketten | Abfangjäger | Panzerkolonne als Verstärkung |

### Partnerwahl
Gipfelhaus bauen, großes Fenster mit sechs Länderkarten. Den ersten Partner gibt es sofort, den zweiten nach einer teuren Aufrüstung. Die anderen verschwinden danach (so wollte es der Nutzer beim GLA-Forschungsbaum).

### Vakuumrakete, Ablauf
1. Silodeckel fahren auf, Dampf und Warnlicht, Startbühne hebt die Rakete.
2. Zündung mit Feuer und Staubring, sichtbarer Aufstieg mit Rauchspur.
3. Am Ziel platzt sie über dem Boden und verteilt einen flachen Nebel.
4. Kurze Stille, dann Zündung: dumpfer Feuerball ohne Blendblitz (blendende Effekte hat der Nutzer abgelehnt).
5. Unterdruck: Staub, Rauch und Trümmer werden sichtbar nach innen gesaugt, danach steigt eine Säule auf.
6. EMP: Fahrzeuge und Gebäude im Umkreis stehen 5 Sekunden. Infanterie leidet am meisten, Gebäude weniger als bei der Atomrakete, keine Strahlung.

### Supereinheit
**Landkreuzer:** ein Kettenschiff mit zwei Doppeltürmen, sichtbar aus Bauteilen mehrerer Länder, nur eines zugleich.

### Stark und schwach
Stark durch Reichweite und Vielfalt. Schwach am Anfang ohne Partner, teuer, die Artillerie ist im Nahkampf hilflos.

### Aussehen
Eigene Familie: kantiger Stahl, sandgrün mit Spielerfarbe, Beton und Wellblech, je Land eigene Details (Russland Schneeketten und Rohre, Brasilien Tarnnetze und Planken, Indien Antennen und Ocker, Südafrika hohe V-Rümpfe, Iran Startschienen und Drohnen, Ägypten Sandtarnung und schwere Kettenschürzen). Eigenes Wappen, keine vorhandenen Modelle.

## Fairness (Nutzer: „Aber bitte bedenkt, dass es nicht zu overpowered wird“)
Festgelegt ist nur der Wunsch, die Regeln sind Vorschlag.
- **Vielfalt kostet:** Gemeinsame Einheiten sind höchstens durchschnittlich, nie besser als das Gegenstück bei USA, China oder GLA zum gleichen Preis.
- **Zweiter Partner spät und teuer**, vorher fehlt eine ganze Hälfte der Spezialeinheiten.
- **Jede Spezialeinheit hat eine klare Schwäche:** Artillerie hilflos im Nahkampf, Drohnen fallen durch Flugabwehr, ägyptische Panzer langsam, Radfahrzeuge dünn gepanzert, Tarnung endet beim Schießen.
- **Obergrenzen:** nur ein Landkreuzer; Drohnenschwarm und starke Artillerie begrenzt.
- **Vakuumrakete:** so teuer und langsam wie andere Superwaffen, weniger Gebäudeschaden als die Atomrakete, weil der EMP dazukommt.
- **Gefährliche Paare einzeln prüfen**, vor allem Russland + Indien (Reichweite) und Ägypten + Südafrika (Masse und Tempo).
- **Vor jeder Auslieferung rechnen** (`Werkzeuge/fairness.py`, Battlemaster = 1,0) und Testkämpfe bei gleichem Geld gegen USA, China und GLA. Alle 15 Paare müssen in etwa gleich stark sein.

## Länder-Recherche (2026-12-25, Nutzer: „es gibt noch mehr Länder“, entschieden: die sechs)
Vollmitglieder außer China: Brasilien, Russland, Indien, Südafrika, Ägypten, Äthiopien, Iran, VAE, Indonesien. Saudi-Arabien steht auf Listen, hat den Beitritt laut Berichten aber nicht bestätigt.

| Land | Belegte Stärke | Aufgabe im Spiel |
|---|---|---|
| Russland | Artillerie zuerst, Vakuum-Raketenwerfer | Artillerie |
| Brasilien | Dschungelschule CIGS, Super Tucano, Astros | Dschungel |
| Indien | BrahMos, Akash, Pinaka | Präzisionsraketen, Störtechnik |
| Südafrika | minensichere Radfahrzeuge, G6-Radhaubitze, Rooivalk | Tempo auf Rädern, Söldner |
| Iran | billige Drohnen, ballistische Raketen, Schwarmtaktik | Drohnenschwarm |
| Ägypten | etwa 3600 bis 4000 Kampfpanzer, gestaffelte Flugabwehr | Panzermasse |
| VAE | gepanzerte Wagen, unbemannte Fahrzeuge, kreisende Munition | Roboterfahrzeuge |
| Indonesien | Marineinfanterie, Kopassus, eigener mittlerer Panzer | Landung von See |
| Äthiopien | großes Heer, zugekaufte Drohnen | wenig Eigenes |
| Saudi-Arabien | F-15, Patriot, fast nur US-Technik | zu nah an der USA-Fraktion |

**Rat:** die vier plus Iran und Ägypten, weiter zwei je Partie (15 Kombinationen). Die Drohnen wandern dann von Indien zum Iran. VAE und Indonesien als spätere Ergänzung.

## Technik (nachgesehen in `662e764132`)
- Seiten kommen aus `PlayerTemplate`, eine vierte lässt sich als Daten anlegen. Fest eingetragen sind USA, China und GLA vor allem in Kampagne, Punktestand, Statistik (`AcademyStats`), Ladebild und alten GameSpy-Menüs.
- `Scrapyard.cpp` ordnet Wracks nach `BaseSide`: BRICS-Wracks brauchen dort einen eigenen Eintrag.
- Neu: Partnerwahl mit zwei von sechs (Forschungsfenster als Grundlage), Ansaug-Effekt. Vorhanden: EMP, Silo, Raketenflug.
- Computergegner kommt zuletzt, bis dahin `ComputerCanPlay = No`.

## Nach dem ersten Probespiel des Nutzers (2026-12-25, `8860c6d580`)
- **Tor am Hauptquartier:** eigenes Modell `JBBHQT` in einem zweiten Zeichenmodul, damit Fahnen und Radar weiterlaufen; in Trümmern ausgeblendet.
- **Alle Gebäude standen still:** In unseren Gebäudedateien heißt das Skelett wie die Bewegung, in der INI muss also `JBBKRAFT_A.JBBKRAFT_A` stehen. Betraf auch Donner und Schrottbaron. `gtest/anim_pruef.py` findet jeden falschen Namen, vor jeder Lieferung laufen lassen.
- **Schütze zitterte:** Rückstoß lief beim Nachladen weiter. **Erster Schuss in die Luft:** `PreAttackDelay` plus eigener Zustand `PREATTACK_A`.
- **Sanitäter:** `ShowRadius = Yes` an `AutoHealBehavior` zeigt dem Besitzer den Kreis.
- **Minensuche:** neuer Modellzustand `MINE_CLEARING`, Modell `JBIPIOS` auf dem Skelett des GLA-Arbeiters. Soldaten nehmen danach ihr Gewehr zurück, das Original kennt das nicht.
- **Falle Modellzustände:** Es gewinnt der Zustand mit den meisten Treffern, auch wenn er zusätzliche Bedingungen hat. `ATTACKING` in einem Sonderzustand schlägt deshalb das normale Schießen.
- **Offen:** Abschuss der Schrottschleuder und Blüte von Donners Säule nicht im Bild geprüft; Nacht, Schnee und Online nicht geprüft.

## Stand Etappe 2 (2026-12-25, `b2264c40a3`)
Eingebaut und in Testszenen geprüft: Panzerwerk, Geschützturm, Flugabwehrstellung, Kampfpanzer, Schützenpanzer, Flakpanzer, Spähwagen. Neues Paket `BricsBauten2.big`, beim nächsten Release Pflicht.
- **Radar nur als Aufrüstung (Wunsch des Nutzers, „Das Radar ist zu stark“):** je Stellung 500 $, Reichweite 275 auf 350 und Aufdecken von Getarntem im Umkreis 200. Mast ist das eigene Modell `JBBFLAKR`. Neues INI-Feld `RequiresPlayerUpgrade` an `StealthDetectorUpdate`.
- **Duelle bei gleichem Geld** (`gtest/duell2.py`): Kampfpanzer schwächer als Crusader, Battlemaster und Scorpion; Schützenpanzer schlägt den nicht aufgerüsteten Humvee; Flakpanzer verliert gegen Panzer; Geschützturm hält Panzer auf und fällt gegen drei Raketensoldaten.
- **Falle Duelle:** Die linke Seite hat im Testaufbau einen großen Vorteil (Crusader gegen Crusader 50 zu 0). Immer mit vertauschten Seiten wiederholen.
- **Nicht geprüft:** Partie über das Menü, Reparaturplatz, Nacht, Schnee, online, Töne.

## Stand Etappe 3 (2026-12-25, `019fc2051c`)
Eingebaut und in Testszenen geprüft: Flugplatz (1000 $, vier Bunker), Mehrzweckjäger (1300 $, 160 Leben, vier Raketen zu 75), Transporthubschrauber (1000 $, 260 Leben, acht Soldaten, unbewaffnet). Neues Paket `BricsFlieger.big`, beim nächsten Release Pflicht.
- **Geprüft:** bauen, Tore, Start, Angriff, Landung, Nachladen, Einsteigen, Absetzen, Abseilen, Absturz, Schäden, Schnee, Nacht; zwei Durchläufe rechnen in drei Szenen gleich (117 von 117 Prüfsummen).
- **Fairness** (`gtest/duell_luft.py`, vier Jets gegen sechs Battlemaster): BRICS 3 zerstört, MiG 4, Raptor 6. Im Luftkampf gewinnt bei allen drei Jets die links aufgestellte Seite.
- **Abseilen** geht wie im Original nur in neutrale Häuser und nur mit `CAN_RAPPEL` (bei BRICS der Schütze).
- **Baukasten:** `hangartore()` in `general_bau.py`, auch für Donners Wolkenhof.
- **Bekannt:** Raketen bleiben nach dem Schuss am Jäger sichtbar, Fahrwerk bleibt ausgefahren, Heckrampe öffnet nicht.
- **Nicht geprüft:** Partie über das Menü, online, Töne.

## Etappen, nach jeder spielbar
1. Wappen, Oberfläche, Hauptquartier, Kraftwerk, Nachschub, Kaserne, erste Soldaten, Baufahrzeug und Laster
2. Panzerwerk, gemeinsame Fahrzeuge, Verteidigung
3. Flugplatz, gemeinsame Flieger
4. Vakuum-Silo mit Rakete
5. Gipfelhaus und die sechs Länder, zwei Länder je Lieferung
6. Landkreuzer, Generalspunkte
7. Computergegner
