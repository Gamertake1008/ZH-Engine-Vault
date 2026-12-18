# Ingame-UI: Stil, Farbe, eigene Hotkeys (Kollege, 2026-12-18)

Wunsch des Nutzers: „Ich will nun die UI anpassen, welche Ingame gezeigt wird. Der Still soll frei wählbar (Farbe, beim Still soll es 6 varianten geben) sein, zudem soll jeder die Hotkeys von gebäuden/Panzern etc. frei einstellen können.“

## Festlegungen des Nutzers (Fragerunde 2026-12-18)
| Punkt | Entscheidung |
|---|---|
| Wo einstellen | **im Spiel, Optionsmenü** (neue Seite), gespeichert je Spieler, gilt in jeder Partie; nicht im Launcher |
| 6 Stile | **Kollege schlägt vor**, Nutzer wählt/ändert. Entwurf 1 (Klassisch, Dunkel-minimal, Militär, Stahl, Glas, Taktik-Linie): Nutzer „nimm bitte andere stille“. Entwurf 2: 1 Kommandozentrale, 2 Wüstenfestung, 3 Arktis, 4 Carbon, 5 Röhrenmonitor, 6 Paradeuniform; Nutzer: „2 und 6 sind arsch“. Entwurf 3: 1 Kommandozentrale, 2 **Nachtsicht** (neu), 3 Arktis, 4 Carbon, 5 Röhrenmonitor, 6 **Hologramm** (neu, schwebende Knöpfe ohne feste Leiste) |
| Farbe färbt | Leiste und Rahmen, Knopf-Ränder, Schrift und Anzeigen (Geld, Strom, Timer, Tooltips) — **freie Farbe (Farbrad)** |
| Hotkeys | **pro Knopf frei** (Bau, Einheiten, Fähigkeiten, Upgrades), Doppelbelegung in derselben Knopfleiste wird angezeigt |

## Wie es heute ist (Code)
- Steuerleiste: `ControlBarScheme` je Seite/General (`Data\INI\ControlBarScheme.ini`: `America8x6`, `ChinaNukeGeneral8x6` …) mit Bildern (`SA…`, `SC…`, `SG…`) und Farben (`CommandBarBorderColor`, `ButtonBorderBuild/Action/Upgrade/SystemColor`, `BuildUpClockColor`). Code: `Core/GameEngine/Source/GameClient/GUI/ControlBar/ControlBarScheme.cpp`, `ControlBar.cpp`, `W3DControlBar.cpp`.
- Hotkeys: aus dem `&` im Knopftext der CSF (`HotKeyManager::searchHotKey`, `Core/GameEngine/Source/GameClient/MessageStream/HotKey.cpp`); beim Füllen der Knopfleiste `addHotKey(Fenster, Taste)`.

## Bauplan (Entwurf)
1. **Einstellungen speichern:** `Options.ini` bekommt `UIStyle = 1..6` und `UIColor = R G B`; Hotkeys in eigener Datei `Hotkeys.ini` im Benutzer-Datenordner (`<CommandButton-Name> = <Taste>`), fehlt ein Eintrag gilt das `&` aus dem Text.
2. **Farbe:** beim Laden des Schemas die Rahmen-/Knopf-/Textfarben aus `UIColor` ableiten (Knopfarten behalten ihre Unterscheidung über Helligkeit), Bilder der Leiste mit der Farbe getönt zeichnen.
3. **Stile:** je Stil ein Satz Leistenbilder (fraktionsneutral, außer Stil 1 = heutige Fraktionsbilder), erzeugt per Skript wie die HD-Texturen; Schema-Wahl `<Seite><Stil>` mit Rückfall auf das heutige.
4. **Hotkeys anwenden:** beim Füllen der Knopfleiste die Taste aus `Hotkeys.ini` statt aus dem `&`, Taste im Knopf anzeigen; Doppelbelegung in derselben Leiste rot markieren.
5. **Optionsseite** „Oberfläche“: Stil-Auswahl mit Vorschau, Farbrad, Liste aller Knöpfe nach Fraktion → Gebäude/Einheit/Fähigkeit, Klick + Taste drücken, „zurücksetzen“.
- Nur Darstellung und Eingabe: Hotkeys erzeugen dieselben Befehle wie ein Klick, die Logik und Replays bleiben gleich (prüfen: Prüf-Replays 10/10).

## Offen
- Nutzer wählt die 6 Stile anhand von Entwurf 3 (Bild im Chat 2026-12-18).
