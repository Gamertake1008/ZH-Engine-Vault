# Launcher

Etappe 6 in [[Plan/Roadmap]]. Entscheidungen dazu: [[Entscheidungen]] („Eigener Launcher“, „Geschlossene Community“).

**Es gilt nur der eigene Launcher des Nutzers, der Judgement-Launcher** (Nutzer 2026-12-15: „ich habe ein eigenen gebaut, wir benutzen nur den, kein anderen“). Der Launcher des Kollegen (C++/ImGui, `kollege/launcher`) ist verworfen; aus seiner Arbeit bleibt nur das Wissen unten und die Änderungen im Spielcode.

## Judgement-Launcher: Stand 2026-12-15
- **Ort:** `C:\Users\tanki\Desktop\judgement-launcher`, **nicht in Git** (keine Sicherung, kein Verlauf).
- **Technik:** Tauri 2 (Rust) + React 19 + TypeScript + Vite. Fenster ohne Rahmen 1240×680, Name „Judgement — C&C Generals: Zero Hour“, Kennung `com.joel.judgement.launcher`, Version 0.0.1. Kein Installer (`bundle.active = false`).
- **Was er kann:** Titel „JUDGEMENT“, Abzeichen „DIRECTX 11 · 64-BIT“, Hintergrundbild mit Wasser, das der Maus folgt (`WaterRippleCanvas`, WebGL2-Höhenfeld; je Sprache ein Bild `src/assets/hero-bg.jpg` / `hero-bg-en.jpg`), Sprache Deutsch/Englisch (`i18n.ts`, gespeichert im Browser-Speicher), Fenster „Credits“ und „Changelog“ (eigene Fenster über Rust-Befehle `open_credits_window` / `open_changelog_window`), Minimieren/Schließen.
- **Was er noch nicht kann:** „SPIEL STARTEN“ und „Settings“ sind nur Attrappen (`dummy-btn`, `aria-disabled`). Der Rust-Teil hat keine Befehle für Spiel, Dateien oder Netz. „Engine Status: BEREIT · X64 DX11“ und „Build“ sind fester Text.
- **Rechte (Tauri-Capabilities):** nur Fenster minimieren/schließen/ziehen. Für Prozessstart, Dateien und Netz müssen Befehle im Rust-Teil dazukommen (nicht über Web-Plugins, damit die Oberfläche selbst nichts darf).

## Wozu
- **Mismatches verhindern:** Alle ~250 Spieler haben genau dieselbe exe, dieselben DLLs und dieselben Daten. Der Launcher prüft das vor jedem Start; das Spiel selbst prüft es vor jedem Mehrspieler-Spiel.
- **Updates ohne Handarbeit:** Eine neue Version kommt mit einem Klick (oder von selbst) bei allen an. Unsere Verhaltensänderungen (z. B. Wegfindung, [[Plan/Logik]]) sind nur dann unbedenklich, wenn wirklich alle dieselbe Version haben.
- **Einfacher Einstieg:** Steam-Spiel finden, unsere Dateien daneben einrichten, Spiel starten.

## Wissen für den Launcher (gilt unabhängig vom Launcher)
- **Spieldaten:** Die exe lädt alle `*.big` aus dem **Arbeitsordner** und das Basisspiel aus `ZH_Generals\` darin (Steam schreibt keinen Generals-Registry-Eintrag; `BIGFileSystem.cpp`). Die Daten gehören EA und werden **nie** verteilt; jeder braucht sein eigenes Steam-Spiel („The Ultimate Collection“, Steam-App 2732960).
- **Eigener Ordner geht ohne Spielcode-Änderung** (entschieden, [[Entscheidungen]]): `generalszh.exe -setCwd <Steam-Ordner>` (`CommandLine.cpp`, `parseSetCwd`); `*.big` kommen dann aus dem Steam-Ordner, DLLs aus dem exe-Ordner. Geprüft vom Kollegen 2026-12-15: Prüf-Replay `blitze` gleiche Kennzahl wie im Testordner, im Steam-Ordner keine Datei geändert.
- **Steam finden** (so hat es der Kollege gebaut und geprüft): Registry `HKCU\Software\Valve\Steam` → `SteamPath`, dann `steamapps\libraryfolders.vdf` (alle Bibliotheken), dann `steamapps\appmanifest_2732960.acf` → Installationsordner. Dort 12 Pflicht-`.big` prüfen.
- **Dateien unserer x64-Version** (LA0 des Kollegen): `generalszh.exe`, `OpenAL32.dll`, `avcodec-62.dll`, `avformat-62.dll`, `avutil-60.dll`, `swscale-9.dll`, `z.dll`; `swresample-6.dll` importiert keine unserer Dateien (prüfen, bevor sie wegfällt). Shader stecken in der exe. Alle brauchen die **VC++-Laufzeit 2015–2022 x64** (`MSVCP140`, `VCRUNTIME140_1`, `MSVCP140_ATOMIC_WAIT`): prüfen und notfalls die Microsoft-Installation anbieten, oder die DLLs app-lokal beilegen (Microsoft erlaubt das).
- **Benutzerdaten:** `Dokumente\Command and Conquer Generals Zero Hour Data` (Options.ini, Replays, Spielstände, eigene Karten), dieselben Ordner wie das Original.
- **Prüfsummen im Spiel:** Das Spiel rechnet beim Start eine exe-Prüfsumme (`m_exeCRC`: CRC über die exe-Datei + Versionsnummer + `SkirmishScripts.scb`/`MultiplayerScripts.scb`) und eine INI-Prüfsumme (`m_iniCRC`, nur `Data\INI\…`, keine Sprachdateien) und schreibt beide in jedes Replay. Jede andere exe, auch nur ein anderer Zeitstempel, ist eine andere Version.
- **Kommandozeile, die der Launcher braucht** (Spielcode, Zweige des Kollegen, noch nicht in `dx11`): `-joinLAN <IPv4>` tritt einem Netzwerk-Spiel bei (`kollege/joinlan`); `-fps <n>` / `-noFPSLimit` (`kollege/fps-kamera`). Netzwerk-Spiele kündigen sich per UDP an (Port 8086, `MSG_GAME_ANNOUNCE` alle 10 s, Paket 6 Byte Kopf + 471 Byte `LANMessage`); Direktverbindungs-Spiele kündigen sich nicht an.
- **Fenstertitel:** zeigt heute den Autor des letzten Commits (Erbe von TheSuperHackers, `version.cpp`). Muss durch den Projektnamen ersetzt werden.
- **Lizenz:** Der Engine-Code steht unter **GPL-3.0**. Wer die exe weitergibt, muss den Quellcode zugänglich machen; das Engine-Repo ist öffentlich, also reicht es, wenn der Code **jeder** verteilten Version als Commit gepusht ist.
- **Im Repo:** `Core/Tools/Launcher` ist der alte EA-Launcher, er wird nicht verwendet.

## Spielseitig schon gebaut (Kollege 2026-12-15, Zweige auf dem alten `main`, noch nicht in `dx11`)
- **Gleiche Version im LAN** (`kollege/lan-version` `5fba5de84`, `92c11cff2`): `LANAPI::handleRequestJoin` lehnt einen Beitritt ab, wenn exe- oder INI-Prüfsumme abweicht (war für Zero Hour mit „@todo Enable CRC checks!“ abgeschaltet); Meldung „LAN:ErrorCRCMismatch“. Dazu behoben: Bei Direktverbindung fragte ein abgelehntes Spiel bei jeder Ankündigung erneut an (Meldung nach Meldung). Geprüft mit zwei Spielen auf einem PC (lokaler Test-Patch für Mehrfachstart). Offen: zwei PCs über Radmin, englische gegen deutsche Steam-Fassung. Ein Gastgeber mit älterer exe prüft nicht.
- **Beitritt per Kommandozeile** (`kollege/joinlan` `2004f4262`): `-joinLAN <IPv4>` geht Hauptmenü → LAN-Lobby → Direktverbindung. Die Lobby muss im Stapel bleiben (nur sie ruft `TheLAN->update()`).
- **Bildrate frei, Kamerahöhe** (`kollege/fps-kamera` `8c2b5415b`): Logik-Takt fest 30 (`enableLogicTimeScale` in `GameMain`), Regler „Kamerahöhe“ im Optionsmenü (`MaxCameraHeight` in Options.ini, bis 2×), zur Laufzeit als Kopie des Scrollgeschwindigkeits-Reglers gebaut, `.wnd` unverändert. **Offen: beweisen, dass die Logik-Kennzahlen der Prüf-Replays gleich bleiben.** Einheiten bewegen sich weiter in 30er-Schritten (weich erst mit L5a, [[Plan/Logik]]).

## Schon verteilt (aus der Zeit des Kollegen-Launchers)
- Zweig `releases` im öffentlichen Engine-Repo: `channels/test` = 4, `builds/3` (0.1.0) und `builds/4` (0.2.0), je `manifest.txt` (SHA-256, Größe, Name je Datei), `manifest.sig` (ECDSA P-256, **Test-Schlüssel**) und die Dateien nach SHA-256 benannt; Abruf über `raw.githubusercontent.com`.
- Build 4 = x64-exe, beim Kollegen lokal gebaut aus `kollege/spitzen` `adfd33801` + den drei Zweigen oben, **aus keinem Commit nachbaubar**; das Manifest nennt keinen Quell-Commit. Enthält das noch nicht abgenommene Spitzen-Verhalten. Build 3 enthielt laut Kollege einen Test-Zusatz für den Mehrfachstart.
- Der Kollegen-Launcher enthielt vier Werbebilder der Steam-Seite (EA-Material).

## Muss (erste Version des Judgement-Launchers)
1. **Spiel finden** und prüfen (siehe „Steam finden“); sonst Ordner von Hand wählen.
2. **Unsere Version einrichten** in einem eigenen Ordner, ohne Original-Dateien zu überschreiben ([[CLAUDE]]).
3. **Prüfen vor jedem Start:** jede unserer Dateien gegen ein signiertes Verzeichnis (SHA-256). Abweichung → reparieren oder Start verweigern.
4. **Updates:** Verzeichnis laden, Signatur prüfen, nur geänderte Dateien laden, jede Datei prüfen, erst umschalten, wenn alles da ist (alte Version bleibt bis dahin spielbar). Auch der Launcher selbst.
5. **Spiel starten** mit `-setCwd <Steam-Ordner>` und den gewählten Argumenten.
6. **Gleiche Version im Mehrspieler:** im Spiel über `kollege/lan-version`; im Launcher die Version gut sichtbar.
7. **Ohne Administratorrechte.**

## Soll / Kann
- Soll: Einstellungen vor dem Start (Auflösung, Fenster, Bildrate, später die Grafik-Optionen aus Etappe 3b), Kanal „Test“ neben „Stabil“, Mismatch-Hilfe (Replay und Log als ZIP, nur der Spieler gibt es weiter), Deinstallation nur unserer Dateien.
- Kann: Liste der Netzwerk-Spiele mit „Beitreten“ (`-joinLAN`), Online-Lobby, Neuigkeiten aus dem Changelog.

## Kriterien
- **Sicherheit:** Updates nur signiert (privater Schlüssel nur beim Nutzer), nur HTTPS, jede Datei per SHA-256 geprüft, bevor sie benutzt wird.
- **Datenschutz:** kein Konto, keine Telemetrie; der Launcher lädt nur Verzeichnis und Dateien.
- **Kosten:** Betrieb kostenlos.
- **Kein fremder Code** aus Forks oder späterer TheSuperHackers-Arbeit; Bibliotheken nur mit klarer Lizenz und festen Versionen.
- **Keine EA-Bilder oder -Daten** im Launcher.
- **Robust:** Abbruch mitten im Update hinterlässt eine startbare alte Version.
- **Windows 10/11 x64**, Deutsch und Englisch (hat der Judgement-Launcher schon).

## Teilschritte (Vorschlag, Reihenfolge mit dem Nutzer abstimmen)
- [ ] **JL0 Sichern:** Judgement-Launcher in Git (eigenes Repo oder Ordner im Engine-Repo, Frage J1), ohne `node_modules`, `dist`, `src-tauri/target`.
- [ ] **JL1 Spiel finden und starten:** Rust-Befehle Steam suchen, Pflicht-`.big` prüfen, exe mit `-setCwd` starten; „SPIEL STARTEN“ echt machen, Status echt anzeigen.
- [ ] **JL2 Versionsprüfung:** signiertes Verzeichnis + SHA-256 je Datei vor jedem Start (Format offen, Frage J3).
- [ ] **JL3 Updates** mit Rückfall und Selbst-Update.
- [ ] **JL4 Einstellungen** (Bildrate, Auflösung; Grafik nach Etappe 3b).
- [ ] **JL5 Netzwerk-Spiele** (Liste, Beitreten).
- [ ] **JL6 Verteilung** an 2–3 Tester, dann alle.

## Offene Fragen (entscheidet der Nutzer)
- **J1:** Wohin mit dem Launcher-Code: eigenes Repo oder in das Engine-Repo (dann öffentlich)?
- **J2 Projektname:** Der Launcher heißt „Judgement“. Ist das der Projektname, auch für den Fenstertitel des Spiels?
- **J3 Updates:** Das Format des Zweigs `releases` (signiertes Manifest, Dateien nach SHA-256) weiterverwenden, im Judgement-Launcher neu in Rust gebaut? Und was passiert mit Build 3/4, die schon im Kanal `test` liegen?
- **J4 Bilder:** Woher stammen `hero-bg.jpg`/`hero-bg-en.jpg` (eigene oder fremde Rechte)?
- **J5 Schlüssel:** Wer signiert Versionen (Schlüssel nur auf dem Haupt-PC)? Wer darf den Kanal „Test“ befüllen?
- **J6 Code-Signatur:** Ohne Zertifikat warnt Windows SmartScreen beim ersten Start. Hinnehmen oder bezahlen (z. B. Azure Trusted Signing etwa 10 $/Monat)?
