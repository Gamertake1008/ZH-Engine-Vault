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

## Stand (2026-12-18, Zweig `kollege/ingame-ui` von dx11 2b12631167, gepusht bis b248283465)
- Nutzer: Entwurf 3 „Passt, fang an“. Stile: 0 Original, 1 Kommandozentrale, 2 Nachtsicht, 3 Arktis, 4 Carbon, 5 Röhrenmonitor, 6 Hologramm.
- Commits b355bd0554 (Stile, Farbe, Hotkeys im Spiel), 8290791d84 (Optionsseite), 4cf46c8a17 (Seite ohne FunctionLexicon).
- **Gespeichert:** `Options.ini` `UIStil = 0..6`, `UIFarbe = R G B` (fehlt = Stilfarbe); `Hotkeys.ini` im Benutzer-Datenordner, `<CommandButton-Name> = <taste>`.
- **Code:** `Core/.../GUI/UIStyle.{h,cpp}` (Einstellungen, Farben); `ControlBarScheme.cpp` (Stilbild + getönter Akzent, bei aktivem Stil für alle Fraktionen die Amerika-Positionen); `ControlBar.cpp` (eigene Taste vor `&`, Hologramm = volle 3D-Sicht); `ControlBarPopupDescription.cpp` (Tooltip „Name  [K]“); `GeneralsMD/.../Menus/UIStyleMenu.cpp` (Seite).
- **Daten** (`JudgementDaten.big`): `ui_stile.py` → `Art\Textures\JGStil<N>{Basis,Akzent}.tga` + `MappedImages\HandCreated\JudgementStile.ini`; `ui_menue.py` → `Window\Menus\JudgementOberflaeche.wnd`, geändertes `OptionsMenu.wnd` (der ungenutzte Knopf `ButtonKeyboardOptions` wird „Oberfläche/Interface“ oben rechts), `JGFarbrad.tga`; Texte `Texte/Oberflaeche.txt`.
- **Im Spiel geprüft** (1280×720, Englisch): Seite aus Hauptmenü und laufender Partie; Stil-Liste, Farbrad, Helligkeit, Taste ändern/zurücksetzen/alle; Doppelbelegung rot + Hinweis; Accept schreibt beide Dateien; im Spiel sofort wirksam (Dozer auf K: K baut, D nicht mehr, Tooltip „[K]“); Hologramm ohne schwarzen Streifen.
- **Fallen:** In einer .wnd darf `TEXT = ""` nicht stehen (`parseText` stürzt ab). Die Seite braucht ein eigenes deckendes Feld (im Optionsmenü decken schwarze Unterfelder, das Rahmenfeld hat Alpha 175). Tasten folgen der **Spielsprache** (`Keyboard.cpp` ~490: Deutsch tauscht Y/Z), nicht der Windows-Tastatur.
- **Werkzeuge:** `D:\ZH-Messung\werkzeuge\ui-foto.ps1` (Foto je Stil, sichert Options.ini), `ui-szene-apply.py` (TEST-ONLY: Karte über `ZH_UI_KARTE` starten, nie committen).

- **Determinismus:** 10/10 Prüf-Replays synchron (`fahr-laeufe.ps1`, Referenzschlüssel), mit Stil 6 und ohne; blitze und messung1 mit und ohne die 17 UI-Dateien in JudgementDaten.big gleich.
- **Falle (gefunden 2026-12-18): neue Namen im `FunctionLexicon` ändern die Spiellogik.** Jeder Name bekommt seine `NameKeyType`-Nummer beim ersten Gebrauch; die Lexikon-Tabellen werden beim Start vor den Spieldaten durchnummeriert, also verschieben neue Einträge die Nummern aller INI-Namen, und die Logik hängt an dieser Reihenfolge (blitze kippte ab Bild 1500, messung1 ab 22100; per Halbierung und Test-Bau ohne die 5 Einträge bewiesen). (Seit `3e11864f7` auf `haupt/mercer` gibt es dafür den eigenen Nummernbereich `OwnNameKeys`, siehe [[Technik-Fallen]]; beim Lexikon noch nicht benutzt.) Neue Menüs deshalb ihre Funktionen per `winSetSystemFunc`/`winSetInputFunc` beim Öffnen setzen lassen, in der .wnd `[None]`.
- Falle beim Prüfen: 64-Bit-exe im Ordner `D:\ZH-Engine-Test-x64-3b` hat dort keine Spieldaten → `sync-pruef.ps1` (ohne `-setCwd`) stürzt beim Start ab; für 64-Bit `fahr-laeufe.ps1` bzw. `D:\ZH-Messung\werkzeuge\ein-replay.ps1` (ein Replay, headless, `-setCwd`) nehmen.

- **Kleine Knöpfe** (dc7f53b4bd, Nutzer „Ja, umfärben“): Optionen, Arbeiter, Chat, Signal, General, Minimieren, Angriffsanzeige haben je Stil eigene Bilder (`ui_stile.py` KNOEPFE, im freien Streifen y 384–512 der Stil-Texturen, MappedImage `JGStil<N>K<Knopf><Zustand>`); `ControlBarScheme::applyUIStyleButtons` tauscht die Schema-Bilder (eigene bleiben gesichert). Der Rand liegt als Overlay darüber, gezeichnet in der Spielerfarbe: neues `PushButtonData::overlayColor` + `GadgetButtonSetOverlayColor` (Standard weiß = unverändert). Die Angriffsanzeige ist kein Knopf: Rand und Symbol fest in der Stilfarbe.
- **Minimap** (ee4a6bdb90, Nutzer wählte „Rahmen passt sich an“): `W3DRadar::draw` zeichnet keine schwarzen Balken mehr, sondern einen Rahmen eng um die Karte (Spielerfarbe, ohne Stil EA-Grau); das feste Minimap-Feld der Stilbilder entfällt. Geprüft auf Iron Dragon (1,96:1) und Killing Fields (0,56:1). Klicks stimmen weiter (`findDrawPositions` unverändert).
- Prüf-Replays nach beiden Schritten 10/10; blitze im Fenster mit Stil 3 alt = neu (59 Prüfpunkte).
- Werkzeuge: `D:\ZH-Messung\werkzeuge\ein-replay.ps1` (jetzt auch `-Fenster`), `pngles.py` (PNG lesen ohne PIL).

- **Erfahrungsleiste** (53f729bc42, cbb82562b4, b248283465): Rahmen je Stil mit Stern (`ui_stile.py` ERFAHRUNG, Textur x 802–823 Punkte, neben der Leiste; die Fläche wird vorher geleert, sonst reicht der Stil-Hintergrund hinein), Rand in der Spielerfarbe. Falle: GeneralsExp liegt UNTER dem Stilbild der Steuerleiste – darum zeichnet mit Stil das Rahmenfenster ExpBarForeground (eigene DrawFunc in ControlBarScheme.cpp) Mulde und Füllung selbst; `W3DCommandBarGenExpDraw` zeichnet dann nichts. In der ui-szene gibt es keinen betrachteten Spieler: Füllung dort nur mit TEST-ONLY `ZH_UI_EXP`. Replays 10/10.

## Offen
- „Reagiert nicht“ in Build 48 und 50 (2026-12-18) war ein Absturz beim Zeichnen, sehr wahrscheinlich seit Build 54 behoben: [[Offene-Fragen]].
- Push + Freigabe durch Nutzer.

## Kleine Anzeigen auf der Leiste (Haupt-PC, 2026-12-25, `haupt/mercer`, nicht verteilt)
- **Restzeit** auf Knöpfen, die laden oder bauen (Sekunden, ab einer Minute m:ss) · **Taste** unten rechts auf jedem Befehlsknopf · **Einkommen pro Minute** links und **Strom verbraucht / erzeugt** rechts neben dem Geldfeld, rot bei Strommangel.
- **Ausgewählte Einheiten** (Porträtfeld rechts): bei mehreren Arten je Art eine Kachel mit Bild, Anzahl und Zustandsbalken (bis 4 Arten 2×2, sonst 3×3, höchstens 9; teuerste zuerst). Klick wählt nur diese Art, Umschalt + Klick nimmt sie heraus. Bei einer Art steht die Anzahl auf dem Porträt. Code: `ControlBarMultiSelect.cpp`, gezeichnet in `W3DRightHUDDraw`; nur die üblichen Auswahl-Nachrichten, Prüfszene `ZH_FAUSWAHL=1`.
- **Gruppen 0 bis 9** (Strg + Zahl) am linken Rand über der Karte: je Gruppe Nummer, Bild der häufigsten Einheit, Anzahl, Zustand; nur belegte Gruppen. Klick = Zahlentaste, zweimal = hinspringen. Eigenes Fenster mit `WIN_STATUS_BELOW`, damit Menüs darüber liegen. Liest die Gruppen über `Squad::getObjectIDs` (ändert nichts, anders als `getAllObjects`, das Tote ausräumt).
- **Was gerade gebaut wird** (oben in der Mitte): je Gebäude, das etwas herstellt, und je Baustelle eine Kachel mit Bild, Restzeit (Baustelle: Prozent) und Länge der Warteschlange; höchstens 8, dahinter „+n“. Klick wählt das Gebäude, zweimal springt hin. Code: `ControlBarOverview.cpp`, liest die Gebäude 6-mal pro Sekunde und ändert nichts an der Logik. Prüfszene `ZH_FAUSWAHL=1 ZH_FBAU=1` (`ZH_FVIELE=1` = 11 Baustellen, `ZH_FSEITE=1` = Optionsseite).
- **Lebenspunkte als Zahl** auf dem Porträt der einzelnen Einheit, dazu der Schild in Spielerfarbe und ein Balken (`ControlBar::drawPortrait`); bei einem getarnten Gegner nicht, sonst verriete die Zahl ihn.
- **Ziellinie:** Nach dem ersten Klick eines Angriffs entlang einer Linie (Schienenschlag, Orbitalbatterie, Chinas Linienangriffe) zeigt eine Linie in Spielerfarbe genau die Strecke, die getroffen wird (`SpecialPowerModuleInterface::getStrikeLines`, `W3DInGameUI.cpp` `drawStrikeLines`).
- Alle Anzeigen außer der Ziellinie einzeln abschaltbar auf der Seite „Oberfläche“, gespeichert als `UIZusatz` in `Options.ini` (Summe aus 1, 2, 4, 8, 16, 32, 64, 128; fehlt = alle an). Code: `UIStyle::drawText`, `drawButtonTexts`, `W3DControlBar.cpp` `drawBarNumbers`.
- Die Zahlen stehen neben dem Geldfeld auf dem Schlachtfeld, weil die Streifen neben der Strombalkenleiste im Original-Stil unlesbar sind.
- **Schnellleiste rechts:** Dort gilt nur eine selbst gewählte Taste. Der Buchstabe aus dem Text hätte ausgewählten Einheiten Tasten wie „Zerstreuen“ weggenommen.
- **Behoben:** `GameTextManager::fetchOrSubstituteFormatVA` gab Texte mit Zahlen aus der Sprachdatei immer leer zurück.
- Geprüft (Replays: Stand `fcc02ee72`; Netzspiel: `17a66817a`, davor schon `0abbc1e39`): Prüf-Replays 10 von 10; Netzspiel mit 3 Spielern und 3 Computergegnern 20 von 20 Prüfsummen gleich; 1280×720, 1600×900, 2560×1080, Original-Stil und Stil 1. Kosten: Bau-Übersicht mit 11 Baustellen rund 0,035 ms pro Bild; alle anderen Anzeigen zusammen rund 0,03 ms pro Bild (0,15 → 0,18). **Falle bei Fotos:** Starten zwei Spiele gleichzeitig, nimmt das zweite einen eigenen Einstellungsordner und zeigt den Original-Stil. Hinweistexte an der Maus sind während `-captureFrames` abgeschaltet (`Mouse.cpp`, `TheFrameCapture.isActive`).
