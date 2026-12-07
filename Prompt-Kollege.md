# Prompt für den Claude des Kollegen (Stand 2026-12-07)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md und Replays/Liste.md. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen: deine drei Skripte (all-maps.py, texture-mappers.py, screen-filter-scripts.py) sind jetzt in dx11 übernommen, die kollege/-Zweige brauchst du nicht mehr.

Der Haupt-PC baut weiter am DirectX-11-Umbau (Weg 4h–4j, Szene und Schatten). Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, die gesperrten Dateien nicht ändern, die gesperrten Vault-Notizen nicht bearbeiten. Test-Patches aus dem Vault-Ordner Werkzeuge/ nur lokal anwenden (git apply, nach dem Bauen git apply -R), nie einchecken – das gilt auch für gesperrte Dateien wie W3DScene.cpp.

Arbeite die „Neuen Aufgaben (2026-12-07)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. Umrisse hinter Gebäuden zählen (occlusion-test.patch, ZH_TEST_OCCLUSION_LOG) für alle Replays aus Replays/Liste.md; wenn nie „8 oder mehr Farben“ vorkommt, ein passendes Gefecht aufnehmen.
2. Textur-Schatten (SHADOW_PROJECTION) als Mod testen: lose INI im eigenen Testordner, Replay aufnehmen, wiederholbar prüfen, INI danach wieder entfernen.
3. Skript-Blenden (Blitze auf Eastern Everglades oder Rocky Rampage) als wiederholbares Replay.
Ergebnisse in Replays/Liste.md und kurz in Anleitung-Kollege.md (Aufgabe abhaken) und Plan/Roadmap.md („Wer arbeitet gerade woran“). Bilder vergleichen immer streng: imagediff --tolerance 0 --max-bad-percent 0.

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Wenn etwas unklar ist, deinen Nutzer fragen statt raten. Wenn eine Aufgabe nicht geht (z. B. das Spiel lädt die Mod-INI nicht), genau aufschreiben, was du versucht hast, und mit der nächsten weitermachen.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
