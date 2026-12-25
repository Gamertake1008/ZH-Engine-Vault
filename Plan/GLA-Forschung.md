# GLA-Forschung (Kollege)

Wunsch des Nutzers 2026-12-22: „nicht mehr mit Rang systemen sondern mit quasi Forschungspunkte, welche man bei bestimmten meilensteinen erhält“, großer Baum mit Einkommen, Bautempo, Kosten, Freischaltungen, Aufbau wie ein Technologiebaum (Reiter oben, Äste von links nach rechts).

**Stand 2026-12-22 nachts: spielbar, verteilt als Build 72/73.** Zweig `kollege/forschung` (baut auf `kollege/gla-panzer` auf; **Engine und Spieldaten geändert**). China und USA behalten bis auf Weiteres die Ränge. Eigentlich sollte erst verteilt werden, wenn alle drei Fraktionen fertig sind; der Nutzer hat die Testversion am 2026-12-22 trotzdem freigegeben.

**Regeln**
- Start mit 1 Punkt, dazu 44 Punkte aus 40 Meilensteinen (Geld verdient, Einheiten und Gebäude zerstört, Gebäude eingenommen, Einheiten gebaut, neun Bauziele) und **alle 180 s ein Punkt von selbst** (`PointInterval`; Felder mit `POINT_SPEED` beschleunigen das). Wunsch des Nutzers nach dem ersten Test.
- 122 Felder je General: Grundlagen, danach **eine** Doktrin: Offensiv, Defensiv oder Passiv. Wählbar ab 3 ausgegebenen Punkten, kostenlos, zweiter Klick bestätigt. Die beiden anderen Wege verschwinden danach aus dem Fenster, die übrigen Grundlagen bleiben grau stehen.
- Jeder Weg kostet rund 57 Punkte, die Grundlagen 24. In der KI-Partie hatten die Computergegner nach knapp 10 Minuten 26 bis 28 Punkte ausgegeben (noch mit 120 s je Punkt).
- Kommandoeinheit, Supereinheit und Spezialflugzeug werden über den Baum frei.
- Kampagne und Generals-Herausforderung behalten die Ränge (dort gilt `FallbackSciences`).
- Kein Strombonus: Die GLA braucht keinen Strom, das kommt mit China und USA.

**Technik**
- Datengetrieben: Block `ResearchTree` plus `Research*`-Felder an `Science`. Ohne den Block ändert sich nichts.
- Engine: `Science.h/.cpp`, `Player.cpp` (Meilensteine, Boni, Spielstand Version 10), Fenster `ResearchWindow.cpp`, kleine Stellen in `ThingTemplate`, `Upgrade`, `Weapon`, `ActiveBody`, `SupplyCenterDockUpdate`, `AutoDepositUpdate`, `W3DRadar` (Schrott auf dem Radar), `GrantStealthBehavior` (`StealthTime`), `MAX_AI_UPGRADES` 64.
- Daten: `GameData/Judgement/gla_forschung_baum.py` (der Baum, hier wird geändert), `gla_forschung.py` (macht INI und Texte), Bilder `scripts/models/gla_forschung/bilder.py` → liegen in `GlaPanzerZH.big`. Es bleibt bei zehn `.big`.

**Geprüft**
- KI-Partie zweimal gleich (181 Prüfsummen), alle fünf GLA-Computergegner forschen und wählen eine Doktrin.
- Alte gegen neue Engine mit alten Daten: 7 Vergleiche, gleiche Ergebnisse, Originaldaten `superwaffen-nah` ohne Abweichung.
- Speichern und Laden: Punkte, Felder, Doktrin, Meilensteine gleich.
- Neue Fähigkeiten feuern bei ihrem General (Mörserschlag, Hinterhalt-Späher, Fallenfeld, Scud-Salve, Geisterangriff, Sprengteppich), Preise und Bauzeiten ändern sich wie beschrieben.
- Fenster deutsch und englisch, 1600×900 und 1024×768.

**Offen:** Klicken, Mausrad und Ziehen mit der echten Maus, Mehrspieler, Balance, Aussehen einzelner Fähigkeiten im Gefecht, China und USA.

**Testen:** `D:\ZH-Messung\werkzeuge\gla-fs-apply.py` (TEST-ONLY), `D:\ZH-Messung\forschung\neubau.sh`, `alles.py` (jeder General kauft jedes Feld), `bilder.sh`, `kopflos.py`, `ki.py`, `altneu.py`, `sichern.sh`. Spielbar in `D:\ZH-Messung\gla-test\Starten.bat`.

## Felder (allgemeine GLA; die drei Unterfraktionen haben eigene Spezialfelder)

**Grundlagen**

| Stufe | Feld | Punkte | Wirkung |
|---|---|---|---|
| 1 | Rebellen-Hinterhalt 1 | 1 | Fähigkeit: Rebellen tauchen an einer Stelle auf. |
| 1 | Mörserschlag 1 | 1 | Fähigkeit: ein kleiner Mörserschlag auf ein Ziel. |
| 1 | Bautrupp | 1 | Gebäude stehen 10 % schneller. |
| 1 | Fleißige Arbeiter | 1 | +5 % Geld aus jeder Lieferung. |
| 1 | Wachposten | 1 | Stellungen stehen 10 % schneller. |
| 2 | Hinterhalt-Späher | 1 | Fähigkeit: tarnt eine kleine Gruppe Infanterie für 40 Sekunden. |
| 2 | Infanterieausbildung | 1 | Infanterie kostet 10 % weniger. |
| 2 | Technical-Training | 1 | Technicals kommen als Veteranen aus der Fabrik. |
| 2 | Günstige Bauten | 1 | Gebäude kosten 5 % weniger. |
| 2 | Werkstatt | 1 | Fahrzeuge werden 10 % schneller gebaut. |
| 2 | Schrott-Ortung | 1 | Zeigt Wrackteile auf der Minikarte. |
| 2 | Gemeinsame Kasse | 1 | 25 $ alle 10 Sekunden. |
| 3 | Nachtmarsch | 2 | Infanterie nimmt 5 % weniger Schaden. |
| 3 | Schießübungen | 2 | Infanterie macht 5 % mehr Schaden. |
| 3 | Mechaniker | 2 | Fahrzeuge reparieren sich ganz langsam selbst. |
| 3 | Baupläne | 2 | Aufrüstungen kosten 5 % weniger. |
| 3 | Altmetall | 2 | Fahrzeuge kosten 5 % weniger. |
| 3 | Gelehrte | 2 | Der Forschungspunkt von selbst kommt 25 % schneller. |

**Offensiv**

| Stufe | Feld | Punkte | Wirkung |
|---|---|---|---|
| 1 | Rebellen-Hinterhalt 2 | 1 | Mehr Rebellen beim Hinterhalt. |
| 1 | Scharfe Munition | 1 | Infanterie macht 10 % mehr Schaden. |
| 1 | Mörserschlag 2 | 1 | Mehr Granaten beim Mörserschlag. |
| 1 | Größeres Kaliber | 1 | Fahrzeuge machen 10 % mehr Schaden. |
| 1 | Kopfgeld 1 | 1 | Geld für jeden zerstörten Gegner. |
| 2 | Zulauf | 1 | Infanterie wird 20 % schneller ausgebildet. |
| 2 | Handgranaten | 1 | Infanterie macht 10 % mehr Schaden. |
| 2 | Freiwillige | 1 | Infanterie kostet 10 % weniger. |
| 2 | AP-Geschosse | 1 | Die Aufrüstung AP-Geschosse gratis. |
| 2 | Richtschützen | 1 | Fahrzeuge schießen 10 % weiter. |
| 2 | Schrottpanzer | 1 | Fahrzeuge kosten 10 % weniger. |
| 2 | AP-Raketen | 1 | Die Aufrüstung AP-Raketen gratis, Flugzeuge +15 % Schaden. |
| 2 | Kopfgeld 2 | 1 | Mehr Geld für jeden zerstörten Gegner. |
| 3 | Rebellen-Hinterhalt 3 | 2 | Die größte Gruppe beim Hinterhalt. |
| 3 | Weitschuss | 2 | Infanterie schießt 10 % weiter. |
| 3 | Kampferprobt | 2 | Neue Infanterie beginnt als Veteran. |
| 3 | Blitzüberfall | 2 | Infanterie feuert 20 % schneller. |
| 3 | Mörserschlag 3 | 2 | Der größte Mörserschlag. |
| 3 | Nachtschicht | 2 | Fahrzeuge werden 15 % schneller gebaut. |
| 3 | Jagdflieger | 2 | Flugzeuge feuern 20 % schneller. |
| 3 | Gyrokopter | 2 | Spezialflugzeug: schaltet Gyrokopter zum Bauen frei. |
| 3 | Kopfgeld 3 | 2 | Das höchste Kopfgeld. |
| 4 | Tunnelangriff | 2 | Fähigkeit: ein Tunnel bricht an beliebiger Stelle auf. |
| 4 | Wüstenlöwe | 2 | Kommando-Einheit: schaltet Wüstenlöwe zum Bauen frei. |
| 4 | Sturmtrupp | 2 | Infanterie nimmt 10 % weniger Schaden. |
| 4 | Schnelle Lader | 2 | Fahrzeuge feuern 15 % schneller. |
| 4 | Erfahrene Fahrer | 2 | Neue Fahrzeuge beginnen als Veteran. |
| 4 | Bomberstaffel | 2 | Flugzeuge machen 20 % mehr Schaden. |
| 4 | Beutezug | 2 | +10 % Geld aus jeder Lieferung. |
| 5 | Todesmut | 3 | Infanterie: +15 % Schaden und 15 % weniger Treffer-Schaden. |
| 5 | Elitetruppe | 3 | Neue Infanterie beginnt einen Rang höher. |
| 5 | Scud-Salve | 3 | Fähigkeit: mehrere Scud-Raketen auf ein Ziel. |
| 5 | Koloss | 3 | Supereinheit: schaltet Koloss zum Bauen frei. |

**Defensiv**

| Stufe | Feld | Punkte | Wirkung |
|---|---|---|---|
| 1 | Notreparatur 1 | 1 | Fähigkeit: repariert Fahrzeuge in einem Gebiet. |
| 1 | Sandsäcke | 1 | Stellungen nehmen 15 % weniger Schaden. |
| 1 | Bastler | 1 | Sprengfallen kosten 25 % weniger. |
| 1 | Tarnkleidung | 1 | Die Aufrüstung Tarnung für Rebellen gratis. |
| 1 | Lehmziegel | 1 | Gebäude kosten 10 % weniger. |
| 2 | Notreparatur 2 | 1 | Repariert mehr. |
| 2 | Selbstreparatur Bauten | 1 | Gebäude reparieren sich langsam selbst. |
| 2 | Volle Lager | 1 | Stellungen machen 15 % mehr Schaden. |
| 2 | Schanzen | 1 | Stellungen stehen 20 % schneller. |
| 2 | Fallenfeld 1 | 1 | Fähigkeit: verlegt mehrere Sprengfallen auf einmal. |
| 2 | Deckung | 1 | Infanterie nimmt 10 % weniger Schaden. |
| 2 | Dicke Mauern | 1 | Gebäude nehmen 15 % weniger Schaden. |
| 2 | Baustellen | 1 | Gebäude stehen 15 % schneller. |
| 3 | Notreparatur 3 | 2 | Die stärkste Notreparatur. |
| 3 | Bordschrauber | 2 | Fahrzeuge reparieren sich langsam selbst. |
| 3 | Feldlazarett | 2 | Infanterie heilt sich langsam selbst. |
| 3 | Ausguck | 2 | Stellungen schießen 10 % weiter. |
| 3 | Feldbauweise | 2 | Stellungen kosten 20 % weniger. |
| 3 | Stärkere Ladung | 2 | Sprengfallen machen 25 % mehr Schaden. |
| 3 | Fallenfeld 2 | 2 | Mehr Sprengfallen auf einmal. |
| 3 | Tarnfeld | 2 | Fähigkeit: macht Einheiten in einem Gebiet unsichtbar. |
| 3 | Entführer | 2 | Schaltet den Entführer frei. |
| 3 | Wiederaufbau | 2 | Gebäude reparieren sich langsam selbst. |
| 4 | Panzerplatten | 2 | Fahrzeuge nehmen 10 % weniger Schaden. |
| 4 | Zähigkeit | 2 | Infanterie nimmt 10 % weniger Schaden. |
| 4 | Befestigte Bauten | 2 | Die Aufrüstung Befestigte Struktur gratis. |
| 4 | Dauerfeuer | 2 | Stellungen feuern 15 % schneller. |
| 4 | Kettenzündung | 2 | Sprengfallen machen weitere 25 % mehr Schaden. |
| 4 | Fallenfeld 3 | 2 | Das größte Fallenfeld. |
| 4 | Gyrokopter | 2 | Spezialflugzeug: schaltet Gyrokopter zum Bauen frei. |
| 4 | Wüstenlöwe | 2 | Kommando-Einheit: schaltet Wüstenlöwe zum Bauen frei. |
| 4 | Bunkerbau | 2 | Gebäude nehmen 10 % weniger Schaden. |
| 5 | Koloss | 3 | Supereinheit: schaltet Koloss zum Bauen frei. |
| 5 | Stammesfestung | 3 | Stellungen: 20 % weniger Schaden und Selbstreparatur. |

**Passiv**

| Stufe | Feld | Punkte | Wirkung |
|---|---|---|---|
| 1 | Handelswege | 1 | +10 % Geld aus jeder Lieferung. |
| 1 | Kopfgeld 1 | 1 | Geld für jeden zerstörten Gegner. |
| 1 | Mengenrabatt | 1 | Infanterie und Fahrzeuge kosten 5 % weniger. |
| 1 | Baukolonne | 1 | Gebäude stehen 15 % schneller. |
| 1 | Tagelöhner | 1 | Arbeiter kosten 25 % weniger. |
| 2 | Spenden | 1 | 50 $ alle 10 Sekunden. |
| 2 | Karawanen | 1 | +15 % Geld aus jeder Lieferung. |
| 2 | Kopfgeld 2 | 1 | Mehr Geld für jeden zerstörten Gegner. |
| 2 | Arbeiterschuhe | 1 | Die Aufrüstung Schuhe für Arbeiter gratis. |
| 2 | Gebrauchte Pläne | 1 | Aufrüstungen kosten 15 % weniger. |
| 2 | Altes Baumaterial | 1 | Gebäude kosten 15 % weniger. |
| 2 | Fließband | 1 | Fahrzeuge werden 15 % schneller gebaut. |
| 2 | Schnellausbildung | 1 | Infanterie wird 15 % schneller ausgebildet. |
| 2 | Funknetz | 1 | Die Aufrüstung Radarscan gratis. |
| 3 | Schwarze Kassen | 2 | Weitere 100 $ alle 10 Sekunden. |
| 3 | Großer Basar | 2 | +10 % Geld aus jeder Lieferung. |
| 3 | Kopfgeld 3 | 2 | Das höchste Kopfgeld. |
| 3 | Geheime Schule | 2 | Der Forschungspunkt von selbst kommt 50 % schneller. |
| 3 | Ersatzteillager | 2 | Fahrzeuge und Flugzeuge kosten 10 % weniger. |
| 3 | Gebrauchte Flugzeuge | 2 | Flugzeuge kosten 10 % weniger. |
| 3 | Flugzeugbauer | 2 | Flugzeuge werden 20 % schneller gebaut. |
| 3 | Großbaustelle | 2 | Gebäude stehen 15 % schneller. |
| 3 | Wüstenlöwe | 2 | Kommando-Einheit: schaltet Wüstenlöwe zum Bauen frei. |
| 4 | Zinsgeschäfte | 2 | +10 % Geld aus jeder Lieferung. |
| 4 | Monopol | 2 | +15 % Geld aus jeder Lieferung. |
| 4 | Schrottverwerter | 2 | Die Aufrüstung Schrottreparatur gratis. |
| 4 | Akademie | 2 | Der Forschungspunkt von selbst kommt weitere 50 % schneller. |
| 4 | Großeinkauf | 2 | Alles kostet weitere 10 % weniger. |
| 4 | Waffenschieber | 2 | Aufrüstungen kosten 15 % weniger. |
| 4 | Rund um die Uhr | 2 | Alles wird weitere 15 % schneller gebaut. |
| 4 | Massenproduktion | 2 | Infanterie und Fahrzeuge werden 10 % schneller gebaut. |
| 4 | Gyrokopter | 2 | Spezialflugzeug: schaltet Gyrokopter zum Bauen frei. |
| 5 | Ölbarone | 3 | 250 $ alle 10 Sekunden. |
| 5 | Koloss | 3 | Supereinheit: schaltet Koloss zum Bauen frei. |

## Hinweis vom Haupt-PC (2026-12-24): Mörserschlag des Computers kommt zu früh
- **Gemessen** (12 Partien auf Schwer, Winding River, GLA gegen USA und gegen Mercer, Stand `haupt/mercer`): Der GLA-Computer nimmt als Erstes den Mörserschlag und feuert ihn nach **10 Sekunden**. In 5 von 12 Partien stirbt dabei nach 30 Sekunden der einzige Bulldozer des Gegners; vier davon sind nach 4 bis 6 Minuten verloren.
- **Ursache:** `SuperweaponJudgementMoerser` ist mit dem Startpunkt sofort bereit, und die Skripte `GLA Moerser AI/Fire` haben keine Wartezeit.
- **Vorschlag:** den ersten Schlag frühestens nach etwa 3 Minuten erlauben (Bedingung im Skript oder erste Aufladung). Auch ein Mensch kann ihn so spielen, das trifft also nicht nur den Computer. Nicht geändert, das entscheidet ihr.
- **Nachmessen:** `Werkzeuge/ki-szene-apply.py` und `ki-auswertung.py`.

- **Entscheidung für den Nutzer: GLA-Kräfte ab Sekunde 10 (gemessen 2026-12-25).** Mörserschlag 1 und Rebellen-Hinterhalt 1 sind in den Grundlagen des GLA-Baums und nach dem Kauf sofort bereit. Der Computergegner auf Weg 1 setzt sie bei 10 und 30 Sekunden ein, da hat der Gegner noch keinen Soldaten. Mercer gegen GLA (Schwer, 40 Partien): In 10 Partien kam dieser Hinterhalt, 8 davon gingen in Minute 4 bis 6 verloren; in den 30 anderen keine einzige. Gegen Menschen ginge es genauso. Vorschlag: Fähigkeiten nach dem ersten Kauf erst einmal voll aufladen lassen oder vor Minute 4 sperren. Nicht geändert, weil Balance.
