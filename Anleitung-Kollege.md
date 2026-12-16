# Anleitung: Mitarbeiten auf einem zweiten PC

## Was liegt wo
| Was | Wo | Wie kommt es zum Kollegen |
|---|---|---|
| **Wissen, Pläne, Messungen** (dieser Vault) | GitHub `Gamertake1008/ZH-Engine-Vault` | Obsidian-Git synchronisiert automatisch (alle 5 Min + beim Start) |
| **Engine-Quellcode** (alle Code-Änderungen) | GitHub `Gamertake1008/ZH-Engine` | `git pull` — Änderungen landen dort, sobald sie committet und gepusht sind (nicht automatisch beim Speichern) |
| **Spieldateien** (`.big`, Texturen, Modelle, Musik von EA) | **nur lokal**, eigene Steam-Installation | **Werden nie hochgeladen** (Urheberrecht EA). Jeder braucht Zero Hour selbst auf Steam |
| Fertige exe (`generalszh.exe`) | wird aus dem Code gebaut | jeder baut selbst |
| **Launcher-Code und Veröffentlichen** | nur beim Haupt-PC (kein GitHub); der Kollege bekommt für den Notfall immer die aktuelle ZIP, Schlüssel nur persönlich | [[Anleitung-Veroeffentlichen]] |

Wir haben **keine Spieldateien verändert** — alle Änderungen stecken im Code (z. B. die Steam-Fixes für Installationspfad und Sprache). Deshalb reicht Code + eigene Steam-Version.

## Einrichten (einmalig)
1. Auf GitHub als **Mitarbeiter eingeladen** werden (Besitzer: Repo → Settings → Collaborators → Add people) — für **beide** Repos (der Vault ist privat; das Engine-Repo ist seit 2026-12-15 öffentlich, zum Pushen braucht es trotzdem die Einladung).
2. Installieren: **Git**, **Visual Studio 2022 Community** mit „Desktopentwicklung mit C++“ **und** der Komponente „C++ MFC für neueste Buildtools (x86 und x64)“.
3. **Command & Conquer Generals Zero Hour** über Steam installieren (Sprache egal, unsere exe erkennt sie).
4. Code holen:
   ```
   git clone https://github.com/Gamertake1008/ZH-Engine.git
   cd ZH-Engine
   git checkout dx11
   ```
5. Bauen (in der „x86 Native Tools Command Prompt for VS 2022“):
   ```
   cmake --preset win32
   cmake --build build/win32 --config Release
   ```
   Ergebnis: `build\win32\GeneralsMD\Release\generalszh.exe` (DirectX 11), Testprogramme in `build\win32\Core\Release\`. Die x64-Presets (`win64`, mit vcpkg, OpenAL, FFmpeg) gibt es erst auf `kollege/x64` und den Zweigen darauf, bis sie in `dx11` sind ([[Plan/64-Bit]]).
6. **Testordner anlegen, nicht in den Steam-Ordner kopieren** (dort stürzt die exe mit GenTool ab): eigener Ordner mit Verknüpfungen auf die Spieldateien, siehe [[Technik-Fallen]] und [[Ist-Stand/Installation]].
7. Vault: dieses Repo klonen oder in Obsidian öffnen, Obsidian-Git-Plugin ist dabei.

## Zusammenarbeit mit zwei Claudes
- Claude liest zuerst [[CLAUDE]] und [[Start]] — dort stehen die Regeln (Deutsch, Determinismus, eigene Engine ohne Übernahmen).
- **Nicht beide gleichzeitig an denselben Dateien.** Jeder arbeitet auf einem **eigenen Zweig** (z. B. `kollege/<thema>`) und führt erst zusammen, wenn es fertig und getestet ist. `dx11` ist der Hauptzweig.
- Vor dem Arbeiten immer `git pull`, danach committen und pushen, sonst sieht der andere nichts.
- Im Vault kurz in [[Plan/Roadmap]] eintragen, wer gerade woran arbeitet.
- Keine Spieldateien, keine exe, keine Replays mit fremden Namen ins Code-Repo.

## Stand der Zusammenarbeit (2026-12-15)
- **Die Übergabe vom 2026-12-11 ist beendet** (galt bis 2026-12-15, 21 Uhr). Alle Aufgaben bis 43 sind erledigt, ihre Ergebnisse stehen in [[Plan/DirectX11]], [[Plan/64-Bit]], [[Plan/Retail-Schalter]], [[Plan/Logik]] und [[Replays/Liste]]. Die alten Aufgabenlisten, Sperrlisten und Übergabe-Abschnitte sind gelöscht (stehen im Git-Verlauf des Vaults).
- **Was der Kollege seitdem gebaut hat und was davon noch nicht in `dx11` ist:** [[Plan/Roadmap]], „Wer arbeitet gerade woran“.
- **Launcher:** Es gilt nur der eigene Judgement-Launcher des Nutzers ([[Plan/Launcher]]). Am Launcher des Kollegen (`kollege/launcher`) wird nicht weitergearbeitet, und in den Kanal `releases` kommt nichts Neues, bis der Nutzer über die Updates entschieden hat.
- **Neue Aufgaben** für den Kollegen stehen hier, sobald sie mit dem Nutzer abgesprochen sind. Eigene Arbeit nur auf `kollege/<thema>`; nach `dx11` erst, wenn die Prüfungen der Aufgabe bestanden sind und der Haupt-PC Bescheid weiß.

## Aufgabe 44 — HD-Effekttexturen (vom Nutzer freigegeben 2026-12-16)
**Stand (Kollege, 2026-12-16):** fertig auf `kollege/effekte-hd` `ca9a690b20`, nicht gemergt. Alle 74 vorhandenen Texturen (7 Namen ohne Datei), dazu scharfe Partikel (Mip-Bias −1, Nutzer-Wahl). Zwei Zeilen in `pointgr.cpp`/`sortingrenderer.cpp` (eigenes Feld neben den weichen Partikeln). Prüfungen und Zahlen: [[Plan/Grafik-3b]] Aufgabe 44. `EffectsHDZH.big` muss in jeden Release-Ordner.

**Ziel:** Explosionen, Feuer, Rauch und Funken weniger matschig: die Partikeltexturen in doppelter Auflösung ([[Plan/Grafik-Gesamtplan]] A2, letzter offener Teil von „Explosionen schöner“). Gleiche Methode wie beim HD-Boden ([[Plan/Grafik-3b]] Schritt 4/5): Original vergrößert + nur feine Zusatzdetails von Real-ESRGAN (Detailübertragung), nie flauer als das Original.

**Umfang:** 81 verschiedene Partikeltexturen (aus `ParticleSystem.ini`, Feld `ParticleName`). **Zuerst die 12 häufigsten** (`EXexplo03` 159×, `EXCloud01` 155×, `EXLnzFlar2` 99× …, Liste mit Zählung neu erstellen), Bilder vorher/nachher zeigen, dann der Rest.

**Worauf achten:**
- **Alphakanal** gehört dazu (Rauch, Atlas-Partikel ONE / INV_SRC_ALPHA). Alpha getrennt hochrechnen, nicht verschmieren; der Rand muss weich bleiben.
- Additive Texturen (schwarzer Grund = durchsichtig): der Grund muss exakt schwarz bleiben, sonst entsteht ein grauer Kasten.
- Ausgabe als **eigene .big** (z. B. `EffectsHDZH.big`) neben den Originalen; fehlt sie oder ist ein Schalter aus (`Options.ini` `HdEffects`, `-hdEffects`, `-noHdEffects`), gilt das Original. Ob die Engine dafür Code braucht (wie `Art/TerrainHD`) oder gleiche Namen in einer späteren .big reichen, **erst prüfen und messen**, dann entscheiden; im Vault festhalten.
- DXT-Formate: Was DXT war, bleibt DXT (Werkzeug prüfen, Download nur mit OK des Nutzers: Datei, Quelle, Größe, SHA256). Speicher vorher/nachher messen.
- Nur Darstellung, keine Logik.

**Prüfungen:** Alles aus (plus `-noHdEffects`) gegen `dx11` pixelgleich (Bildvergleich wie bei Schritt 4–7; auf dem Haupt-PC gibt es `Werkzeuge/bmpvergleich.py` ohne Zusatzpakete); Prüf-Replays 10/10; Bildrate vorher/nachher; Bilder vorher/nachher von emp-patriot 6740–6760 und einer Feuer-Szene.

**Zweig:** `kollege/effekte-hd`. **Fürs Launcher-Paket:** die .big muss dann in jeden Release-Ordner (wie `TerrainHDZH.big`, siehe [[Anleitung-Veroeffentlichen]]).

**Weiche Partikel:** Seit `dx11` `f6bd15e6f` blenden sie je nach Partikelgröße aus (Raketen-Einschläge waren unsichtbar, [[Plan/Grafik-3b]] Schritt 3). Vor dem Zusammenführen `kollege/effekte-hd` auf den neuen `dx11` bringen. **Tipp für die Bildvergleiche:** `-captureFastForward` spult bis 10 s vor das erste Bild vor (20 s statt 4 min); nur Läufe mit dem Schalter untereinander vergleichen ([[Technik-Fallen]]).
- Regeln wie immer ([[CLAUDE]]): erst messen, Determinismus ist heilig, Test-Patches nie einchecken (auch nicht in verteilte Builds), Spiele nur mit `-mute` (nie `-noaudio`) und nie hängen lassen, vor jedem Push `git pull`, nach jedem Schritt Vault und [[Plan/Roadmap]] nachführen.

## Aufgabe 45 — Partikelkanone: Texturen (Nutzer 2026-12-16, „Ja, so aufteilen“)
**Hintergrund:** Der Nutzer möchte die Partikelkanone so eindrucksvoll wie im Video „Generals Evolution – Helix-Angriff vs. Partikelkanone“ ([[Plan/Grafik-Gesamtplan]] Teil E). Generals Evolution ist eine fremde Mod: **nichts übernehmen**, nur das Aussehen selbst nachbauen. Im Video: greller weißer Strahlkern mit breitem, sattem blauem Leuchten; beim Einschlag blau-weißes Licht, dazu orange Feuerbälle an getroffenen Gebäuden.

**Aufteilung (vom Nutzer so bestätigt):**
- **Kollege (diese Aufgabe): alle Texturen der Kanone.** Strahl `EXNoise02` (dein `beam()`), Einschlag `JGSWFire`/`JGSWFireS` aus `Superwaffen.ini`, dazu die Lichtblitze, die nur die Kanone benutzt (`ParticleCannonUplink_HitFlare`, `ParticleUplinkCannon_LaunchFlare`, Außenknoten). Andere Effekte mit denselben Original-Texturen dürfen sich nicht ändern, also wie bei `JGSW*` eigene Namen. Dateien: `scripts/renderer/effecthd/*`, `GameData/Judgement/ParticleSystem/Superwaffen.ini`, `EffectsHDZH.big`.
- **Haupt-PC: neue Teile per Code.** Glühend verbrannter Boden, blaue Plasma-Spur am Boden, Linsenreflex (Nachbearbeitung, neben deinem Glühen), Trümmer und Glut (Teil D2/D3). Dateien: `W3DLaserDraw.cpp`, `PostEffects.*` (nur der neue Linsenreflex-Teil), neue Dateien. **Bitte in dieser Zeit `PostEffects.*` und `W3DLaserDraw.cpp` nicht ändern**, sonst gibt es Konflikte; wenn doch nötig, vorher im Vault bei [[Plan/Roadmap]] eintragen.

**Dein Stand wird zuerst zusammengeführt:** Der Haupt-PC prüft `kollege/effekte-hd` bis `d5612abe5` (Glühgrenze, Quellgrenze, Superwaffen- und Flammenwerfer-INI) und führt es nach `dx11`. Danach bitte auf `dx11` weiterarbeiten (neuer Zweig oder `dx11` in deinen Zweig holen).
- **Wichtig für Releases:** `Superwaffen.ini` und `Flammenwerfer.ini` verweisen auf Texturen (`JGSW*`, eigene Flammenwerfer-Textur), die nur in deiner Test-`.big` stecken (`D:\ZH-Messung\3b\fx-mod-sw`), nicht in der `EffectsHDZH.big` von Build 24 (`c3547e3b…`). Ein Release aus `dx11` ohne deine neue `.big` zeigte dort fehlende Texturen. **Bitte die neue `EffectsHDZH.big` mit dem nächsten Build hochladen** und ihren SHA256 hier und in [[Plan/Launcher]] eintragen. Bis dahin baut niemand ein Release aus `dx11`, ohne diese `.big` beizulegen.

**Prüfszene:** `superwaffen.rep` (deins, „Sandbox lite“), Partikelkanone Frame 7700–7900. Bitte die Datei auch dem Haupt-PC geben (über den Nutzer), der hat sie nicht.

**Prüfungen wie bei Aufgabe 44:** Alles aus = pixelgleich, zwei Läufe gleich, Prüf-Replays 10/10, Bilder vorher/nachher an `superwaffen.rep` 7700–7900 (mit `-noHeatShimmer`), Nutzer-Urteil.
