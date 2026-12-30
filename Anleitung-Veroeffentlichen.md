# Anleitung: Eine neue Version im Launcher veröffentlichen

Für beide (Haupt-PC und Kollege). Ziel: Wer auch immer hochlädt, alle Spieler und wir beide haben danach **dieselbe** Version, und keiner löscht aus Versehen, was der andere hochgeladen hat.

**Wie es funktioniert, in einem Satz:** Der Befehl `release` holt zuerst den aktuellen Stand vom Server, nimmt die nächste freie Versionsnummer, signiert die Dateien und lädt erst hoch, wenn in der Zwischenzeit niemand anderes etwas veröffentlicht hat.

Server: https://judgement.orbit-launcher.workers.dev (Download-Seite und Updates). Technik: [[Plan/Launcher]].

## Einmal einrichten

### 1. Programme
- Git, **Node.js 20 oder neuer**, **Rust** (rustup), Visual Studio 2022 mit C++ (für die Engine ohnehin da).
- Prüfen im Terminal: `node --version`, `cargo --version`.

### 2. Die drei Schlüssel
Der Haupt-PC gibt sie **persönlich** weiter (USB-Stick oder verschlüsselt), **nie** über Git, GitHub, einen Discord-Kanal oder ein Ticket. Ablegen in `C:\Users\<dein Name>\judgement-schluessel\`:

| Datei | Wofür |
|---|---|
| `release.key` | signiert Spielversionen; **wer ihn hat, kann allen Spielern Updates schicken** |
| `client.secret` | Zugang zum Server (Abgleich vor dem Hochladen); wird in den Launcher eingebaut |
| `game.secret` | wird in die Spiel-exe eingebaut (Launcher-Sperre) |

### 3. Zugang zu Cloudflare
- Der Besitzer des Cloudflare-Kontos (Haupt-PC) legt ein **API-Token** an: Cloudflare-Dashboard → Profil → *API Tokens* → *Create Token* → Vorlage **„Edit Cloudflare Workers“** → bei *Account Resources* nur dieses Konto → erstellen. Das Token persönlich weitergeben wie die Schlüssel.
- Beim Kollegen einmal im Terminal (PowerShell), danach ein **neues** Terminal öffnen:
  ```
  setx CLOUDFLARE_API_TOKEN "<das Token>"
  ```
- Das Konto steht schon in `server/wrangler.jsonc` (`account_id`), mehr braucht es nicht.
- Zurückziehen geht jederzeit im Dashboard (Token löschen).

### 4. Launcher-Code holen und vorbereiten
Der Launcher-Code hat kein GitHub (Nutzer 2026-12-16: „als ZIP“). Der Haupt-PC schickt `judgement-launcher-<commit>.zip` (ohne Schlüssel, die stehen nicht darin). Entpacken, zum Beispiel nach `C:\Users\<dein Name>\Desktop\`, dann:
```
cd judgement-launcher
npm ci
npm run build
```
Ändert der Haupt-PC etwas am Launcher-Code oder an `publish.mjs`, kommt eine neue ZIP: den alten Ordner löschen und die neue entpacken. Der Ordner `server/site` darf mit weg, der Abgleich holt alles neu. **Am Launcher-Code ändert nur der Haupt-PC etwas**, sonst laufen zwei Stände auseinander.
`npm run build` baut die Oberfläche; ohne sie lässt sich das Signier-Werkzeug nicht übersetzen. Den Ordner `server/site/v1` und `server/site/download` füllt später der Abgleich, die stehen nicht im Repo.

## Jedes Mal: eine neue Spielversion veröffentlichen

### 1. Die Spiel-exe **mit Launcher-Sperre** bauen (x64)
Im Engine-Ordner (`ZH-Engine`), in der „x64 Native Tools Command Prompt for VS 2022“:
```
set VCPKG_ROOT=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\vcpkg
cmake --preset win64 -DRTS_LAUNCHER_SECRET_FILE=C:\Users\<dein Name>\judgement-schluessel\game.secret
cmake --build build\win64 --config Release --target z_generals
```
Die Meldung `-- generalszh starts only through the Judgement launcher` muss beim cmake-Schritt kommen. Eine exe ohne Sperre lehnt `release` ab. Vorher wie immer: `git pull`, und nur veröffentlichen, was committet und gepusht ist (die Versionsnummer nennt den Commit).

### 2. Veröffentlichen
**Eigene Spieldaten:** Vorher `JudgementDaten.big` bauen: `python -I GameData/Judgement/judgement_big.py <Spielordner> build/win64/GeneralsMD/Release/JudgementDaten.big` ([[Plan/Judgement-Daten]]). Jede `.big` im Release-Ordner geht mit. **Seit Build 102 sind es 42, alle Pflicht:** die 37 von Build 100 plus `OberflaecheHDZH.big` und `OberflaecheHD2ZH.big` bis `OberflaecheHD5ZH.big`; exe und `JudgementDaten.big` müssen `haupt/grafik-live` enthalten (darin steckt `haupt/mercer`). **Seit Build 100 sind es 37, alle Pflicht:** die 35 von Build 96 plus `GenesisZH.big` und `GenesisZH2.big`; exe und `JudgementDaten.big` müssen `haupt/mercer` enthalten. **Seit Build 96 35:** die 32 von Build 84 plus `SuperwaffenZH.big`, `SuperwaffenZH2.big` und `SuperwaffenZH3.big`. **Seit Build 84 32:** die 26 von Build 78 plus `MercerZH.big` und `MercerZH2.big` bis `MercerZH6.big`; exe und `JudgementDaten.big` müssen `haupt/mercer` enthalten (ältere exe können Mercers Modelle nicht laden). **`JudgementDaten.big` braucht beide Sprachen:** Am Haupt-PC fehlt `GermanZH.big`, dort die deutsche `generals.csf` aus der laufenden Version nehmen und die Texte aus `GameData/Judgement/Texte` darüberlegen (`Werkzeuge/deutsche-texte.py`); vorher prüfen, dass `data\german\generals.csf` drin ist. Dateien über 130 MB teilen. **Seit Build 72 sind es zwölf, alle Pflicht:** die neun von Build 70 plus `GlaPanzerZH.big`, `GlaBautenZH.big` und `GlaBauten2ZH.big`; `JudgementDaten.big` und exe müssen den Zweig `kollege/gla-bauten` enthalten. **Seit Build 70 neun:** die sieben von Build 68 plus `GlaLuftwaffeZH.big` und `GlaInfanterieZH.big`; `JudgementDaten.big` und exe müssen den Zweig `kollege/gla-infanterie` enthalten, sonst fehlen die GLA-Einheiten. **Seit Build 68 sieben:** die vier folgenden plus `ModelleHD2ZH.big`, `ModelleHD3ZH.big`, `ModelleHD4ZH.big` (HD-Modelltexturen vierfach, in Teile um 130 MB geteilt, weil der Launcher abgebrochene Dateien nicht fortsetzt). Liegen fertig in Build 68/69. **Vorher seit Build 38 vier:** `JudgementDaten.big`, `TerrainHDZH.big` (HD-Boden), `EffectsHDZH.big` (HD-Effekte), `ModelleHDZH.big` (HD-Modelltexturen, Liste `scripts/renderer/effecthd/modelle.txt`; seit Build 40 mit `.tga` für Hausfarben-Texturen, braucht eine exe ab `950a8fad6`). Wer eine davon nicht selbst hat: nach `node publish.mjs sync` liegt sie unter `server/site/v1/builds/<Build>/` mit dem SHA256 als Namen (große in Teilen `.p0`…), Prüfsumme gegen `manifest.txt` vergleichen. Der Launcher (ab 0.0.3) startet das Spiel dann mit `-mod <Versionsordner>`, und das Spiel lädt sie zusätzlich zu den Originalen. Hat die laufende Version eine `.big`, die jetzt im Release-Ordner fehlt, bricht `release` ab, damit sie nicht aus Versehen verschwindet.
**Achtung seit `dx11` `4097e9cd6` (2026-12-16):** `GameData/Judgement/ParticleSystem/Superwaffen.ini` und `Flammenwerfer.ini` verweisen auf eigene Texturen (`JGSW*`, Flammenwerfer), die **nicht** in der `EffectsHDZH.big` von Build 24 (`c3547e3b…`) stecken, sondern nur in der neuen `.big` des Kollegen (Aufgabe 45 in [[Anleitung-Kollege]]). Ein Release aus `dx11` braucht diese neue `EffectsHDZH.big`, sonst fehlen bei Atomrakete, Scud-Sturm, Partikelkanone und Flammenwerfer die Texturen. Vor dem Hochladen prüfen: jede `ParticleName` aus `GameData/Judgement` muss in einer der `.big` oder den Originalen liegen.

Im Ordner `judgement-launcher\server`:
```
node publish.mjs release C:\…\ZH-Engine\build\win64\GeneralsMD\Release beide 0.1.3-<commit>
```
- **`beide`** = gleiche Dateien in „stable“ und „test“ (der Normalfall). Nur `test` = zum gemeinsamen Ausprobieren, bevor es alle bekommen.
- **Version:** `0.1.<laufend>-<die ersten 9 Zeichen des Engine-Commits>`, zum Beispiel `0.1.3-8e1b2eb82` (`git rev-parse --short=9 HEAD`).
- Erst ausprobieren, ohne hochzuladen: davor `set JUDGEMENT_DRY_RUN=1` (PowerShell: `$env:JUDGEMENT_DRY_RUN=1`), danach `node publish.mjs sync`, damit der Ordner wieder dem Server entspricht.

Der Befehl macht:
1. Stand vom Server holen (Kanäle, ihre Versionen, aktueller Launcher).
2. Nächste freie Nummer nehmen und signieren: `generalszh.exe`, `OpenAL32.dll`, `avcodec-62.dll`, `avformat-62.dll`, `avutil-60.dll`, `swscale-9.dll`, `z.dll` und der Launcher von der Download-Seite.
3. Prüfen, dass inzwischen niemand anderes veröffentlicht hat. Sonst bricht er ab, ohne etwas hochzuladen: einfach noch einmal starten.
4. Hochladen.

### 3. Prüfen
- Ein paar Sekunden warten (Cloudflare verteilt kurz).
- Launcher starten → Settings → „Jetzt nach Updates suchen“ → „UPDATE · BUILD <Nummer>“ muss erscheinen.
- Dem anderen Bescheid geben und in [[Plan/Roadmap]] unter „Verteilt“ eintragen (Build-Nummern, Commit).

## Einen neuen Launcher veröffentlichen
Selten. Reihenfolge einhalten, sonst holt der Abgleich den alten Launcher zurück:
1. Version in `src-tauri/tauri.conf.json` und `src-tauri/Cargo.toml` erhöhen, committen.
2. `npx tauri build` (im Ordner `judgement-launcher`).
3. Im Ordner `server`: `node publish.mjs sync`, dann `node publish.mjs launcher ..\src-tauri\target\release\judgement-launcher.exe <version>`, dann `node publish.mjs deploy`. Jetzt liegt er auf der Download-Seite.
4. Danach eine Spielversion mit `release` veröffentlichen (auch die gleiche exe wie zuletzt). Erst dann tauschen sich die installierten Launcher selbst aus.

## Wichtig
- **Nie `node publish.mjs deploy` ohne vorheriges `sync`.** `deploy` ersetzt auf dem Server **alles** durch den eigenen Ordner. `release` macht den Abgleich selbst.
- Nicht gleichzeitig veröffentlichen. Falls doch: Schritt 3 von `release` merkt es und lädt nichts hoch.
- Schlüssel und Token nie in Git, nie in Screenshots, nie in den Chat.
- Eine Version kann nicht „zurückgenommen“ werden (die Nummern gehen nur vorwärts). Bei einem Fehler: die alte, gute exe neu mit `release` veröffentlichen, sie bekommt dann eine neue Nummer.
