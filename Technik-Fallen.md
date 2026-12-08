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
Kein Fehler: TheSuperHackers baut den Namen des **Autors des letzten Commits** in den Titel. Später durch unseren Projektnamen ersetzen (`Core/GameEngine/Source/Common/version.cpp`).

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
- **Bildschirmfilter testen:** Mit Kantenglättung (`AntiAliasing` > 0 in der Options.ini) legt das Spiel keine Render-Textur an, Schwarz-Weiß/Bewegungsunschärfe/Überblenden sind dann still aus. Ein MATCH im Mess-Replay beweist für diese Stellen nichts → eigener Filtertest mit `filter-test.patch` (Ablauf in [[Plan/DirectX11]], Werkzeuge).
- **MIN/MAG-Filter bei „kein Mip“:** D3D11 entscheidet zwischen MIN- und MAG-Filter erst nach dem Klemmen des LOD. Mit `MaxLOD = 0` gilt deshalb immer der MAG-Filter, auch bei Verkleinerung. D3D8 nimmt dort den MIN-Filter. Lösung im RHI: `MaxLOD = 0.25` (Punkt-Mip rundet weiter auf Stufe 0). Fällt nur auf, wenn MIN- und MAG-Filter verschieden sind; das Spiel hat solche Kombinationen (`POINT/LINEAR`).
- **Punktfilter auf exakter Texelgrenze:** Liegt eine Texelgrenze genau auf einer Pixelmitte (z. B. 83,2 Texel auf 78 Pixel → jede 15. Zeile), entscheidet das letzte Bit der interpolierten Koordinate. D3D8 und D3D11 runden dort verschieden → ganze Zeilen weichen ab. Kein Übersetzerfehler; Testkacheln so legen, dass es keine exakten Gleichstände gibt.
- **`sed -i` in Git Bash macht aus CRLF-Dateien LF-Dateien** (ganze Datei). Der Code im Engine-Repo hat CRLF (`core.autocrlf=true`). Für Änderungen per Skript Python mit Bytes (`open(p,'rb')`) oder das Edit-Werkzeug nehmen und danach mit `file` prüfen.
- **Skripte als Bash-Heredoc (Claude):** Ein `\\n` in einem Python-String kommt dort als echter Zeilenumbruch an. C-Code mit `\\n` in Zeichenketten deshalb mit dem Edit-Werkzeug ändern.
- **Selbst gebaute Test-exe aus der Claude-App starten:** Die App leitet neue Dateien unter AppData (auch den Scratchpad) um. Ein von dort gestartetes `cmd.exe` sieht die gerade gebaute exe nicht. Solche exe direkt aus Bash starten.
- **Datei-Zeitstempel:** Eine mit `Copy-Item` zurückgelegte Quelldatei behält ihr altes Änderungsdatum → ninja baut sie nicht neu, die exe enthält noch den Zwischenstand. Danach `LastWriteTime` setzen.
- **Arbeitsstand nie während eines Builds ändern** (`git stash`, `git checkout`, Patch anwenden): Der Build liest dann womöglich halb alte Dateien. Laufenden Build erst abbrechen oder abwarten, danach neu bauen.
- **`port-check.ps1 -NoBuild`** vergleicht die zuletzt **kopierte** exe (`generalszh-port.exe`). Ein `cmake --build` allein kopiert nichts: Nach einer Änderung immer zuerst ohne `-NoBuild` laufen lassen.
- **`imagediff` lässt ohne Angabe 0,5 % abweichende Pixel durch**, auch mit `--tolerance 0` (Ausgabe: `allowed 0.500%`, Exitcode 0). Für „pixelgleich“ immer `--max-bad-percent 0` angeben. `port-check.ps1`, `multi-check.ps1`, `frame-compare.ps1` und `all-maps.py` tun das seit 2026-12-08. Bis dahin sind in 4d/4e/4g/4i Bilder mit 1–45 Pixeln Abweichung als gleich durchgegangen; nachgeprüft: alles das seltene Flackern des Originals ([[Offene-Fragen]]), kein Fehler im Umbau.
- **Aufnahmen hingen an der echten Uhr** (behoben 2026-12-08 in Umbau und `capture.patch`, nur mit `-captureFrames` wirksam):
  - **Dynamische Detailstufe:** `W3DDisplay` wählte sie nach der echten Bildrate (`findDynamicLODLevel(m_averageFPS)`) und übersprang unter Last Partikel. Jetzt im Aufnahme-Modus immer „Very High“.
  - **Ladebildschirm beim Anlegen der Kartenobjekte** (`GameLogic.cpp`, Schleife über die Kartenobjekte): zeichnete alle 500 ms echter Zeit. Dabei entstehen die Partikelsysteme der bis dahin angelegten Objekte und der Client-Zufall wird an anderer Stelle gezogen (Fund des Kollegen, [[Plan/DirectX11]], Werkzeuge). Folge: anderer Rauch im ganzen Spiel, je nach Ladegeschwindigkeit. Jetzt im Aufnahme-Modus kein Zeichnen in dieser Schleife. Beweis: tournament-city mit Basis und Umbau, 12 Spiele gleichzeitig und einzeln, 14 Läufe, alle 11 Bilder in allen Läufen gleich (vorher bis 65 % der Pixel anders).
  - **Nebel des Krieges und Uferwellen** (`W3DShroud::interpolateFogLevels`, `WaterTracksRenderSystem::update`) rechneten mit der Wanduhr, jetzt mit der festen Bildzeit. Ein Bild, das sich dadurch änderte, ist bisher nicht gefunden; die Änderung ist vorbeugend, wie beim Himmel (`sky.patch`).
  - Zwei Bildpunkt-Stellen flackern trotzdem noch selten, im Original genauso: [[Offene-Fragen]].
- **Ein Vergleichsbild kann selbst der Ausreißer sein.** Wiederholt ein Prüfskript nur die neue Seite, bleibt eine Abweichung stehen, obwohl die alte exe geflackert hat (so bei lights-out Frame 300 am 2026-12-07). `multi-check.ps1` und `port-check.ps1` nehmen deshalb bei einer Abweichung beide Seiten neu auf.
- **SlowDeathScale (Determinismus, für Mods erreichbar):** Die dynamische Detailstufe setzt auch `SlowDeathScale` (`GameLOD.ini`, Block `DynamicGameLOD`), und den liest die **Spiellogik** (`SlowDeathBehavior.cpp`, `getSlowDeathScale`: bei 0 wird eine sterbende Einheit sofort gelöscht, sonst das Sterben verkürzt). Die Stufe folgt der echten Bildrate, also könnten zwei PCs mit verschiedener Bildrate auseinanderlaufen, sobald eine INI dort einen Wert ungleich 1 einträgt. Gemessen wird das vom Kollegen ([[Anleitung-Kollege]], Aufgabe 2).
- **`-captureDir` aus Git Bash:** Die exe direkt aus Git Bash mit `-captureDir 'D:\…'` gestartet spielt das Replay ab, schreibt aber kein einziges Bild (2026-12-07, zweiter PC). Mit PowerShell `Start-Process -ArgumentList …` wie in `frame-compare.ps1` geht es. Der Ordner muss vorher da sein, die exe legt ihn nicht an.
- **Menü-Läufe ohne `-nologo`:** Ob Bild 900 noch das Intro-Video oder schon das Hauptmenü zeigt, hängt an der Ladezeit. Vergleiche des Menüs deshalb immer mit `-nologo` (`draw-states.ps1` macht das selbst).
