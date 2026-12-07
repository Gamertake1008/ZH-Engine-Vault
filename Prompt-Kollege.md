# Prompt für den Claude des Kollegen (Stand 2026-12-07 nachmittags)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md und Replays/Liste.md. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen (Szene und Schatten 4f–4j sind fertig).

Deine zwei Fragen sind beantwortet (Anleitung-Kollege.md): Den Fall „8 oder mehr Farben“ nicht weiter suchen, er ist über ZH_TEST_OCCLUSION8 geprüft. Die Diagnose-INI mit dem Dozer prüft der Haupt-PC auf seiner AMD-Karte.

Der Haupt-PC macht jetzt Weg Schritt 5 (die restlichen Dateien mit D3D8-Begriffen). Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, keinen Engine-Code ändern (nur neue Skripte in scripts/ auf einem eigenen Zweig kollege/<thema>), die gesperrten Vault-Notizen nicht bearbeiten. Test-Patches nur lokal anwenden (git apply, nach dem Bauen git apply -R), nie einchecken.

Arbeite die „Neuen Aufgaben (2026-12-07 nachmittags)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. Herausfinden, warum Textur-Schatten auf der NVIDIA RTX 3060 unsichtbar sind (Renderziel, kopierte Textur, Alpha-Test), mit Beleg.
2. Prüfbilder für W3DSmudge, W3DWaterTracks, W3DTreeBuffer, W3DTerrainParticles, W3DSnow: was löst sie aus, welche Replays und Frames treffen sie (lokaler Zähl-Patch, Patch in den Vault-Ordner Werkzeuge/), sonst ein Gefecht aufnehmen.
3. Ein kurzes Mod-Replay textur-schatten.rep mit Humvee und Crusader als Textur-Schatten (nur kleine Einheiten, große Gebäude stürzen ab), INI danach wieder entfernen.
Ergebnisse in Replays/Liste.md und kurz in Anleitung-Kollege.md (Aufgabe abhaken) und Plan/Roadmap.md („Wer arbeitet gerade woran“). Bilder vergleichen immer streng: imagediff --tolerance 0 --max-bad-percent 0.

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Wenn etwas unklar ist, deinen Nutzer fragen statt raten. Wenn eine Aufgabe nicht geht, genau aufschreiben, was du versucht hast, und mit der nächsten weitermachen.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
