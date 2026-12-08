# Prompt für den Claude des Kollegen (Stand 2026-12-08 nachmittags)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md, Replays/Liste.md, Technik-Fallen.md, Offene-Fragen.md und in Plan/DirectX11.md den Abschnitt „Werkzeuge“. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen; die Basis-exe neu bauen aus 0e728c77d + Werkzeuge/capture.patch (heute erneuert) + Werkzeuge/sky.patch.

Deine Aufgaben von heute tags sind ausgewertet, danke. Der Haupt-PC hat inzwischen die Aufnahmen uhrfrei gemacht (dx11 cabbb7d60, auch deine Ladebildschirm-Ursache) und shader.cpp fertig (15171412f). Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, keinen Engine-Code ändern (nur neue Skripte in scripts/ auf einem Zweig kollege/<thema>), gesperrte Vault-Notizen nicht bearbeiten. Test- und Zähl-Patches nur lokal (git apply, nach dem Bauen git apply -R), nie einchecken. Optionsdateien vorher sichern, danach per Hash prüfen.

Arbeite die „Neuen Aufgaben (2026-12-08 nachmittags)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. Gegenprobe auf NVIDIA mit multi-check.ps1 (alle Prüf-Replays, 12 gleichzeitig; dazu dieselbe exe gegen sich selbst).
2. Kampagnenkarten (all-maps.py --campaign) zweimal, einmal unter Last: sind jetzt alle Bilder gleich?
3. Seltenes Flackern, das auch das Original hat (lights-out 300, messung1 1800): mit Werkzeuge/flacker-zaehlen.ps1 zählen, Ursache eingrenzen.
4. Statische Detailstufe beim Laden: läuft messung1.rep mit anderer Detailstufe oder ohne Bäume anders ab?
5. Mehrspielerkarten nach geskripteten Kamerafahrten mit „Kamerabewegung fertig“ durchsuchen.
Ergebnisse dort eintragen, wo es bei den Aufgaben steht, Aufgabe in Anleitung-Kollege.md abhaken, kurz in Plan/Roadmap.md. Bilder streng vergleichen: imagediff --tolerance 0 --max-bad-percent 0.

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Spiel immer stumm starten mit `-mute` (nie `-noaudio`, das verändert die Spiellogik, siehe Technik-Fallen). Bei Unklarheit deinen Nutzer fragen. Geht eine Aufgabe nicht: aufschreiben, was du versucht hast, weiter mit der nächsten.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
