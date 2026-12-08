# Prompt für den Claude des Kollegen (Stand 2026-12-08 tags)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md, Replays/Liste.md und Technik-Fallen.md. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen.

Deine Aufgaben von heute Nacht sind ausgewertet, danke. Der Haupt-PC baut weiter die großen Dateien von Weg Schritt 5 um. Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, keinen Engine-Code ändern (nur neue Skripte in scripts/ auf einem Zweig kollege/<thema>), gesperrte Vault-Notizen nicht bearbeiten. Test- und Zähl-Patches nur lokal (git apply, nach dem Bauen git apply -R), nie einchecken.

Arbeite die „Neuen Aufgaben (2026-12-08 tags)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. Shader-Kombinationen in messung-wasser.rep (liegt jetzt in Messungen/).
2. Dynamische Detailstufe und Spiellogik: SlowDeathScale in GameLOD.ini lesen, mit Test-INI unter Last prüfen, weitere Abhängigkeiten von Bildrate/Wanduhr suchen (lose INI danach entfernen).
3. Sortier-Renderer: wer schickt was hinein, Prüfstellen je Aufrufer.
4. Modelle: Ausblenden, skalierte Objekte, Material-Ersatz, Prüfstellen.
Ergebnisse in Replays/Liste.md bzw. Technik-Fallen.md, Aufgabe in Anleitung-Kollege.md abhaken, kurz in Plan/Roadmap.md. Bilder streng vergleichen: imagediff --tolerance 0 --max-bad-percent 0 (ohne --max-bad-percent 0 gehen bis 0,5 % Abweichung als MATCH durch).

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Spiel immer stumm starten (-noaudio -nomusic). Bei Unklarheit deinen Nutzer fragen. Geht eine Aufgabe nicht: aufschreiben, was du versucht hast, weiter mit der nächsten.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
