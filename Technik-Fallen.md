# Technik-Fallen (haben schon Zeit gekostet)

## Build braucht MFC
`afxres.h` fehlt → VS-Komponente `Microsoft.VisualStudio.Component.VC.ATLMFC` nachinstallieren. (2026-12-04)

## Steam-Version: Absturz „Technical Difficulties“ beim Start
- Ursache: Steam schreibt **keinen** Registry-Wert `InstallPath` unter `HKLM\SOFTWARE\WOW6432Node\Electronic Arts\EA Games\Generals`. Zero Hour lädt die Basis-Generals-Archive von dort → INIs fehlen → „Uncaught Exception during initialization“.
- Die Basis-Generals-Dateien liegen bei Steam in `ZH_Generals\` im Spielordner.
- Fix in unserem Fork: `Core/GameEngine/Source/Common/System/BIGFileSystem.cpp` → wenn Registry leer und `ZH_Generals\INI.big` existiert, wird `ZH_Generals\` genommen. Funktioniert ohne Registry, gut für den späteren Launcher.

## Steam-Version: zweiter Absturz — Sprache fehlt
- Steam schreibt auch **keinen** `Language`-Wert → Engine nimmt „english“ und sucht `Data\english\Language.ini`, installiert ist aber Deutsch (`GermanZH.big`) → Ausnahme in `GlobalLanguage::init`.
- Fix: `GeneralsMD/Code/GameEngine/Source/Common/System/registry.cpp` → `GetRegistryLanguage()` erkennt die Sprache an `<sprache>ZH.big` neben der exe.

## Fenstertitel „Community Patch ~1 By Bobby Battista“
Kein Fehler: TheSuperHackers baut den Namen des **Autors des letzten Commits** in den Titel (so trug Build 4 im Kanal `test` den Namen des Kollegen). Vor dem Verteilen durch unseren Projektnamen ersetzen (`Core/GameEngine/Source/Common/version.cpp`).

## Testen: Fehlermeldung hält den Prozess offen
„Prozess läuft noch nach X Sekunden“ beweist nichts — das Absturz-Fenster hält ihn am Leben. Richtig prüfen: Zeitstempel von `ReleaseCrashInfo.txt` vorher/nachher vergleichen, oder im Debugger starten (`cdb … -c "sxe -c \"kb 12;g\" eh; g"`) und nach `C++ EH exception` suchen.

## GenTool verträgt sich nicht mit unserer exe
GenTool (`d3d8.dll` im Spielordner) meldet „not compatible with this game executable“, Intro hing im ersten Frame. → **Eigener Testordner `C:\Users\tanki\ZH-Engine-Test`**: Hardlinks auf die Vanilla-Dateien (kein Extra-Platz), Junctions für `Data`, `MSS`, `ZH_Generals`, **ohne** GenTool/Contra/`.ctr`, plus unsere `generalszh.exe`. Dort läuft es (2026-12-04, vom Nutzer bestätigt). Achtung: Ändert Steam die Originaldateien (z. B. Sprachwechsel), Testordner neu verknüpfen.
- **Unsere exe nie in den Steam-Ordner legen** — dort stürzt sie sofort in GenTool ab (Access violation in `d3d8.dll`). Start nur über die Desktop-Verknüpfung „ZH-Engine starten“.
- Bildschirmfotos per GDI (`CopyFromScreen`) zeigen das Vollbild-Spiel **nicht** — nur den Desktop.

## Absturz analysieren
- Bericht: `Dokumente\Command and Conquer Generals Zero Hour Data\ReleaseCrashInfo.txt`, Dumps in `CrashDumps\` (`CrashMZ-*.dmp` klein reicht).
- Auswerten: `C:\Program Files (x86)\Windows Kits\10\Debuggers\x86\cdb.exe -z <dmp> -y <build\win32\GeneralsMD\Release> -c ".ecxr; kb 30; q"` (pdb liegt neben der exe).

## DirectX 8 → 11
- **Halber Pixel Versatz:** D3D8/9 legen Pixelmitten auf ganze Koordinaten, D3D10/11 auf x,5. Beim Vergleich (und später bei UI/2D) muss die D3D8-Seite um 0,5 Pixel verschoben werden, sonst weicht jede Kante und jede Texturabtastung ab. Betrifft im Spiel alles, was pixelgenau gezeichnet wird (Menüs, Schrift, Minimap).
- fxc-Header (`/Fh`) deklarieren den Bytecode als `const BYTE[]` → ohne `windows.h` vorher `using BYTE = unsigned char;`.
- PowerShell 5.1 `Set-Content -Encoding utf8` schreibt ein **BOM** an den Dateianfang → für Quellcode Edit-Werkzeug oder Bash nehmen.
- **Bildschirmfilter testen:** Mit Kantenglättung (`AntiAliasing` > 0 in der Options.ini) legt das Spiel keine Render-Textur an, Schwarz-Weiß/Bewegungsunschärfe/Überblenden sind dann still aus. Ein MATCH im Mess-Replay beweist für diese Stellen nichts → eigener Filtertest mit `filter-test.py` (Ablauf in [[Plan/DirectX11]], Werkzeuge).
- **MIN/MAG-Filter bei „kein Mip“:** D3D11 entscheidet zwischen MIN- und MAG-Filter erst nach dem Klemmen des LOD. Mit `MaxLOD = 0` gilt deshalb immer der MAG-Filter, auch bei Verkleinerung. D3D8 nimmt dort den MIN-Filter. Lösung im RHI: `MaxLOD = 0.25` (Punkt-Mip rundet weiter auf Stufe 0). Fällt nur auf, wenn MIN- und MAG-Filter verschieden sind; das Spiel hat solche Kombinationen (`POINT/LINEAR`).
- **Punktfilter auf exakter Texelgrenze:** Liegt eine Texelgrenze genau auf einer Pixelmitte (z. B. 83,2 Texel auf 78 Pixel → jede 15. Zeile), entscheidet das letzte Bit der interpolierten Koordinate. D3D8 und D3D11 runden dort verschieden → ganze Zeilen weichen ab. Kein Übersetzerfehler; Testkacheln so legen, dass es keine exakten Gleichstände gibt.
- **`sed -i` in Git Bash macht aus CRLF-Dateien LF-Dateien** (ganze Datei). Der Code im Engine-Repo hat CRLF (`core.autocrlf=true`). Für Änderungen per Skript Python mit Bytes (`open(p,'rb')`) oder das Edit-Werkzeug nehmen und danach mit `file` prüfen.
- **Skripte als Bash-Heredoc (Claude):** Ein `\\n` in einem Python-String kommt dort als echter Zeilenumbruch an. C-Code mit `\\n` in Zeichenketten deshalb mit dem Edit-Werkzeug ändern. Genauso wird aus `\0` ein Null-Byte: So stand bis 2026-12-15 in dieser Datei ein Null-Byte statt `Save\0…` (Datei galt danach für Git als binär). Pfade mit Backslash vor einer Ziffer nie über einen Heredoc schreiben.
- **Selbst gebaute Test-exe aus der Claude-App starten:** Die App leitet neue Dateien unter AppData (auch den Scratchpad) um. Ein von dort gestartetes `cmd.exe` sieht die gerade gebaute exe nicht. Solche exe direkt aus Bash starten.
- **Datei-Zeitstempel:** Eine mit `Copy-Item` zurückgelegte Quelldatei behält ihr altes Änderungsdatum → ninja baut sie nicht neu, die exe enthält noch den Zwischenstand. Danach `LastWriteTime` setzen.
- **Arbeitsstand nie während eines Builds ändern** (`git stash`, `git checkout`, Patch anwenden): Der Build liest dann womöglich halb alte Dateien. Laufenden Build erst abbrechen oder abwarten, danach neu bauen.
- **Vorkompilierte Kopfdateien verstecken Einbindungen:** Was in `target_precompile_headers` steht, sieht jede Datei der Bibliothek, ohne es selbst einzubinden. Kein Zählen von `#include`-Zeilen bemerkt das (so brachte `z_ww3d2` bis `9554fbabf` `dx8wrapper.h` überall hin). Was der Compiler wirklich gelesen hat, sagt nur Ninja: `scripts/renderer/d3d8-readers.py`.
- **Rand der Höhenkarte:** Die Höhenkarte hat einen Rand (`getBorderSizeInline()`). Wer aus einer Weltposition einen Höhen-Index rechnet, muss ihn addieren (und für die Weltposition wieder abziehen), wie die Flecken es tun. Der Textur-Schatten tat das nicht und lag eine Randbreite verschoben (repariert `47cd3c4fd`).
- **`port-check.ps1 -NoBuild`** vergleicht die zuletzt **kopierte** exe (`generalszh-port.exe`). Ein `cmake --build` allein kopiert nichts: Nach einer Änderung immer zuerst ohne `-NoBuild` laufen lassen.
- **`imagediff` lässt ohne Angabe 0,5 % abweichende Pixel durch**, auch mit `--tolerance 0` (Ausgabe: `allowed 0.500%`, Exitcode 0). Für „pixelgleich“ immer `--max-bad-percent 0` angeben. `port-check.ps1`, `multi-check.ps1`, `frame-compare.ps1` und `all-maps.py` tun das seit 2026-12-08. Bis dahin sind in 4d/4e/4g/4i Bilder mit 1–45 Pixeln Abweichung als gleich durchgegangen; nachgeprüft: alles das seltene Flackern des Originals ([[Offene-Fragen]]), kein Fehler im Umbau.
- **Aufnahmen hingen an der echten Uhr** (behoben 2026-12-08 in Umbau und `capture.patch`, nur mit `-captureFrames` wirksam):
  - **Dynamische Detailstufe:** `W3DDisplay` wählte sie nach der echten Bildrate (`findDynamicLODLevel(m_averageFPS)`) und übersprang unter Last Partikel. Jetzt im Aufnahme-Modus immer „Very High“.
  - **Ladebildschirm beim Anlegen der Kartenobjekte** (`GameLogic.cpp`, Schleife über die Kartenobjekte): zeichnete alle 500 ms echter Zeit. Dabei entstehen die Partikelsysteme der bis dahin angelegten Objekte und der Client-Zufall wird an anderer Stelle gezogen (Fund des Kollegen, [[Plan/DirectX11]], Werkzeuge). Folge: anderer Rauch im ganzen Spiel, je nach Ladegeschwindigkeit. Jetzt im Aufnahme-Modus kein Zeichnen in dieser Schleife. Beweis: tournament-city mit Basis und Umbau, 12 Spiele gleichzeitig und einzeln, 14 Läufe, alle 11 Bilder in allen Läufen gleich (vorher bis 65 % der Pixel anders).
  - **Nebel des Krieges und Uferwellen** (`W3DShroud::interpolateFogLevels`, `WaterTracksRenderSystem::update`) rechneten mit der Wanduhr, jetzt mit der festen Bildzeit. Ein Bild, das sich dadurch änderte, ist bisher nicht gefunden; die Änderung ist vorbeugend, wie beim Himmel (`sky.patch`).
  - Zwei Bildpunkt-Stellen flackern trotzdem noch selten, im Original genauso: [[Offene-Fragen]].
- **Ein Vergleichsbild kann selbst der Ausreißer sein.** Wiederholt ein Prüfskript nur die neue Seite, bleibt eine Abweichung stehen, obwohl die alte exe geflackert hat (so bei lights-out Frame 300 am 2026-12-07). `multi-check.ps1` und `port-check.ps1` nehmen deshalb bei einer Abweichung beide Seiten neu auf.
- **Mehrere Spiele gleichzeitig lesen verschiedene Options-Dateien.** Jedes Spiel holt sich eine Instanznummer (`ClientInstance.cpp`, ein Replay-Lauf beginnt bei 2) und liest `Options_InstanceNN.ini` mit dieser Nummer (`OptionPreferences::loadFromIniFile`). Bei `multi-check.ps1` mit 12 Spielen sind das die Dateien 02 bis 13; fehlt eine, gelten die Standardwerte. Eine Einstellung zum Testen (Filter, Glättung) muss deshalb in **alle** diese Dateien, sonst vergleicht man Basis mit Einstellung gegen Umbau ohne (2026-12-08: so sah der erste Texturfilter-Test nach 40 % Abweichung aus). Vorlage: [[Werkzeuge/texfilter-pruefen.ps1]] (liegt auch im Testordner) (sichert vorhandene Dateien, prüft den Hash, löscht neu angelegte). Ohne Test-Einstellungen ist es egal, solange keine der Dateien Bild-Einstellungen enthält (auf dem Haupt-PC steht in `Options_Instance02.ini` nur die Detailstufe, die `-captureFrames` überschreibt).
- **SlowDeathScale und DebrisSkipMask** (dynamische Detailstufe wirkt mit einer Mod-INI auf die Logik): siehe Abschnitt „Determinismus: Bildrate und Wanduhr in der Spiellogik“ unten.
- **`-captureDir` aus Git Bash:** Die exe direkt aus Git Bash mit `-captureDir 'D:\…'` gestartet spielt das Replay ab, schreibt aber kein einziges Bild (2026-12-07, zweiter PC). Mit PowerShell `Start-Process -ArgumentList …` wie in `frame-compare.ps1` geht es. Der Ordner muss vorher da sein, die exe legt ihn nicht an.
- **Aufnahmen schneller: `-captureFastForward`** (seit `dx11` `4980a61a6`, Idee des Nutzers „mit der Taste F geht es 100 mal schneller“). Spult mit dem Replay-Schnellvorlauf (F, TiVO-Modus) bis 300 Logik-Frames vor das erste Bild, dann normal weiter. Spät im Replay etwa 20 s statt 4 min. Zwei Läufe sind pixelgleich, aber gegen einen Lauf **ohne** den Schalter ist die Kamera ein Stück verschoben (die gleitende Kamera folgt nicht jedem übersprungenen Bild). Also immer nur Läufe mit gegen Läufe mit vergleichen.
  - **Und nur Läufe aus demselben Durchgang (gleiche Last).** 2026-12-16: messung1 16.200 aus einem Durchgang mit 12 gleichzeitigen Spielen gegen einen mit 3 — Funken und Flammen an anderer Stelle, obwohl der Unterschied (Trefferspuren) nur Gebäude betraf. Im selben Durchgang waren an/an und aus/aus pixelgleich und an/aus nur an Gebäuden verschieden. Vermutlich hängt, wie viele Bilder beim Vorspulen gezeichnet werden, an der Last, und damit der Client-Zufall der Partikel.
- **`VSOut` steht dreimal** (2026-12-16): `W3DMaterial.hlsl`, `Trees.hlsl` und `PointSprite.hlsl` geben dasselbe Format an denselben Pixel-Shader. Ein neues Feld nur im Material-Shader machte alle Sträucher schwarz, auch mit Schalter aus. Neue Felder immer in alle drei.
- **Während Aufnahmen keine Taste in den Spielfenstern drücken.** F schaltet den Schnellvorlauf ein. Dann zeichnet das Spiel nur jedes 30. Bild, die Aufnahme trifft einen späteren Frame, und je nach Zeitpunkt des Drückens ist jeder Lauf anders (2026-12-16: 70 % der Pixel anders, Lauf in 10 s statt 4 min). Kommt ein Aufnahme-Lauf verdächtig schnell zurück, ist das das erste Zeichen.
- **Bild-Effekte nie an die Wanduhr hängen** (`timeGetTime`): Aufnahmen werden ungleich, sobald der PC unterschiedlich schnell rechnet (Hitzeflimmern, behoben `6619a1c35`). Immer die Bildzeit des Taktgebers nehmen (`TheFramePacer->getUpdateTime()`, bei Aufnahmen fest 1/30 s).
- **Menü-Läufe ohne `-nologo`:** Ob Bild 900 noch das Intro-Video oder schon das Hauptmenü zeigt, hängt an der Ladezeit. Vergleiche des Menüs deshalb immer mit `-nologo` (`draw-states.ps1` macht das selbst).

## Determinismus: Bildrate und Wanduhr in der Spiellogik (Kollege, 2026-12-08)
Gelesen im Code von `dx11` `39d7c3abe` und in `INIZH.big`, gemessen auf dem zweiten PC (RTX 3060).

**Die dynamische Detailstufe**
- `W3DDisplay::draw` rechnet die mittlere Bildrate der letzten Sekunde (`m_averageFPS`). Daraus wählt `GameLODManager::findDynamicLODLevel` eine Stufe: die höchste, deren `MinimumFPS` kleiner als die Bildrate ist.
- Das passiert nur, wenn gezeichnet wird. Mit `-headless` bleibt die Stufe beim Startwert.
- Abgeschaltet ist sie mit `DynamicLOD = no` in den Optionen oder durch ein Kartenskript (`setShowDynamicLOD`). Dann gilt immer VeryHigh.
- `applyDynamicLODLevel` setzt fünf Werte. Zwei davon liest die **Spiellogik**:
  - `SlowDeathScale` in `SlowDeathBehavior::beginSlowDeath` und `::update`. Bei 0 wird die sterbende Einheit sofort gelöscht, sonst werden Sinken und Löschen um diesen Faktor früher.
  - `DebrisSkipMask` in `ObjectCreationList` (Trümmer-OCL mit dem allgemeinen Trümmer-Typ). Ist die Maske nicht 0, entstehen **weniger Logik-Objekte**, und die Objekt-IDs verschieben sich.
  - Die anderen drei (`ParticleSkipMask`, `MinParticlePriority`, `MinParticleSkipPriority`) betreffen nur Partikel, also nur das Bild.

**Was EA in `GameLOD.ini` eingetragen hat** (`INIZH.big`, `Data\INI\GameLOD.ini`, sonst in keinem Archiv):

| Stufe | MinimumFPS | SlowDeathScale | DebrisSkipMask | ParticleSkipMask | MinParticlePriority |
|---|---|---|---|---|---|
| VeryHigh | 25 | 1.0 | 0 | 0 | WEAPON_EXPLOSION |
| High | 20 | 1.0 (auskommentiert: 0.5) | 0 | 0 | UNIT_DAMAGE_FX |
| Medium | 10 | 1.0 (auskommentiert: 0.3) | 0 (auskommentiert: 1, „to prevent desyncs“) | 1 | WEAPON_TRAIL |
| Low | 0 | 1.0 (auskommentiert: 0.0) | 0 (auskommentiert: 4294967295) | 3 | AREA_EFFECT |

- EA hat beide Logik-Werte selbst stillgelegt. Die Kommentare dazu sind „making this a no-op for now -MDC“ und „commented out to prevent desyncs“.
- **Im normalen Spiel wirkt die Detailstufe deshalb nicht auf die Logik.** Sie schaltet nur Partikel weg, und das Bild hängt ohnehin an der Bildrate.
- **Eine Mod kann es wieder einschalten.** Eine eigene `GameLOD.ini` mit `SlowDeathScale` < 1 oder `DebrisSkipMask` ≠ 0 reicht. Dann hängt die Logik an der Bildrate jedes einzelnen PCs, und Mehrspieler-Partien laufen auseinander (Messung unten).

**Gemessen: Mit einer Mod-INI läuft dieselbe Partie auseinander.** Gemessen auf `dx11` `39d7c3abe`, also vor `cabbb7d60`, mit messung1 und `-captureFrames 9000`. Ein lokaler Patch schreibt je Logik-Frame den Zufallszähler, die Objektzahl und eine Positionssumme mit:

| INI | Läufe | Stufenwechsel je Lauf | Ergebnis |
|---|---|---|---|
| Original (EA) | 1 allein | 25 | Referenz |
| Original (EA) | 12 gleichzeitig | 51–67 | alle 12 **gleich** der Referenz bis Frame 9.000 |
| Test, Schwellen 400/200/100 fps, daher immer Low mit `SlowDeathScale` 0 | 1 allein | – | weicht ab Frame 4.771 ab (erstes langsames Sterben) |
| Test, EAs Schwellen 25/20/10, `SlowDeathScale` 1 / 0,5 / 0,3 / 0 (EAs auskommentierte Werte) | 1 allein | 14 | weicht ab Frame 7.265 ab, genau als die Stufe auf High fiel |
| dieselbe | 12 gleichzeitig | 16–21 | weichen ab Frame 5.444–5.456 ab, enden in **4 verschiedenen Spielständen** |

- Die Test-INI lag als lose `D:\ZH-Engine-Test\Data\INI\GameLOD.ini` und ist wieder entfernt.
- **Die Replay-Prüfung merkt es.**
  - 30 Frames nach der ersten Abweichung meldet das Replay „CRC Mismatch“, und die exe hält das Spiel an (TheSuperHackers-Änderung in `RecorderClass`). Ohne Zeitlimit bleibt der Lauf dann stehen.
  - Im Mehrspieler wäre das ein Desync.
- **Die Bildrate lag auch allein oft unter 25.** Vor `cabbb7d60` wurden in den Aufnahme-Läufen nur 25–28 fps gemessen, mit Einbrüchen bis 1. Schon der Einzellauf mit Original-INI wechselte 25-mal die Stufe.

**Folge für unsere Prüfbilder (vor `cabbb7d60`):** `m_averageFPS` kam von der echten Uhr (`updatePerformanceMetrics`), auch mit `-captureFrames`.
- Die dynamische Detailstufe schaltete also auch in Aufnahme-Läufen um, je mehr Spiele gleichzeitig liefen, desto öfter.
- Mit EAs INI änderte das keine Logik, aber die Partikel: `MinParticlePriority` ist je Stufe anders, und Medium/Low lassen jeden zweiten bzw. vierten Partikel weg.
- Seit `cabbb7d60` ist die Stufe im Aufnahme-Modus fest VeryHigh (Haupt-PC, gleichzeitig gefunden). Der Mod-Fall außerhalb von Aufnahmen bleibt bestehen.

**Weitere Stellen**, gesucht nach `getAverageFPS`, `m_averageFPS`, `timeGetTime`, `GetTickCount`, `QueryPerformanceCounter`, `TheFramePacer`, `TheGameLODManager` und `TheDisplay`/`TheTacticalView` in der Logik:
- **Statische Detailstufe beim Laden der Karte** (`GameLogic::startNewGame`, `forceFluffToProp` und `useTrees`): Unter „High“ werden entfernbare Objekte (Zierobjekte) nur im Client angelegt, sonst als Logik-Objekte. Bäume ausgeschaltet heißt keine Baum-Objekte.
  - Im Mehrspieler fest überschrieben (`TheRecorder->isMultiplayer()`): immer Bäume, immer nur Client. Also sicher.
  - ~~Bei Gefecht und Kampagne nicht.~~ **Korrektur (neue Aufgabe 4, 2026-12-08 nachmittags): Gefechte sind ebenfalls sicher, nur die Kampagne nicht.** `RecorderClass::isMultiplayer()` gibt beim Aufnehmen eines Gefechts `true` zurück (`TheSkirmishGameInfo` ist gesetzt). Beim Abspielen gibt es `true` zurück, sobald im Replay-Kopf irgendein Slot besetzt ist, und das ist bei jedem Gefecht so. Nur Kampagne und Herausforderung (Spielmodus `GAME_SINGLE_PLAYER`, Slots geschlossen) nehmen die eigenen Einstellungen.
  - **Gemessen mit messung1 (Gefecht):** `-headless -replay` ohne `-captureFrames`, Mess-exe mit Logik-Protokoll (je Logik-Frame Zufallszustand, Objektzahl, Positionssumme), `Options_Instance02.ini` je Lauf anders.

    | Einstellung | Logik-Frames verglichen | Ergebnis gegen Low |
    |---|---|---|
    | `StaticGameLOD = Low` (wie bisher) | 17.687 | Referenz |
    | `VeryHigh` | 17.687 | Zeile für Zeile gleich |
    | `High` | 17.687 | gleich |
    | `Custom`, `ShowTrees = no`, `UseShadowVolumes = yes` (ohne Bäume, Zierobjekte als Logik-Objekte) | 17.687 | gleich |

    - Kein CRC-Mismatch, keine Pause. Die Läufe endeten am Zeitlimit (290 s), `-headless` beendet sich am Replay-Ende nicht von selbst.
    - **Wiederholt, weil der erste Durchgang ungültig war:** Dabei hingen noch 12 Spiele aus einem Lauf mit falschem Replay-Pfad. Sie belegten die Instanzen 2–13, die Messläufe lasen deshalb Standardwerte statt `Options_Instance02.ini`. Der zweite Durchgang lief, ohne dass ein anderes Spiel lief; er ergab dasselbe Ergebnis.
    - Ein Nachweis, dass die Einstellung gelesen wurde, fehlt: Ohne Zeichnen schreibt das Detailstufen-Protokoll nichts. Der Code sagt aber, dass sie bei einem Gefecht ohnehin überschrieben wird. Eine einzelne Instanz von `-replay` liest `Options_Instance02.ini` (`CommandLine.cpp`: `-replay` setzt `skipPrimaryInstance`). Laufen mehrere gleichzeitig, bekommen sie `Options_Instance03.ini` usw., die es nicht gibt, also Standardwerte.
    - Die Optionsdateien wurden vorher gesichert und danach per Hash geprüft (unverändert).
  - **Kampagne geklärt (Aufgabe 4, 2026-12-08 abends): Es gibt keine Kampagnen-Replays.** `RecorderClass::updateRecord` (`Recorder.cpp` Zeile ~461) startet die Aufnahme nicht bei `GAME_SINGLE_PLAYER` (Kampagne und Generals-Herausforderung) und nicht beim Hauptmenü. EAs Kommentar dazu: wegen der vielen Skripte mit `<local player>` wurden Replays dafür gestrichen.
    - Ausprobiert: Der Nutzer hat eine Kampagnenmission rund 5 Minuten gespielt. Danach gab es kein neues Replay (auch `00000000.rep`, „letztes Replay“, blieb vom Vortag), nur der Kampagnenfortschritt `Save\00000000.sav` (194 Bytes) und `CampaignDifficulty` in `Options.ini` wurden geschrieben.
    - Folge: Die statische Detailstufe kann kein Replay auseinanderlaufen lassen. Gefechte gelten beim Aufnehmen und Abspielen als Mehrspieler (Bäume und Zierobjekte fest), Kampagnen werden nie aufgenommen. Im Mehrspieler ist es ohnehin fest überschrieben.
    - Übrig bleiben Spielstände: Beim Laden eines Spielstands (`loadingSaveGame`) legt `startNewGame` nur die Bäume im Client neu an, die Logik-Objekte kommen aus dem Spielstand. Eine andere Detailstufe ändert also auch dort die Logik nicht. Das ist gelesen, nicht gemessen.
    - Ein eigenes Kampagnen-Replay ginge nur mit Engine-Änderung (Aufnahme auch bei `GAME_SINGLE_PLAYER`). Das wäre eine Entscheidung des Haupt-PCs; EA hat es wegen `<local player>` beim Abspielen abgeschaltet (siehe Kampagnen-Fund in [[Plan/DirectX11]]: im Replay ist „ReplayObserver“ der lokale Spieler).
- **Kamerafahrten aus Skripten.** Die Skript-Bedingung „Kamerabewegung fertig“ (`ScriptConditions`, `TheTacticalView->isCameraMovementFinished()`) ist Logik.
  - Zoomen, Neigen und Drehen (`zoomCameraOneFrame`, `pitchCameraOneFrame`, `rotateCameraOneFrame`) gehen einen Schritt **je Bild**. `W3DView::update` läuft mit `GameClient::update` in jeder Runde der Hauptschleife, die Logik nur, wenn ihr Takt es erlaubt.
  - Nur die Fahrt entlang von Wegpunkten rechnet schon mit der Logik-Zeit (TheSuperHackers-Änderung in `updateCameraMovements`).
  - Läuft das Bild schneller als die Logik, ist eine geskriptete Zoom-, Neige- oder Drehfahrt in weniger Logik-Frames fertig, und Skripte, die darauf warten, laufen früher weiter.
  - Das betrifft Kampagne und Herausforderungen, also Einzelspieler und deren Replays, nicht die Mehrspielerkarten.
  - **Nachgezählt (neue Aufgabe 5, 2026-12-08 nachmittags):** Ein Leseskript (lokal, nutzt die Leser aus `screen-filter-scripts.py`) hat die Skripte aller 150 Karten und Skriptdateien in den Archiven gelesen.
    - **Keine Mehrspieler- oder Gefechtskarte** enthält eine geskriptete Kamerabewegung oder die Bedingung „Kamerabewegung fertig“. Für Mehrspieler-Partien ist die Stelle also ohne Wirkung.
    - Aktionen über alle Karten: `MOVE_CAMERA_TO` 322 (Logik-Takt), `ZOOM_CAMERA` 185, `PITCH_CAMERA` 129, `ROTATE_CAMERA` 63, `RESET_CAMERA` 30, `CAMERA_LOOK_TOWARD_WAYPOINT` 22, `CAMERA_LOOK_TOWARD_OBJECT` 6 (diese sechs gehen je Bild).
    - Auf „Kamerabewegung fertig“ warten nur Einzelspielerkarten: `GC_LaserGeneral` (Sieg-/Niederlage-Kamera, zu Beginn aus), `MD_CHI03` (sechs aktive Skripte „Winning N“ / `Win_Camera_Rotate`), `MD_CHI05_END`, `MD_CHI05_Intro`, `MD_USA01`, `MD_USA01_CINE`, `MD_USA04_Intro`, `MD_USA05`.
    - Das Muster ist immer die Sieg- oder Niederlage-Kamera: `MOVE_CAMERA_TO` (Logik-Takt), warten, dann `ROTATE_CAMERA` (je Bild, eine Viertel-Drehung über 10–25 s). Auf die Drehung je Bild wartet danach kein Skript mehr. Die Wirkung bleibt damit auf das Ende einer Mission und auf Einleitungen beschränkt.
    - 78 Dateien haben zusätzlich ein paar Blöcke alter Version ohne Namensschlüssel (vermutlich falsche Treffer der Blocksuche). Sie wurden nicht ausgewertet.
    - Die abweichenden Kampagnenbilder aus `all-maps.py --campaign` kommen nicht von hier: Dort lädt das Gefecht die Karte ohne Missionsskripte. Ursache war der Ladebildschirm, siehe [[Plan/DirectX11]], Werkzeuge.
- **Harmlos (nur Zeitmessung, Ladebalken, Netzwerk):**
  - `timeGetTime` in `GameLogic` beim Laden: nur der Ladebalken, alle 500 ms.
  - `testTimeOut` und `lastHeardFrom`: Netzwerk-Wartezeit beim Laden.
  - `GetTickCount` und `QueryPerformanceCounter` in `AIPathfind`, `PathfindZoneManager`, `ScriptEngine`, `PartitionManager`: nur `DEBUG_LOG` oder Statistik.
  - `RailroadGuideAIUpdate`: `QueryPerformanceCounter` nur unter `RAILROAD_DESYNC_TEST`, einem absichtlichen Desync-Test, der nicht gebaut wird.
  - `FrameMetrics` und `ConnectionManager`: Bildrate an die Mitspieler für den Vorlauf (run-ahead). Gehört zum Netzwerk, ist gewollt und für alle gleich.
  - `SelectionXlat`: Wanduhr für den Doppelklick. Das ist Eingabe; die entstehenden Befehle stehen im Replay.

## Determinismus: `-noaudio` verändert die Spiellogik (2026-12-08)
- **Ton aus heißt andere Logik.** `AudioEventRTS::generateFilename` und `generatePlayInfo` wählen bei Logik-Sounds (Kartenskripte, `m_isLogicalAudio`) die Variante mit `GameLogicRandomValueUnchanged`. Unter `RETAIL_COMPATIBLE_CRC` ist das der echte Logik-Zufall (`GetGameLogicRandomValue`), er wird also verbraucht.
- `AudioManager::addAudioEvent` kehrt bei ausgeschalteter Tonart (`!isOn(...)`) **vor** dieser Auswahl zurück. Mit `-noaudio`/`-nomusic` fehlen deshalb Zufallszahlen, alles danach verschiebt sich.
- Gesehen am 2026-12-08: Für kurze Zeit wirkten `-noaudio`/`-nomusic` auch in der Release-exe. Ein Replay meldete „CRC Mismatch“ bei Frame 600 (InGame 812528D6, Replay 8EE8C9D6) und hielt an. Die Basis-exe hatte dieselbe Änderung, der Vergleich Basis gegen Umbau merkte es deshalb nicht (beide gleich falsch).
- **Lautstärke 0 ist sicher.** `addAudioEvent` prüft danach nur die Lautstärke des Sounds selbst (`MinSampleVolume`), nicht die eingestellte. Miles prüft die eingestellte erst beim Abspielen, dort ohne Logik-Zufall (`generatePlayInfo` setzt `m_isLogicalAudio` danach auf FALSE).
- **Darum gibt es `-mute`** (alle Builds): Ton bleibt an, alle vier Lautstärken (Musik, Sound, 3D-Sound, Sprache) werden in `AudioManager::init` auf 0 gesetzt. `-noaudio`/`-nomusic` gibt es wie im Original nur in Debug-Builds. Gemessen: alle 9 Test-Replays mit `-mute` Lautstärke 0 (Windows-Pegel je Prozess, Kontrolle ohne `-mute` 0,36) und ohne Mismatch bis zum letzten Prüfbild.
- **Videos:** Die Bink-Lautstärke wird nie 0 (`calculateMovieAudioVolume` hält mindestens 1 %, sonst „volle Lautstärke“). Mit `-mute` öffnet `BinkVideoPlayer::initializeBinkWithMiles` die Videos deshalb ohne Tonspur (`BinkSetSoundTrack(0, nullptr)`, `ab21da023`). Logik-sicher: Skripte starten Filme nur und warten nie auf ihr Ende. Gemessen: Hauptmenü mit Intro 40 s Pegel 0 (vorher 0,00037). **Den Miles-Kanal für Bink trotzdem holen** (`TheAudio->getHandleForBink()`, Engine `e66a8a4bd`): Er bleibt für immer belegt. Ohne ihn hat der übrige Ton einen Kanal mehr, und das Menü zeichnete bei jedem Start anders (394.949 und 400.034 Zeichnungen, 39 Kombinationen statt 379.074 und 38). Mit ihm sind zwei Läufe wieder gleich.
- Ältere exe-Dateien kennen `-mute` nicht, überspringen den Schalter und spielen dann mit Ton.
- **Replay-Vergleich wartet ewig (2026-12-11):** Ein Replay, das vor dem letzten verlangten Bild endet (zurück ins Menü), oder ein Mismatch (hält das Spiel an) ließ `dx8-dx11-compare.ps1` bis zur Zeitgrenze warten, während der Nutzer schwarze Fenster oder das Menü sah. Jetzt beendet das Skript Spiele ohne neues Bild (`-StallMinutes`, vor dem ersten Bild `-FirstFrameMinutes`); alte Replays mit `-ignoreReplaySyncErrors`. Fehlt eine Replay-Datei, bleibt das Fenster schwarz: vorher prüfen, dass jede `.rep` im Replay-Ordner liegt (`acht-farben-2.rep` lag nur im Vault).
- **Bildrate kurzer Effekte nicht mit `-fps 999` im Replay messen:** Das Replay läuft dann mit etwa 750 Logik-Frames pro Sekunde, ein Effekt von 10 s Spielzeit ist nach gut einer Sekunde vorbei, das Sekundenmittel der FPS sieht ihn kaum. Stattdessen die Zeit direkt am Zeichenaufruf messen (QueryPerformanceCounter im Test-Patch, Mittel und Maximum je 100 Aufrufe), so gemessen bei `W3DGroundGlow` (2026-12-16).
- **Neuer Name in den Daten verändert alte Replays (2026-12-17):** Schon ein einziger neuer Name in einer INI (gemessen: Zeichen-Modul
  `ModuleTag_JG01` im Atomsilo, sogar mit altem Modell) lässt ein Replay ohne dieses Gebäude ab Frame 1500 abweichen (`blitze`); derselbe
  Inhalt mit einem vorhandenen Namen bleibt gleich. Ursache: Jeder Name bekommt beim ersten Gebrauch die nächste Nummer im
  `NameKeyGenerator`. Ein neuer Name verschiebt alle späteren, und die Computergegner entscheiden dann anders (gemessen 2026-12-22 in
  `messung1`: Ein Gegner kaufte die Blendgranaten nicht, seine Ranger hatten eine Waffe weniger). **Für Namen aus dem Code gelöst**
  (`3e11864f7`): Solange ein `OwnNameKeys`-Objekt lebt, zählen neue Namen in einem eigenen Bereich ab `1<<22`. Neue Module in
  `ModuleFactory::init` in diesen Block **und in die Namensliste darunter** eintragen (vergessen bei zwei China-Modulen in Build 78,
  `messung1` wich ab Bild 24.000 ab, behoben `0fc1f4c0b`). Für Namen aus den **Daten** gilt die Falle weiter.
  Mit denselben Daten bleibt alles gleich (zwei Läufe, 10/10). Folge: Jede Datenänderung mit neuen Namen
  braucht eine neue Referenz und dieselbe `JudgementDaten.big` bei allen; „Logik gleich“ nur mit der exe allein (ohne neue Daten) melden.
- **Spielstand aus einem Mehrspieler-Replay lässt sich nicht laden (2026-12-17):** Gespeichert wird, beim Laden stürzt
  `MultiPlayerLoadScreen::init` ab (`LoadScreen.cpp`, `game->getSlot(getLocalSlotNum())` ist im Replay leer). Gemessen mit
  `acht-farben-2`. Speicher-Tests darum mit einem Gefechts-Replay (`blitze`, `messung1`).
- **Replay läuft auf Karten mit Skripten für `<Local Player>` auseinander (2026-12-26):** Gemessen an einem Gefecht des Nutzers auf seiner Karte „Sandbox Lite Nacht“, Abweichung bei Bild 2000. `ScriptEngine::getPlayerFromAsciiString` nimmt den Spieler am Bildschirm; beim Abspielen ist das der Zuschauer, das Skript trifft also jemand anderen. Schon im Original so, betrifft nur Karten mit solchen Skripten und kein laufendes Spiel. Solche Karten nicht als Prüf-Replay nehmen.
- **Testspiele ohne eigenen Dokumente-Ordner überschreiben das letzte Replay des Nutzers (`Replays/00000000.rep`) und seine `Skirmish.ini`.** So passiert am 2026-12-30 bei Spielstand-Tests. Immer `netztest-apply.py` einbauen und `ZH_NETZTEST_DOK=<Ordner>\` setzen; `spielstand/weiterlauf-ki.py` tut das nicht, dort vorher beide Dateien sichern.
