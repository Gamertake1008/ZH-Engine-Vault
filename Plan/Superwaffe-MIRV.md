# Superwaffe MIRV — „Skyfire Protocol“ (Nuklear-General)

Wunsch des Nutzers 2026-12-16: Die Atomrakete des Nuklear-Generals (Tsing Shi Tao) trifft nur einen Punkt, in großen 3v3-Partien mit verteilten Basen zu schwach. Ersatz durch den **Thermonuklearen MIRV-Silokomplex** mit der Fähigkeit **„Skyfire Protocol“**. Festgelegt im Gespräch mit dem Kollegen (Fragerunde 2026-12-16).

## Festlegungen des Nutzers
| Punkt | Entscheidung |
|---|---|
| Wer | **Nur Nuklear-General**; normales China, Panzer- und Infanterie-General behalten die alte Atomrakete |
| Gebäude | **Komplett neues 3D-Modell, baut der Haupt-PC**; Kollege fängt erst an, wenn das Modell da ist (kein Platzhalter) |
| Name | Fähigkeit „Skyfire Protocol“ (auch im Superwaffen-Timer oben rechts), Gebäude „Thermonuklearer MIRV-Silokomplex“ |
| Aufladen | **7 Minuten** (vorher 6) |
| Kosten/Bauzeit/Strom | **+50 %** gegenüber dem heutigen Atomsilo des Nuklear-Generals |
| Anzahl | **immer höchstens 1** je Spieler, unabhängig von der Superwaffen-Einstellung |
| Zielen | **4 Klicks nacheinander**: Hauptziel, dann 3 Nebenziele; Nebenziele höchstens so weit vom Hauptziel wie der **heutige Explosionsradius der Atomrakete**. Abbruch (Rechtsklick/Esc) vor dem 4. Klick: **nichts wird abgefeuert**, Waffe bleibt geladen |
| Gegner-Warnung | **keine Markierung** der Einschlagpunkte; Ansage beim Abschuss **hören alle** wie heute |
| Flug | Rakete teilt sich kurz vor dem Boden **sichtbar** (Blitz, vier Köpfe fliegen auseinander) |
| Reihenfolge | **Nebenköpfe zuerst**, dann der Hauptkopf |
| Hauptkopf | **~125 %** der heutigen Atomrakete des Nuklear-Generals (Schaden und Radius) |
| Nebenköpfe | je **ein Drittel** der heutigen Atomrakete |
| EMP | beim Aufprall, Ring bis **1,5× Explosionsradius**, lähmt **gegnerische Fahrzeuge und Verteidigung/Gebäude** 4 s (Infanterie und Flugzeuge nicht) |
| Strahlung | alle vier Einschläge ergeben eine zusammenhängende Zone, **1,5× so lange** wie heute; **nur eigene Einheiten** sind abgeschirmt (Verbündete nehmen Schaden) |
| Spuren | Krater + Brandflecken an allen vier Punkten (Hauptkopf groß wie heute, Nebenköpfe kleiner), dazu Glut/Brocken |
| Ton | eigene Ansage als **Computerstimme** (Sprachsynthese mit Funkfilter, offline, z. B. Windows SAPI), dazu eigene Startgeräusche; vier hörbare Einschläge |
| KI | nutzt die Waffe; Hauptziel wie bisher, **Nebenziele automatisch** auf die wertvollsten Gebäude im Umkreis |

## Umsetzung (Entwurf Kollege, noch nicht begonnen)
- Daten in `JudgementDaten.big` (Nuklear-General-Objekte `Nuke_ChinaNuclearMissileLauncher`, Spezialfähigkeit, Waffen, OCL, Texte DE/EN, Ton).
- Code (hinter Schalter, logisch deterministisch): Zielen mit 4 Punkten im Steuerungsbefehl (Netzwerkbefehl braucht 4 Positionen), Abschuss mit 4 Zielen, Teilung des Geschosses, EMP-Ring nur für Fahrzeuge/Gebäude, Strahlung mit Eigentümer-Ausnahme, KI-Zielwahl, Höchstzahl 1.
- Alte Replays mit Atomraketen des Nuklear-Generals passen danach nicht mehr; alle Spieler brauchen dieselbe Version (Launcher).

## Offen
- 3D-Modell vom Haupt-PC (Name der W3D-Datei und Animationen für Öffnen/Abschuss mitteilen).

## Stand Code (Kollege 2026-12-16, Zweig `kollege/mirv` `59c5d80e6`, gepusht, Basis `kollege/fahr-ki` = Build 30)
- **Fertig, gebaut:** `OCLSpecialPower` kennt `MirvTargets`, `MirvRadius`, `MirvOCL` (INI). Abschuss: erst die Neben-OCLs, dann das Haupt-OCL. Nebenziele = geklickte Punkte (auf `MirvRadius` begrenzt); fehlen welche (KI, Skript, altes Spiel), nimmt die Logik die teuersten gegnerischen Gebäude im Umkreis (feste Reihenfolge, Mindestabstand 0,3 × Radius), sonst Punkte auf einem Kreis → **KI-Zielwahl damit erledigt**.
- Netzwerk: `MSG_DO_SPECIAL_POWER_AT_LOCATION` hängt die Nebenziele als weitere Orts-Argumente an; `GameLogicDispatch` liest sie (nur Orts-Argumente nach dem Quellobjekt) und reicht sie über `OCLSpecialPower::setPendingExtraTargets` weiter.
- Zielen: `CommandXlat` sammelt Hauptziel + Nebenziele (Klick außerhalb des Radius wird ignoriert), der Zielmodus bleibt bis zum letzten Klick an; Verlassen des Zielmodus (`InGameUI::setGUICommand`) vergisst die Klicks = **Abbruch feuert nichts**.
- Geprüft: ohne MIRV-Daten Logik-Prüfsummen aller 10 Prüf-Replays gleich wie Build 30.
- **Offen (Reihenfolge):** Daten für den Nuklear-General (Silo +50 %, 7 min, höchstens 1, Haupt-OCL 125 %, Neben-OCL ⅓, Texte „Skyfire Protocol“); Markierung der gewählten Punkte beim Zielen; EMP-Ring 1,5× nur Fahrzeuge/Gebäude 4 s; Strahlung 1,5× lang, eigene Einheiten abgeschirmt; sichtbare Teilung der Rakete; Computerstimme + Töne; Modell vom Haupt-PC einsetzen; Test im Gefecht.
