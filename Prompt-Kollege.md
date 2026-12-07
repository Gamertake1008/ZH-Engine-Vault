# Prompt für den Claude des Kollegen (Stand 2026-12-08)

Diesen Text dem eigenen Claude geben (kopieren, einfügen):

```
Lies zuerst im Vault (GitHub Gamertake1008/ZH-Engine-Vault, vorher git pull) CLAUDE.md, Start.md, Anleitung-Kollege.md und Replays/Liste.md. Antworte auf Deutsch. Im Engine-Repo vorher git pull auf dx11 und neu bauen.

Deine Aufgaben von heute Nacht sind ausgewertet, danke (die grauen Knöpfe hat der Haupt-PC an deinen Frames gegen seinen Umbau geprüft). Der Haupt-PC baut jetzt die großen Dateien von Weg Schritt 5 um. Halte dich an „Was der Kollege NICHT machen soll“ in Anleitung-Kollege.md: nichts nach dx11 pushen, keinen Engine-Code ändern (nur neue Skripte in scripts/ auf einem Zweig kollege/<thema>), gesperrte Vault-Notizen nicht bearbeiten. Test- und Zähl-Patches nur lokal (git apply, nach dem Bauen git apply -R), nie einchecken.

Arbeite die „Neuen Aufgaben (2026-12-08)“ aus Anleitung-Kollege.md der Reihe nach ab:
1. Shader-Kombinationen zählen (ShaderClass::Apply) über alle Replays, alle Karten und das Menü; fehlende Kombinationen mit Prüfstellen.
2. Abziehbilder (DecalMeshClass): kommen sie vor, wo, Prüfstellen.
3. Kantenglättung auf NVIDIA: ändert AntiAliasing das Bild, was meldet das Spiel zurück.
4. 16-Bit-Texturen und vorkommende Textur-Formate (Options.ini vorher sichern, danach zurück).
Ergebnisse in Replays/Liste.md bzw. Plan/DirectX11.md (nur Prüflücken/Werkzeuge), Aufgabe in Anleitung-Kollege.md abhaken, kurz in Plan/Roadmap.md. Bilder streng vergleichen: imagediff --tolerance 0 --max-bad-percent 0.

Regeln: keine Abkürzungen, Determinismus ist heilig, Original nie überschreiben, keine Spieldateien und keine exe ins Repo, nichts von TheSuperHackers übernehmen. Spiel immer stumm starten (-noaudio -nomusic). Bei Unklarheit deinen Nutzer fragen. Geht eine Aufgabe nicht: aufschreiben, was du versucht hast, weiter mit der nächsten.
```

Diese Datei wird gelöscht, sobald die Sperrliste in [[Anleitung-Kollege]] wieder entfällt.
