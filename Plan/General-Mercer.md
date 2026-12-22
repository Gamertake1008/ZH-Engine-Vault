# General „Cortex“ Mercer (USA, Cybernetik)

Neuer, **zusätzlicher** vierter USA-General. Kein vorhandener General wird ersetzt. Festgelegt mit dem Nutzer am 2026-12-22 (Fragerunde). **Stand: nur Konzept, nichts gebaut.** Baut: **Haupt-PC allein**. Contra ist nur Vorbild, keine Dateien daraus ([[Entscheidungen]]).

## Grundregeln
- **Nur eigene Einheiten**, nichts aus dem normalen USA-Programm. Wenige, teure, bemannte Einheiten.
- **Alle Einheiten haben einen Energieschild**: zweiter Lebensbalken, **überall +50 % des Lebens**. Fängt zuerst allen Schaden ab, lädt nach einigen Sekunden ohne Treffer wieder auf.
- **Zu wenig Strom: alle Schilde auf der ganzen Karte sofort aus.**
- **EMP setzt Schilde sofort auf null.** Sonst bricht nichts Schilde besonders gut. Die GLA hat kaum EMP; ihr Konter ist der Angriff auf die Kraftwerke (Nutzer: reicht, nach Testspielen neu entscheiden).
- **Anfang der Partie: richtig schwach**, braucht in den ersten rund 6 Minuten Mitspieler.
- Vorerst das heutige Rangsystem; ein neues kommt später für alle Generäle zusammen.

## Aussehen und Ton
- Glatte Science-Fiction, helle runde Formen. **Alle Gebäude und Einheiten neue eigene Modelle.**
- Schilde, Railgun, Plasma: **schönes Neon-Lila**, sorgfältig gemacht. Klar anders als das Magenta der Partikelkanone des Superwaffen-Generals (`R:255 G:0 B:255`).
- Schild **nur bei Treffern** sichtbar: Sechsecke an der Trefferstelle, Splitter beim Zerbrechen.
- Stimmen: Original-USA-Stimmen, robotischer bearbeitet; muss gut klingen.

## Einheiten
| Einheit | Preis | Festgelegt |
|---|---|---|
| Cyborg-Trooper | 400 $ | Pulsgewehr; immun gegen Gift und Strahlung, von leichten Fahrzeugen nicht überrollbar, heilt sich langsam außerhalb des Kampfes |
| Titan-Exosuit | 900 $ | Schwere Infanterie mit Schulter-Railgun gegen Panzer; ein Scharfschütze tötet ihn nicht mit einem Schuss |
| Ghost (Held) | offen | Dreht Türme für 10 s um; getarnt, lautlose Waffe gegen Infanterie. Schild nur ohne Tarnung. Kein C4, legt keine Fahrzeuge lahm |
| Vanguard-Cyberpanzer | 1250 $ | Kampfpanzer mit Gaußkanone |
| Phantom-Schwebepanzer | 1100 $ | Schnell; fährt über Land, Wasser und Minen, nicht über Klippen |
| Railgun-Artillerie | offen | Stellt sich zum Schießen auf, sehr weit, durchschlägt |
| Laser-Fahrzeug | offen | Mobile Luftabwehr, auch gegen Infanterie |
| Atlas-Kampfläufer | 2800 $ | Ab Strategiezentrum, unbegrenzt. Zwillings-Plasmakanonen, Laser gegen Raketen. Zertritt auch Fahrzeuge |
| **Super-Mech** (Name offen) | 7500 $ | Nur einer zugleich, ab Rang 5, **kostet Generalspunkte**, braucht das Strategiezentrum. Plasma gegen Panzer, Raketen gegen Flugzeuge, zertritt Fahrzeuge |
| Naniten-Reparaturdrohne | offen | Repariert Fahrzeuge, lädt Schilde, auch bei Verbündeten |
| EMP-Zecke | offen | Getarnt; klammert sich an ein Fahrzeug, lähmt es 8 s und **explodiert danach** mit etwas Schaden |
| Ionen-Raptor | offen | **Nur gegen Bodenziele**; hindert Artillerie einige Sekunden am Schießen |
| Abfangjäger | offen | Nur gegen Flugzeuge |
| Plasma-Bomber | offen | Gegen Gebäude |
| Schwebender Transporter | offen | Sammelt Nachschub wie der Chinook |

**Railgun-Durchschlag:** nur Feinde; volle Wirkung am ersten Ziel, danach schwächer, höchstens etwa 4 Ziele.

## Gebäude (Besonderheiten)
- **Railgun-Turm:** gegen Panzer, durchschlägt.
- **Phalanx-Turm:** gegen Flugzeuge **und bewusst auch gegen Infanterie**.
- **Schildkuppel-Gebäude:** schützt alles darunter, braucht sehr viel Strom.
- **Serverfarm:** macht Geld aus überschüssigem Strom.
- Fusionsreaktoren als Kraftwerke, Superwaffen-Gebäude.

## Superwaffe: Aegis-Kuppel (nur Support)
- An beliebiger Stelle, **45 s**, alle **6 min**. Ersetzt die Ionen-Kaskade aus dem ersten Entwurf (Nutzer: der General ist schon stark genug).
- Nur Mercer und Verbündete schießen hinaus; **gegnerische Schüsse prallen ab**.
- Gegner können von außen nichts tun außer abwarten und kommen nicht hinein. Wer beim Erscheinen schon drin steht, bleibt drin und kämpft normal.
- **Eine gegnerische Superwaffe wird abgefangen, die Kuppel zerbricht dabei.**
- **Nur auf aufgedecktem Gebiet auslösbar** (Nutzer 2026-12-22).
- **Sperrzone nur um gegnerische Kommandozentralen**; die von Verbündeten zählen nicht, andere Gebäude auch nicht (Nutzer 2026-12-22). Größe der Zone noch festzulegen.

## Generalspunkte
| Rang | Fähigkeit |
|---|---|
| 1 | Schild-Kondensatoren: laden 25 % schneller |
| 1 | System-Scan: deckt Getarntes und gegnerische Bauschlangen in einem Gebiet auf |
| 3 | Exosuit-Abwurf: 3 Titan-Exosuits per Landekapsel |
| 5 | **+35 % Schildleben** (statt der gestrichenen Cyber-Übertaktung) |
| 5 | Overlord-Virus: übernimmt bis zu 3 Fahrzeuge für 15 s, 3 s vorher Gitter am Boden. Einmalige Supereinheiten sind immun |
| 5 | Freischaltung des Super-Mechs |

## Technik
- **Neu zu bauen (Logik, muss deterministisch sein):** Energieschild, Kopplung an den Strom, Durchschlag in einer Linie, Aegis-Kuppel und Schildkuppel, Türme und Fahrzeuge auf Zeit übernehmen, Geld aus Strom.
- **Schon in der Engine:** Lähmung (`EMPUpdate`, `SubdualDamageHelper`), Laser gegen Raketen (`PointDefenseLaserUpdate`), Tarnung, Grenze je Einheit (`MaxSimultaneousOfType`).
- Neue exe und neue Daten, alte Replays passen danach nicht mehr.

## Reihenfolge
1. **Schild-Technik** an einem vorhandenen Panzer: Verhalten, Strom, EMP, Treffer-Effekt in Lila. Nutzer nimmt ab.
2. Danach die übrige Technik, Einheiten, Gebäude, Luftwaffe, Superwaffe, Generalspunkte (Reihenfolge noch nicht besprochen).
3. Zuletzt der Computergegner.
4. Verteilt wird **erst, wenn alles komplett ist**.

## Offen
- Preise oben mit „offen“, Leben, Schaden, Bauzeiten, Stromverbrauch; Wartezeit und Tempo beim Aufladen der Schilde.
- Rang 3 bekommt eine zweite Fähigkeit (Nutzer: „machen wir danach“).
- Name des Super-Mechs.
- Engine-Zweig: Die GLA-Zweige des Kollegen sind noch nicht in `dx11`. Vor dem Start klären, worauf Mercer aufbaut.
