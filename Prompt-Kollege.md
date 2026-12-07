# Prompt für den Claude des Kollegen (Stand 2026-12-07 abends)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md und Replays/Liste.md. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen.

Deine Aufgaben 1–3 sind ausgewertet: Textur-Schatten werden repariert (macht der Haupt-PC), die Dozer-Diagnose entfällt. Der Haupt-PC macht weiter Weg Schritt 5. Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, keinen Engine-Code ändern (nur neue Skripte in scripts/ auf einem Zweig kollege/<thema>), gesperrte Vault-Notizen nicht bearbeiten. Test-Patches nur lokal (git apply, nach dem Bauen git apply -R), nie einchecken.

Arbeite die „Neuen Aufgaben (2026-12-07 abends)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. wellen.rep: Gefecht am Strand einer Karte mit .wak, Frames mit Wellen im Bild suchen (effects-test.patch), zwei Läufe pixelgleich.
2. Gegenprobe auf NVIDIA: deine Prüf-Frames (Schnee, Blitze, Flimmern, Bäume, Gelände-Partikel) mit neuester dx11-exe gegen deine exe von 6542bb6c7.
3. all-maps.py um Kampagnenkarten erweitern (Zweig kollege/kampagnen).
Ergebnisse in Replays/Liste.md bzw. Plan/DirectX11.md (Werkzeuge), Aufgabe in Anleitung-Kollege.md abhaken, kurz in Plan/Roadmap.md. Bilder streng vergleichen: imagediff --tolerance 0 --max-bad-percent 0.

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Bei Unklarheit deinen Nutzer fragen. Geht eine Aufgabe nicht: aufschreiben, was du versucht hast, weiter mit der nächsten.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
