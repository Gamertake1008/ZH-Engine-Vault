# Launcher

Etappe 6 in [[Plan/Roadmap]]. Entscheidungen dazu: [[Entscheidungen]] („Eigener Launcher“, „Geschlossene Community“). Plan vom Kollegen, 2026-12-15. **Begonnen 2026-12-15** (Nutzer: „Ja du sollst damit anfangen“): Zweig `kollege/launcher` (Basis `origin/main`, Ordner `Launcher/`, eigenes CMake-Projekt, nicht Teil des Spiel-Baus). Stand unten bei den Teilschritten.

## Wozu
- **Mismatches verhindern:** Alle ~250 Spieler haben genau dieselbe exe, dieselben DLLs und dieselben Daten. Der Launcher prüft das vor jedem Start; das Spiel selbst prüft es vor jedem Mehrspieler-Spiel.
- **Updates ohne Handarbeit:** Eine neue Version kommt mit einem Klick (oder von selbst) bei allen an. Unsere Verhaltensänderungen (z. B. Wegfindung, [[Plan/Logik]]) sind nur dann unbedenklich, wenn wirklich alle dieselbe Version haben (Nutzer 2026-12-15: „Die selbe Version erhalten sowieso später alle durch einen Launcher“).
- **Einfacher Einstieg:** Steam-Spiel finden, unsere Dateien daneben einrichten, Spiel starten. Keine Ordner von Hand kopieren.

## Was heute gilt (Bestandsaufnahme 2026-12-15)
- **Spieldaten:** Die exe lädt alle `*.big` aus **ihrem eigenen Ordner** und das Basisspiel aus `ZH_Generals\` daneben (Steam schreibt keinen Generals-Registry-Eintrag; `BIGFileSystem.cpp`, `loadArchiveFilesFromDirectory`). Darum liegt die exe heute *im* Spielordner. Die Daten gehören EA und werden **nie** verteilt ([[Entscheidungen]]); jeder braucht sein eigenes Steam-Spiel („The Ultimate Collection“).
- **Unsere Dateien (x64):** `generalszh.exe`, `OpenAL32.dll`, FFmpeg (`avcodec-62`, `avformat-62`, `avutil-60`, `swresample-6`, `swscale-9`), `z.dll`; später die kompilierten Shader, falls sie nicht in der exe stecken. Zusammen wenige 10 MB.
- **Benutzerdaten:** `Dokumente\Command and Conquer Generals Zero Hour Data` (Options.ini, Replays, Spielstände, eigene Karten; `GlobalData.cpp`, `BuildUserDataPathFromRegistry`). Dieselben Ordner nutzt das Original.
- **Prüfsummen im Spiel:** Das Spiel rechnet beim Start eine exe-Prüfsumme (`m_exeCRC`) und eine INI-Prüfsumme (`m_iniCRC`) und schreibt beide in jedes Replay. **Im LAN-Beitritt ist der Vergleich für Zero Hour abgeschaltet** (`LANAPIhandlers.cpp:290`, `#if !RTS_ZEROHOUR`, „@todo Enable CRC checks!“): Wer eine andere exe oder andere INIs hat, kann beitreten und erzeugt dann einen Mismatch. Karten werden nur über ihren Namen und eine Datei-Prüfsumme abgeglichen.
- **Lizenz:** Der Engine-Code steht unter **GPL-3.0** (`LICENSE.md`). Wer die exe weitergibt, muss den Empfängern auch den Quellcode zugänglich machen (Frage F2).
- **Im Repo:** `Core/Tools/Launcher` ist der alte EA-Launcher (Patch-Download über `patchw32.dll`); er wird nicht weiterverwendet.

## Muss (erste Version)
1. **Spiel finden:** Steam-Installation über die Registry (`HKCU\Software\Valve\Steam`, `SteamPath`) und `steamapps\libraryfolders.vdf`; sonst Ordner von Hand wählen. Prüfen, dass Zero Hour und `ZH_Generals` vollständig und in der erwarteten Steam-Fassung sind (Prüfsummen-Liste der Original-Dateien, nur Prüfsummen verteilen, keine Daten).
2. **Unsere Version einrichten** (wohin: Frage F3), **ohne Original-Dateien zu überschreiben** ([[CLAUDE]]).
3. **Prüfen vor jedem Start:** jede unserer Dateien gegen das signierte Verzeichnis der aktuellen Version (SHA-256). Abweichung → reparieren (neu laden) oder Start verweigern.
4. **Updates:** Verzeichnis (Manifest) laden, **Signatur prüfen**, nur geänderte Dateien laden, jede Datei per SHA-256 prüfen, erst wenn alles da ist umschalten (alte Version bleibt bis dahin spielbar, Rückfall möglich). Auch der Launcher selbst wird so aktualisiert.
5. **Spiel starten** mit den richtigen Argumenten; Launcher geht danach aus dem Weg (kein Dauer-Prozess).
6. **Gleiche Version im Mehrspieler erzwingen:** im Spiel den LAN-Prüfsummen-Vergleich wieder einschalten und auf unsere Prüfsumme erweitern (Spielcode, Frage F6); im Launcher die Versionsnummer gut sichtbar zeigen.
7. **Ohne Administratorrechte** installierbar und lauffähig (Installation unter dem Benutzerprofil oder im gewählten Ordner).

## Soll
- **Einstellungen** vor dem Start: Auflösung, Fenstermodus, die neuen Grafik-Einstellungen aus Etappe 3b. Schreibt `Options.ini`; das Spiel bleibt die Stelle, die sie liest.
- **Kanal „Test“** neben „Stabil“: Tester bekommen eine neue Version vor allen anderen. Mehrspieler nur innerhalb desselben Kanals und derselben Version.
- **Mismatch-Hilfe:** Nach einem Mismatch Replay und Log einsammeln und als ZIP bereitlegen, das der Spieler selbst weitergibt. Hochladen nur mit ausdrücklicher Zustimmung und nur, wenn es ein kostenloses Ziel gibt (Frage F5).
- **Deinstallation**, die nur unsere Dateien entfernt.

## Kann (später, eigene Schritte in Etappe 6)
- Online-Lobby und Vermittlung (Roadmap: „wenn kostenlos machbar“), Radmin/Hamachi-Hinweise, mehr als 8 Spieler. Gehören zu „Netzwerk“, nicht in die erste Version.
- Neuigkeiten/Änderungsliste der Version im Launcher.
- Eigene Karten-Pakete der Community verteilen (dann mit denselben Prüfsummen).

## Kriterien
- **Sicherheit:** Jede Update-Datei ist über das Manifest signiert (privater Schlüssel nur beim Nutzer, öffentlicher Schlüssel im Launcher). Nur HTTPS. Keine ausführbaren Dateien aus anderen Quellen. Nach dem Laden wird jede Datei per SHA-256 geprüft, bevor sie benutzt wird. Wer den Server übernimmt, kann ohne den privaten Schlüssel nichts verteilen.
- **Datenschutz:** Der Launcher sendet nichts außer den Abrufen von Manifest und Dateien; kein Konto, keine Telemetrie, keine Nutzerkennung. Logs/Replays verlassen den PC nur, wenn der Spieler es auslöst.
- **Kosten:** Betrieb kostenlos (Hosting, Bandbreite). Ein Code-Signatur-Zertifikat kostet Geld (Frage F4).
- **Kein fremder Code** aus Forks oder späterer TheSuperHackers-Arbeit ([[Entscheidungen]]); Bibliotheken nur mit klarer Lizenz, mit SHA-256 festgenagelt.
- **Windows 10/11, x64** (wie die exe).
- **Robust:** Abbruch mitten im Update (Strom, Netz) hinterlässt eine startbare alte Version. Volle Platte, gesperrte Datei, Virenscanner werden mit klarer Meldung behandelt.
- **Klein und schnell:** Start bis Spielstart unter 2 s, wenn kein Update ansteht; Update lädt nur geänderte Dateien.
- **Auf Deutsch und Englisch** (Community-Sprache: Frage F7).

## Vorschlag Technik (Entscheidung Nutzer, Frage F1)
| | C++ mit Win32 + Dear ImGui (D3D11) | C# .NET 8 (WPF), eine exe | Rust + Tauri (Web-Oberfläche) |
|---|---|---|---|
| Passt zu unserem Bau | gleiche Werkzeuge (VS, CMake), eine Sprache | zweite Sprache, eigener Bau | dritte Sprache, Node/npm im Bau |
| Größe | ~2–3 MB | ~70 MB (eigenständig) oder .NET-Laufzeit nötig | ~5–10 MB, braucht WebView2 |
| HTTPS, SHA-256, Signatur | Windows-eigen (WinHTTP, CNG/BCrypt, ECDSA P-256) | eingebaut | Bibliotheken (crates) |
| Oberfläche | schlicht, aber vollständig im Griff | am bequemsten | am schönsten |
| Fremde Bibliotheken | nur Dear ImGui (MIT) | keine | viele (npm/crates) |
**Empfehlung: C++ mit Dear ImGui**: keine Laufzeit, kaum fremder Code (gut für „SHA-256 festnageln“ und Sicherheit), gleicher Bau wie die Engine.

## Offene Fragen (entscheidet der Nutzer)
- **F1 Technik:** C++/ImGui (Empfehlung), C#/.NET oder Rust/Tauri?
- **F2 Quellcode und Verteilung (GPL-3.0):** Die exe weiterzugeben verpflichtet, den Empfängern den Quellcode anzubieten. Möglichkeiten: Engine-Repo öffentlich machen; oder bei jeder Version ein Quellcode-Archiv mitverteilen. Das Engine-Repo ist heute privat.
- **F3 Wohin installieren:** ✅ **Entschieden (Nutzer 2026-12-15): eigener Ordner**, „da wir ja das Hauptspiel nicht kaputt machen wollen“. Geht **ohne Spielcode-Änderung**: Die exe kennt schon `-setCwd <Ordner>` (`CommandLine.cpp`, `parseSetCwd`); `*.big` und `ZH_Generals\` werden relativ zum Arbeitsordner geladen, DLLs aus dem exe-Ordner. Geprüft 2026-12-15: exe + 7 DLLs in `D:\ZH-Launcher-Test\Version`, Start mit `-setCwd` auf den Steam-Ordner → Prüf-Replay blitze gleicher Schlüssel wie im Testordner (2242837d), Fenster-Start bis ins Menü, im Steam-Ordner keine Datei geändert. Ursprüngliche Frage: (a) unsere Dateien in den Steam-Ordner neben das Original (einfach, wie heute; Original-Dateien bleiben unberührt, Steam-„Dateien prüfen“ lässt fremde Dateien liegen) oder (b) eigener Ordner, und die exe bekommt eine Option für den Datenordner (kleine Änderung an `BIGFileSystem`, Spielcode). (b) ist sauberer (Steam-Updates und andere Mods stören nicht).
- **F4 Code-Signatur:** Ohne Zertifikat warnt Windows SmartScreen beim ersten Start („Unbekannter Herausgeber“). Mit Zertifikat kostet es (z. B. Azure Trusted Signing etwa 10 $/Monat, klassische Zertifikate deutlich mehr). Warnung hinnehmen?
- **F5 Hosting der Updates:** ✅ **Entschieden (Nutzer 2026-12-15): über unser GitHub.** Offen dabei: Das Engine-Repo ist privat, Release-Dateien daraus kann der Launcher nur mit Anmeldung laden → ein eigenes **öffentliches** Repo nur für Versionen (z. B. `ZH-Releases`) unter demselben Konto; hängt an F2 (Quellcode). Ursprüngliche Frage: kostenlos z. B. GitHub Releases in einem **öffentlichen** Repo nur für Versionen (private Repos verlangen Anmeldung beim Laden) oder Cloudflare R2 (10 GB frei, Abruf kostenlos). Hängt an F2.
- **F6 Prüfsummen im Netzcode:** LAN-Beitritt wieder an exe- und INI-Prüfsumme binden (Spielcode, ändert Netzverhalten: Spieler mit anderer Version kommen nicht mehr ins Spiel). Ja?
- **F7 Sprachen:** Deutsch und Englisch, oder nur eine?
- **F8 Wer veröffentlicht:** Nur der Nutzer signiert Versionen (Schlüssel nur auf dem Haupt-PC)? Wer darf den Kanal „Test“ befüllen?

## Teilschritte (Vorschlag, in dieser Reihenfolge)
- [~] **LA0 Bestandsaufnahme messen:** Teil 1 erledigt 2026-12-15: Die x64-Version braucht `generalszh.exe` + `OpenAL32.dll`, `avcodec-62`, `avformat-62`, `avutil-60`, `swscale-9`, `z.dll` (`swresample-6.dll` importiert keine Datei unserer Version, wird wohl nicht gebraucht; prüfen, bevor wir sie weglassen). Shader stecken in der exe (kein `d3dcompiler` nötig). Alle brauchen die **VC++-Laufzeit 2015–2022 x64** (`MSVCP140`, `VCRUNTIME140_1`, `MSVCP140_ATOMIC_WAIT`) → Launcher muss sie prüfen und notfalls die Microsoft-Installation anbieten, oder wir legen die DLLs app-lokal bei (Microsoft erlaubt das). Launcher selbst ist statisch gebaut (läuft ohne Laufzeit). Offen: Steam-Fassungen bei 2–3 Spielern vergleichen, frischer PC. Ursprünglicher Plan: genaue Dateiliste, die die fertige x64-exe braucht (DLLs, Shader, Daten); welche Steam-Fassungen es gibt (Prüfsummen der Original-`*.big` bei 2–3 Spielern vergleichen); was ein frischer PC braucht (VC-Laufzeit?). Ergebnis hier eintragen.
- [x] **LA1 Versions-Verzeichnis und Signatur:** ✅ 2026-12-15, `kollege/launcher` `6501b50ef`. Format in `Launcher/core/Manifest.h` (Textdatei `manifest.txt`: Version, fortlaufende Build-Nummer, Kanal stable/test, je Datei SHA-256, Größe, Pfad; `manifest.sig` = ECDSA P-256; Dateien als `objects/<sha256>`, flach, passt zu Release-Dateien). Nur Windows-CNG, kein fremder Code. Werkzeug `zhrelease` (`keygen`, `make`, `verify`, `check`). 84 Tests bestehen; mit echter Version (8 Dateien) abgelehnt: veränderte Manifest-Zeile, fremder Schlüssel, ein Byte in der exe, vertauschte/fehlende Dateien, fehlende Signatur. Bauen: `D:\ZH-Messung\werkzeuge\build-launcher.cmd`. Der echte Schlüssel wird erst erzeugt, wenn F8 entschieden ist (nur auf dem Haupt-PC). Ursprünglicher Plan: Manifest-Format (Version, Kanal, Dateien mit Pfad, Größe, SHA-256), Signatur ECDSA P-256; Werkzeug, das aus einem Bau eine Version macht und signiert. Test: verändertes Manifest oder vertauschte Datei wird abgelehnt.
- [x] **LA2 Grundgerüst:** ✅ 2026-12-15 (bis auf frischen Windows-Benutzer), `kollege/launcher` `469880555`. Fenster Win32 + DX11 + **Dear ImGui v1.93.1** (Nutzer: „Ja, ImGui laden“; unverändert unter `Launcher/third_party/imgui`, Archiv-SHA-256 `ab054563…dfe2af`, je Datei in `SOURCE.md`). Findet Steam selbst (Registry + `libraryfolders.vdf` + `appmanifest_2732960.acf`), prüft 12 Pflicht-`.big`, die Version (Signatur + jede Datei) und die VC++-Laufzeit (Knopf zum Microsoft-Download); „Spielen“ prüft nochmals, startet `versions\<build>\generalszh.exe -setCwd <Steam-Ordner>` und schließt den Launcher. Versionen: `versions/<build>` neben dem Launcher, neu befüllt in `.new`, auf Platte geprüft, umbenannt, dann `current` in einem Schritt umgestellt; ältere Builds und fremde Signaturen abgelehnt (Grundlage für LA3). `ZHLauncher.exe --install <release>` richtet eine lokale Version ein, bis Downloads kommen. Launcher ohne VC-Laufzeit (statisch), 0,7 MB. Geprüft: 122 Tests; Fotos `D:\ZH-Launcher-Test\foto-*.png` (leer / Version ok / veränderte `z.dll` erkannt, Spielen gesperrt); Klick auf Spielen startet das Spiel bis ins Menü, Steam-Ordner unverändert. Der eingebaute öffentliche Schlüssel kommt beim Bauen aus `ZHL_PUBLIC_KEY` (heute Wegwerf-Testschlüssel). Offen: Test auf frischem Windows-Benutzer, Sprachen (F7). Ursprünglicher Plan: Steam-Spiel finden und prüfen, unsere Dateien prüfen, Spiel starten. Test auf einem frischen Windows-Benutzer.
- [~] **LA3 Updates:** ✅ lokal fertig 2026-12-15 (Nutzer: „Ja, LA3 lokal bauen“), `kollege/launcher` `32d1e4ce3`; fehlt nur der echte Server (öffentliches Release-Repo, F2/F5). Ablauf (`Launcher/core/Update.h`): Kanal-Datei `channels/<kanal>` = neueste Build-Nummer → Manifest + Signatur der Version laden und prüfen (Schlüssel, Build passt, Kanal passt, nie zurück) → nur Dateien mit geändertem Inhalt laden, Rest aus der laufenden Version kopieren → jede Datei vor dem Umbenennen per SHA-256 geprüft in `download/<build>/` (Abbruch: nächster Versuch behält fertige Dateien) → `installRelease` schaltet in einem Schritt um; vorige Version bleibt als Rückfall, ältere werden gelöscht; beschädigte Version wird aus demselben Build repariert. Selbst-Update: bringt eine Version einen anderen `ZHLauncher.exe` mit, tauscht sich der Launcher aus und startet neu. Download: WinHTTP, nur HTTPS (TLS 1.2/1.3, kein Umleiten auf HTTP, keine Cookies), HTTP nur an 127.0.0.1 für Tests. Adressen beim Bauen (`ZHL_CHANNEL_URL`, `ZHL_RELEASE_URL`, `ZHL_DEFAULT_CHANNEL`) oder in `launcher.ini`; für GitHub z. B. `https://raw.githubusercontent.com/<konto>/<repo>/main/channels/{channel}` und `https://github.com/<konto>/<repo>/releases/download/build-{build}/`. Geprüft: 192 Tests (u. a. Abbruch mitten im Laden, falsche Datei auf dem Server, fremder Schlüssel, falscher Kanal, nicht vorhandener/älterer Build, Reparatur, Abbrechen); Ende-zu-Ende mit lokalem Server (`werkzeuge\launcher-server.py`, Bilder `D:\ZH-Launcher-Test\la3\foto-*.png`): Erstinstallation Build 1 (9 Dateien), Build 2 langsam geladen und Launcher mittendrin beendet → Build 1 unversehrt, nächster Start lädt nur die geänderte exe (7,1 MB) und schaltet um, Build 3 mit neuem Launcher → Selbst-Update und Neustart, Server aus → Fehlermeldung, Spielen bleibt möglich. Offen: echter Server, Test auf frischem Windows-Benutzer. Ursprünglicher Plan: Laden, prüfen, atomar umschalten, Rückfall, Selbst-Update. Test: Abbruch an jeder Stelle (Netz trennen, Prozess beenden) → alte Version startet weiter.
- [ ] **LA4 Gleiche Version im Spiel:** Prüfsummen-Vergleich im LAN-Beitritt (F6), Version im Spiel sichtbar. Test: zwei PCs mit verschiedener Version kommen nicht zusammen, mit gleicher schon.
- [ ] **LA5 Einstellungen** (nach Etappe 3b, damit die neuen Grafik-Optionen feststehen).
- [ ] **LA6 Verteilung:** Hosting (F5), Quellcode (F2), Signatur (F4); erste Version an 2–3 Tester (Kanal „Test“).
- [ ] **LA7 Mismatch-Hilfe** (Logs/Replays einsammeln).
Danach Netzwerk (eigene Notiz, wenn dran): Radmin/Hamachi optimieren, Online-Lobby, mehr als 8 Spieler.

## Abnahme der ersten Version
- Ein Tester mit frischem Steam-Zero-Hour bekommt mit **einer** heruntergeladenen Datei in unter 5 Minuten ein laufendes Spiel unserer Version.
- Eine neue Version erreicht alle Tester ohne Handarbeit; ein abgebrochenes Update lässt nie ein kaputtes Spiel zurück.
- Zwei Spieler mit verschiedener Version kommen nicht in dasselbe Spiel; mit gleicher Version ein LAN-Spiel über Radmin ohne Mismatch.
- Eine absichtlich veränderte Datei wird vor dem Start erkannt und repariert.
