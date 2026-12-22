# GLA-Panzer (Kollege)

Wunsch des Nutzers 2026-12-22: neue Panzer für alle GLA-Fraktionen, „alle komplett anders“, vier je Fraktion, dazu je eine Supereinheit, die man nur einmal bauen kann.

**Stand 2026-12-22 nachts: spielbar, verteilt als Build 72/73.** Zweig `kollege/gla-panzer` (`2de02799ab`, baut auf `kollege/gla-infanterie` auf; an der Engine ist nichts geändert). Modelle: `scripts/models/gla_panzer` → `GlaPanzerZH.big` (158 MB, 192 Dateien; braucht `GlaLuftwaffeZH.big`). Spieldaten: `GameData/Judgement/gla_panzer.py`, `gla_luft_ki.py`, `Texte/GlaPanzer.txt`, `Ableitungen/GlaPanzer.txt` → `JudgementDaten.big`. **Beim nächsten Release sind es damit zehn `.big`.**

| Fraktion | Einheit | Kosten | Bauzeit | Leben | Wirkung |
|---|---|---|---|---|---|
| GLA | Wüstenfuchs | 500 $ | 8 s | 240 | Schneller Späher auf sechs Rädern mit Zwillingskanone. |
| GLA | Amboss | 1200 $ | 14 s | 800 | Breiter Rammpanzer mit zwei Rohren. Überrollt auch Fahrzeuge. |
| GLA | Wüstendonner | 1100 $ | 14 s | 260 | Halbkettenfahrzeug mit schwerer Haubitze. Große Reichweite, braucht Abstand zum Ziel. |
| GLA | Horcher | 900 $ | 12 s | 300 | Fahrende Radarstation mit vier Flugabwehrraketen. Liefert das Radar und entdeckt getarnte Einheiten. |
| GLA | **Koloss** | 5000 $ | 60 s | 2800 | Supereinheit, nur einmal zugleich. Rollende Festung: Zwillingsgeschütz vorn, Flugabwehrturm hinten. |
| Toxin | Speier | 600 $ | 9 s | 280 | Schlanker Kettentank, der einen weiten Giftstrahl sprüht. Räumt besetzte Gebäude. |
| Toxin | Kröte | 1000 $ | 12 s | 650 | Runder Kuppelpanzer, dessen Giftgranaten eine kleine Lache hinterlassen. |
| Toxin | Gaswerfer | 1100 $ | 14 s | 260 | Sechs Mörserrohre verteilen Gaskanister über eine große Fläche. |
| Toxin | Schnüffler | 800 $ | 11 s | 320 | Achtrad-Spürpanzer mit Sensorbalken und Giftgewehr. Liefert das Radar und entdeckt getarnte Einheiten. |
| Toxin | **Seuchenbringer** | 5000 $ | 60 s | 2400 | Supereinheit, nur einmal zugleich. Fahrende Giftfabrik mit zwei Kanonen; eine Giftwolke schadet allen Feinden in der Nähe. |
| Stealth | Viper | 900 $ | 12 s | 380 | Flacher Panzerjäger ohne Turm mit langem Rohr. Getarnt, solange er steht und nicht schießt. |
| Stealth | Gecko | 600 $ | 9 s | 180 | Winziger, flinker Raketenträger. Getarnt, bis er schießt. |
| Stealth | Nachtwerfer | 1300 $ | 15 s | 240 | Zwölf Raketen in einer Salve. Getarnt, solange er steht und nicht schießt. |
| Stealth | Schleier | 1000 $ | 12 s | 350 | Getarnter Störpanzer: legt Fahrzeuge lahm und lenkt Raketen ab. Liefert das Radar und entdeckt getarnte Einheiten. |
| Stealth | **Basilisk** | 4500 $ | 60 s | 2000 | Supereinheit, nur einmal zugleich. Getarnter Riese mit weit reichender Kanone und sechs Raketenschächten. |
| Demolition | Rollbombe | 400 $ | 7 s | 160 | Kleine Bombe auf Ketten. Fährt zum Ziel und sprengt sich. |
| Demolition | Brecher | 1300 $ | 15 s | 900 | Sturmpanzer mit riesigem Mörser für kurze Entfernung. |
| Demolition | Fassschleuder | 700 $ | 11 s | 220 | Lastwagen mit Katapult, das brennende Sprengfässer wirft. Billig und weit reichend. |
| Demolition | Funkpanzer | 900 $ | 12 s | 300 | Panzer mit Funkmast und zwei Raketenkörben. Liefert das Radar und entdeckt getarnte Einheiten. |
| Demolition | **Weltuntergang** | 5000 $ | 60 s | 2600 | Supereinheit, nur einmal zugleich. Trägt eine riesige Rakete und zwei Mörser. Explodiert gewaltig, wenn sie zerstört wird, auch gegen eigene Truppen. |

Fett = Supereinheit: braucht den Palast, nur eine zugleich (`MaxSimultaneousOfType`, zählt auch die Bauschlange). Die Artillerie braucht ebenfalls den Palast, außer der Fassschleuder.

**Panzerschmiede:** eigenes Gebäude je Fraktion (2000 $, braucht den Waffenhändler), weil dessen Leiste voll ist. Knopf auf Platz 11 der Arbeiter; bei Demolition auf der zweiten Seite (Scheingebäude), dazu unsichtbar auf Platz 15, damit der Computergegner sie bauen kann.

**Riesenrakete:** Knopf am Weltuntergang, Reichweite 200 bis 450, 45 s Nachladen. Von selbst schießt er nur die Mörser; der Computergegner darf sie über Skripte nutzen.

**Geprüft:** alle 20 gebaut, gefahren, geschossen; zweite Supereinheit wird abgelehnt; Aufrüstungen, Tarnung, Störstrahl, Radar; Wiederaufbau aus dem Loch; Nacht; KI-Partie zweimal gleich (181 Prüfsummen), jeder Computergegner baut Schmiede und Panzer; Bildrate mit 120 neuen Fahrzeugen 76 gegen 77,5 mit 120 alten (World of Tanks lief mit, nur der Vergleich zählt).

**Offen:** Balance im echten Spiel, Mehrspieler, zweite Knopfseite bei Demolition nur in den Daten geprüft, Schnee nicht angesehen.

**Testen:** `D:\ZH-Messung\werkzeuge\gla-pz-apply.py` (TEST-ONLY), `D:\ZH-Messung\gla-panzer\neubau.sh`, `kopflos.py`, `bilder.sh`, `ki.py`. Spielbar in `D:\ZH-Messung\gla-test\Starten.bat`.
