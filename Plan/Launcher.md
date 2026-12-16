# Launcher

Etappe 6 in [[Plan/Roadmap]]. Entscheidungen dazu: [[Entscheidungen]] („Eigener Launcher“, „Geschlossene Community“).

**Es gilt nur der eigene Launcher des Nutzers, der Judgement-Launcher** (Nutzer 2026-12-15: „ich habe ein eigenen gebaut, wir benutzen nur den, kein anderen“). Der Launcher des Kollegen (C++/ImGui, `kollege/launcher`) ist verworfen; aus seiner Arbeit bleibt nur das Wissen unten und die Änderungen im Spielcode.

## Judgement-Launcher: Stand 2026-12-15 (abends, eingebunden)
- **Ort:** `C:\Users\tanki\Desktop\judgement-launcher`, **lokales Git-Repo** (Zweig `main`, Commits `24c6d77` Stand des Nutzers, `71f5038` Rust-Teil, `1b52114` Oberfläche, `0672e15` eigener Spielordner). Kein Remote, nichts gepusht (Frage J1).
- **Technik:** Tauri 2 (Rust) + React 19 + TypeScript + Vite. Fenster ohne Rahmen 1240×680, Kennung `com.joel.judgement.launcher`, Version 0.0.1. Kein Installer (`bundle.active = false`). Design des Nutzers unverändert, neue Teile im selben Stil (`src/styles/panels.css`).
- **Ordner neben der Launcher-exe** (tragbar, nicht AppData; für Tests `JUDGEMENT_ROOT`): `launcher.json` (Einstellungen), `versions/<build>/` (unsere Version, höchstens aktuelle + vorige), `current`, `download/<build>/` (fortsetzbar), **`game/`** (eigener Spielordner, siehe Wissen).
- **Rust-Module** (`src-tauri/src`): `steam.rs` (Steam finden, 12 Pflicht-`.big`), `gamedata.rs` (eigener Spielordner), `manifest.rs` (Format + Signatur), `install.rs` (Versionen, Umschalten, Aufräumen), `update.rs` (Kanal/Release über HTTPS, nur Geändertes laden, Selbst-Update), `game.rs` (VC-Laufzeit, Bildschirm-Hz, Start), `lan.rs` (Netzwerk-Spiele hören), `settings.rs`, `lib.rs` (Tauri-Befehle). Werkzeug `judgement-release` (keygen/pubkey/make/verify/channel).
- **Oberfläche:** Status und Build echt; großer Knopf je nach Lage INSTALLIEREN / UPDATE / SPIELDATEN EINRICHTEN / SPIEL STARTEN / LÄUFT; Fortschrittsanzeige; Fenster „Settings“ (Zero-Hour-Ordner automatisch oder von Hand, Spielordner abgleichen, Auflösung, Fenster, Bildrate, Kanal, Update-Suche, Dateien prüfen, Version aus Ordner installieren, Ordner öffnen) und „Netzwerk“ (Spiele im LAN/Radmin mit Beitreten, Beitritt per IP).
- **Signatur:** Format `JUDGEMENT-MANIFEST 1` (wie `releases` des Kollegen, aber eigenes Magic), ECDSA P-256. **Neuer Schlüssel**, privater Teil nur in `C:\Users\tanki\judgement-schluessel\release.key` (nicht im Repo, sichern!), öffentlicher in `src-tauri/release-public-key.txt`. Build 3/4 des Kollegen (Test-Schlüssel) nimmt der Launcher nicht an.
- **Update-Adressen (eingebaut, noch leer):** `raw.githubusercontent.com/Gamertake1008/ZH-Engine/releases/judgement/channels/{channel}` und `…/judgement/builds/{build}/`. Dort ist noch nichts veröffentlicht (braucht OK des Nutzers); bis dahin meldet der Launcher „noch keine Version“.
- **Geprüft:** 8 Rust-Tests (Manifest-Angriffe, Signatur, VDF, LAN-Paket hin und zurück, Spielordner-Liste), Update-Weg gegen lokalen Server (neu, Teil-Update, Reparatur, kein Rückschritt, fremde Signatur, falscher Inhalt, falscher Kanal, nur HTTPS), Ende-zu-Ende mit der echten 32-Bit-DX11-exe vom 11.12.: über die Oberfläche installiert, Spielordner eingerichtet (298 Dateien, 2,66 GB), gestartet mit `-mute`, Original-Zero-Hour ohne Contra (vom Nutzer bestätigt: „hat funktioniert“), LAN-Liste mit nachgebauten Ankündigungen.

## Download-Server und „nur dieser Launcher“ (2026-12-15 spät)
- Nutzer: „Orbit aus meinem Cloudflare-System löschen und Judgement hinzufügen“, „nur den Launcher, kein anderer wird akzeptiert“, „vollständige exe auf Cloudflare“, NovaA auch raus. **Orbit und NovaA sind bei Cloudflare gelöscht** (Worker `orbit-license`, `orbit-download`, D1 `orbit-licenses`, KV `nova_app`; ohne Sicherung, Nutzerwahl).
- **Server live:** https://judgement.orbit-launcher.workers.dev (Worker `judgement`, Code in `judgement-launcher/server/`). Seite `/` und `/download/judgement-launcher.exe` öffentlich (Launcher 0.0.1 liegt dort). `/v1/channels/<kanal>` und `/v1/builds/<build>/…` nur mit Kopf `x-judgement-auth` (HMAC-SHA256 mit `client.secret`, höchstens 10 min alt), sonst 403. Dateien über 24 MiB teilt `publish.mjs` in Stücke, der Worker setzt sie zusammen (Cloudflare-Grenze 25 MiB). Noch **keine Spielversion** veröffentlicht.
- Unteradresse `orbit-launcher` lässt sich nur im Cloudflare-Dashboard ändern (Schnittstelle lehnt ab); im Launcher steht die Adresse an einer Stelle (`update.rs`, `server!()`). Mit dem neuen Namen ändern.
- **Spiel startet nur über den Launcher:** ZH-Engine `422f0ab57` (dx11): Mit CMake `-DRTS_LAUNCHER_SECRET_FILE=<game.secret>` prüft `WinMain` das Ticket `JUDGEMENT_TICKET` (HMAC, höchstens 60 s alt, Eltern-Prozess = Launcher), sonst Hinweis und Ende. Ohne die Option keine Änderung (Entwickler-Builds, Prüf-Replays). Getestet: direkt gestartet → Hinweis; über den Launcher → läuft 40 s.
- Geheimnisse `client.secret`, `game.secret`, `release.key` nur in `C:\Users\tanki\judgement-schluessel\` (build.rs liest sie; Release-Build ohne sie bricht ab). Ehrliche Grenze: Wer die Launcher-exe zerlegt, kommt an die Geheimnisse.
- **Eigene Spieldaten (ab Launcher 0.0.3):** `.big` im Versionsordner neben der exe (z. B. `TerrainHDZH.big`); der Launcher startet dann mit `-mod <Versionsordner>` (`game.rs` `own_data_arguments`), das Spiel lädt sie zusätzlich und vorrangig (`BIGFileSystem::loadMods`). `-mod` berührt nur die Dateisuche (Archive, Videos, Mauszeiger), keine Netz-Prüfsumme außer über INI-Inhalte. Bewiesen mit roter Test-.big (Boden rot nur mit `-mod`).
- **Aktuell (2026-12-16 mittags): Build 14 (stable) / Build 15 (test)** = `0.1.6-0b49159b7` (Spiel wie Build 12/13, mit `JudgementDaten.big`, [[Plan/Judgement-Daten]]) + **Launcher 0.0.4** (Launcher-Repo `a07c5d4`, ZIP für den Kollegen `Desktop\judgement-launcher-a07c5d4.zip`).
- **Selbst-Update ab 0.0.4:** Nach dem Austausch der exe startet der Launcher von selbst neu (`restart_launcher`, Pfad beim Start gemerkt; „Spielen“ bis dahin gesperrt; der neue löscht `.old.exe` mit Wiederholung). Bis 0.0.3 lief der alte Launcher weiter und startete das Spiel nach altem Wissen (Nutzer 12-16: Regler fehlte, weil 0.0.2 kein `-mod` kannte). Die Meldung „bitte neu starten“ kam nie: `serde(rename_all)` benennt bei Enums nur Varianten um, das Feld hieß `launcher_replaced` statt `launcherReplaced` (jetzt `rename_all_fields`, mit Test). **Der Wechsel 0.0.3 → 0.0.4 braucht noch einmal einen Neustart von Hand**, erst ab 0.0.4 geht es von selbst. Geprüft mit lokalem Server (Einstellungen `channelUrl`/`releaseUrl`, Version mit veränderter Launcher-exe, Knopf über WebView2-Fernsteuerung: `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=…` plus eigener `WEBVIEW2_USER_DATA_FOLDER`, sonst hängt sich die WebView an den laufenden Launcher des Nutzers): alter Prozess endet nach 2 s, neuer startet, `.old.exe` weg.
- **Launcher 0.0.5 fertig, noch nicht veröffentlicht** (Repo `b6abad0`): **mit dem nächsten Spiel-Update veröffentlichen** (Schritte „Einen neuen Launcher veröffentlichen“ in [[Anleitung-Veroeffentlichen]], danach neue ZIP für den Kollegen). Inhalt: gesperrte `.old.exe` → Ausweichname `.old-N.exe` (Nutzer 12-16 „Launcher umbenennen: Zugriff verweigert“, sein Launcher lief aus der `.old.exe`); gescheiterter Tausch wird bei gleicher Version nachgeholt (`launcherOutdated` in `check_for_update`, „Installieren“ tauscht). Stand beim Nutzer 12-16: Launcher-exe noch 0.0.3, Build 15 installiert, Spiel startet richtig mit `-mod` (Nutzer: „funktioniert, top“); sein 0.0.3 tauscht sich beim nächsten neuen Build selbst.
- Davor Build 12/13 = `0.1.5-0b49159b7`. Davor Build 10/11 = `0.1.4-8a7fc858b` + Launcher 0.0.3. Davor Build 8 / 9 = `0.1.3-5e73b39f8` (Glühen aus `kollege/grafik-3b`), mit `node publish.mjs release … beide` ([[Anleitung-Veroeffentlichen]]). Davor: Build 6/7 = `0.1.2-8e1b2eb82` (Ton-Fix), Build 4/5 = `0.1.1-d2fed7ee8` (mit `-joinLAN` und LAN-Prüfsummen; Update 3 → 4 mit dem Launcher 0.0.2 geprüft). **Vorher 2026-12-15:** Build 1 (stable, Launcher 0.0.1, ersetzt), **Build 2 (stable) und Build 3 (test)** = x64 aus `dx11` `c4f74ae79` mit Sperre (exe + `OpenAL32`, `avcodec-62`, `avformat-62`, `avutil-60`, `swscale-9`, `z.dll`; `swresample` braucht die exe nicht) + Launcher 0.0.2. Fehler in 0.0.1: Standard-Kanal war `test` → Spieler sahen „noch keine Version“; 0.0.2 steht auf `stable`, Build 3 holt 0.0.1-Launcher nach. Geprüft: frisch von der Seite geladener Launcher 0.0.1 → Build 3 installiert, sich selbst auf 0.0.2 getauscht (`.old.exe`), Spielordner eingerichtet, Spiel gestartet (lief, ohne Absturzbericht beendet – wohl vom Nutzer, weil ohne `-mute` im Vollbild). Gleich nach einem Deploy liefert Cloudflare einige Sekunden lang noch 404.
- Die Versionsanzeige „v0.0.1 Alpha“ in der Oberfläche ist Text des Nutzers (nicht geändert).
- **Veröffentlichen einer Spielversion:** exe mit Geheimnis bauen → Ordner mit exe + DLLs → `judgement-release make <ordner> <aus> --version … --build N --channel stable --key …\release.key` → `node publish.mjs build <aus> stable` → `node publish.mjs deploy`. Launcher neu: `npx tauri build`, `node publish.mjs launcher <exe> <version>`, deploy (und als Datei in die Spielversion, dann tauscht er sich bei allen selbst).

## Wozu
- **Mismatches verhindern:** Alle ~250 Spieler haben genau dieselbe exe, dieselben DLLs und dieselben Daten. Der Launcher prüft das vor jedem Start; das Spiel selbst prüft es vor jedem Mehrspieler-Spiel.
- **Updates ohne Handarbeit:** Eine neue Version kommt mit einem Klick (oder von selbst) bei allen an. Unsere Verhaltensänderungen (z. B. Wegfindung, [[Plan/Logik]]) sind nur dann unbedenklich, wenn wirklich alle dieselbe Version haben.
- **Einfacher Einstieg:** Steam-Spiel finden, unsere Dateien daneben einrichten, Spiel starten.

## Wissen für den Launcher (gilt unabhängig vom Launcher)
- **Spieldaten:** Die exe lädt alle `*.big` aus dem **Arbeitsordner** und das Basisspiel aus `ZH_Generals\` darin (Steam schreibt keinen Generals-Registry-Eintrag; `BIGFileSystem.cpp`). Die Daten gehören EA und werden **nie** verteilt; jeder braucht sein eigenes Steam-Spiel („The Ultimate Collection“, Steam-App 2732960).
- **Eigener Spielordner** (Nutzer 2026-12-15: „mach doch ein eigenen Ordner wo alle Spieldateien drinne sind, so haben wir es früher mit Mods gemacht“): Der Launcher kopiert die **Original-Daten** aus dem Steam-Ordner nach `<Launcher>\game\` und startet `generalszh.exe -setCwd <game>` (`CommandLine.cpp`, `parseSetCwd`). Grund: Im Steam-Ordner liegt Contra (`!ContraXBeta2_*.big/.ctr`), das sonst mitgeladen wird. Kopiert wird nur: jede `.big` ohne `!` im Hauptordner und in `ZH_Generals`, `Data/{Cursors,Movies,English,WaterPlane,Scripts}` beider Spiele, `MSS`, `mss32.dll`, `binkw32.dll` (Miles und Bink lädt die exe zur Laufzeit aus dem Arbeitsordner, nicht über die Import-Tabelle). Contra hat `Data/Scripts/*.scb` und `Scripts.ini` zu `.backup` umbenannt; fehlt das Original, bekommt die Kopie den alten Namen. Abgleich über Größe + Änderungszeit, nur Geändertes wird kopiert, eigene Dateien im Spielordner bleiben. Der Steam-Ordner wird nur gelesen.
- **Steam finden** (so hat es der Kollege gebaut und geprüft): Registry `HKCU\Software\Valve\Steam` → `SteamPath`, dann `steamapps\libraryfolders.vdf` (alle Bibliotheken), dann `steamapps\appmanifest_2732960.acf` → Installationsordner. Dort 12 Pflicht-`.big` prüfen.
- **Dateien unserer x64-Version** (LA0 des Kollegen): `generalszh.exe`, `OpenAL32.dll`, `avcodec-62.dll`, `avformat-62.dll`, `avutil-60.dll`, `swscale-9.dll`, `z.dll`; `swresample-6.dll` importiert keine unserer Dateien (prüfen, bevor sie wegfällt). Shader stecken in der exe. Alle brauchen die **VC++-Laufzeit 2015–2022 x64** (`MSVCP140`, `VCRUNTIME140_1`, `MSVCP140_ATOMIC_WAIT`): prüfen und notfalls die Microsoft-Installation anbieten, oder die DLLs app-lokal beilegen (Microsoft erlaubt das).
- **Benutzerdaten:** `Dokumente\Command and Conquer Generals Zero Hour Data` (Options.ini, Replays, Spielstände, eigene Karten), dieselben Ordner wie das Original.
- **Prüfsummen im Spiel:** Das Spiel rechnet beim Start eine exe-Prüfsumme (`m_exeCRC`: CRC über die exe-Datei + Versionsnummer + `SkirmishScripts.scb`/`MultiplayerScripts.scb`) und eine INI-Prüfsumme (`m_iniCRC`, nur `Data\INI\…`, keine Sprachdateien) und schreibt beide in jedes Replay. Jede andere exe, auch nur ein anderer Zeitstempel, ist eine andere Version.
- **Kommandozeile, die der Launcher braucht** (Spielcode, Zweige des Kollegen, noch nicht in `dx11`): `-joinLAN <IPv4>` tritt einem Netzwerk-Spiel bei (`kollege/joinlan`, steht außerhalb von `RTS_DEBUG`, wirkt im Release). **`-fps <n>` / `-noFPSLimit` gibt es nur im Debug-Build** (in `dx11` und `kollege/fps-kamera` innerhalb `#if defined(RTS_DEBUG)`, geprüft 2026-12-15; im Release-Spiel blieb die Anzeige bei 30). Der Launcher gibt sie schon mit; spielseitig müssen sie aus dem Debug-Block (offener Punkt unten). Netzwerk-Spiele kündigen sich per UDP an (Port 8086, `MSG_GAME_ANNOUNCE` alle 10 s, Paket 6 Byte Kopf + 471 Byte `LANMessage`); Direktverbindungs-Spiele kündigen sich nicht an.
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

## Teilschritte
- [x] **JL0 Sichern:** lokales Git-Repo (J1 offen: wohin pushen).
- [x] **JL1 Spiel finden und starten** (Steam, Pflicht-`.big`, VC-Laufzeit, eigener Spielordner, Start mit `-setCwd`).
- [x] **JL2 Versionsprüfung** (signiertes Manifest, SHA-256 je Datei, „Dateien prüfen“).
- [x] **JL3 Updates** mit Rückfall (vorige Version bleibt) und Selbst-Update (laufende exe → `.old.exe`).
- [x] **JL4 Einstellungen** (Auflösung, Fenster, Bildrate, Kanal; Grafik nach Etappe 3b).
- [x] **JL5 Netzwerk-Spiele** (Liste über UDP 8086, nur zuhören; Beitreten per `-joinLAN`).
- [ ] **JL6 Verteilung:** erste echte Version bauen (x64 aus einem Commit), mit `judgement-release make` signieren, nach `releases/judgement/` veröffentlichen (nur nach OK), Release-exe des Launchers bauen, an 2–3 Tester.
- **Offen im Launcher:**
  - Fehlermeldungen aus Rust sind nur Deutsch (englische Oberfläche zeigt sie deutsch).
  - VC-Prüfung sucht die x64-Laufzeit; die 32-Bit-Test-exe braucht die x86-Laufzeit (für die x64-Version passt es).
  - Benutzerdaten (Options.ini, Replays) teilen sich weiter den Dokumente-Ordner mit dem Original und Contra.
  - Die Patchnotes des Nutzers sagen noch „Spieldatei-Integration & Auto-Updater folgen“ (Text des Nutzers, nicht geändert).
- **Offen im Spiel** (für Etappe 6): `-fps`/`-noFPSLimit` aus `RTS_DEBUG` holen; `kollege/joinlan` mergen.

## Offene Fragen (entscheidet der Nutzer)
- **J1:** Wohin mit dem Launcher-Code: eigenes Repo oder in das Engine-Repo (dann öffentlich)?
- **J2 Projektname:** Der Launcher heißt „Judgement“. Ist das der Projektname, auch für den Fenstertitel des Spiels?
- **J3 Updates:** vorläufig so gebaut: Format des Kollegen in Rust nachgebaut, eigenes Magic, neuer Schlüssel, eigener Unterordner `releases/judgement/`. Offen: Ist das so recht, und was passiert mit Build 3/4 des Kollegen im Kanal `test`?
- **J4 Bilder:** Woher stammen `hero-bg.jpg`/`hero-bg-en.jpg` (eigene oder fremde Rechte)?
- **J5 Schlüssel:** vorläufig: Schlüssel nur auf dem Haupt-PC (`C:\Users\tanki\judgement-schluessel\release.key`). Offen: Wer darf den Kanal „Test“ befüllen? Sicherung des Schlüssels (ohne ihn kann niemand mehr Updates ausliefern).
- **J6 Code-Signatur:** Ohne Zertifikat warnt Windows SmartScreen beim ersten Start. Hinnehmen oder bezahlen (z. B. Azure Trusted Signing etwa 10 $/Monat)?
