# Arbeitsregeln

## PRIO NUMMER 1 — GANZ WICHTIG
**NIEMALS versuchen, SCHNELL fertig zu werden.** Zeit lassen, nachdenken, logisch denken: Das ist die Grundvoraussetzung.
- **Keine Umwege, keine schnelleren Abkürzungen.** Am Ende soll ein richtig gutes Spiel stehen, kein Kindergarten-Projekt.
- Der Nutzer hat **mehr als genug Zeit**. Aufwand ist nie ein Grund, vom richtigen Weg abzuweichen.
- **Mahnendes Beispiel:** Am 2026-12-05 wurde trotz der Vorgabe „richtiges DirectX 11“ ein D3D8-Dolmetscher (D3D8on11) gebaut, um Zeit zu sparen. Das darf nie wieder passieren.
- Vor jeder Architekturentscheidung fragen: Ist das eine Abkürzung gegenüber dem, was der Nutzer will? Wenn ja, nicht machen.

- Antworten und Notizen **auf Deutsch**.
- **Dieser Vault ist die Wahrheit.** Neue Erkenntnisse kommen hierher, nicht nur in den Chat. **Überholtes wird gelöscht, nicht stehen gelassen** (der Git-Verlauf bewahrt es). Die Notizen beschreiben den aktuellen Stand, keine Tagebücher. Verworfene Wege bekommen nur eine Zeile in [[Entscheidungen]], damit sie nicht wieder aufgegriffen werden.
- **Erst messen, dann optimieren.** Keine Optimierung ohne Vorher-/Nachher-Zahlen (FPS, Frametime, Ladezeit, Logik-Tick-Dauer) mit derselben Testkarte bzw. demselben Replay.
- **Determinismus ist heilig.** Alles, was die Spiellogik berührt, muss Replays bitgleich abspielen. Rendering-Änderungen dürfen das nie beeinflussen.
- **Original nie überschreiben.** Eigene exe daneben legen; `generals.ctr`/`modded.exe`/`Game.dat` vorher sichern.
- **Eigene Engine:** Von TheSuperHackers wird nichts Neues mehr übernommen, weder per Merge noch abgeschrieben. Ihr Code bis zum Stand 2026-12-04 ist unsere Basis, alles danach bauen wir selbst ([[Entscheidungen]]).
- Code liegt im Engine-Repo (`C:\Users\tanki\Desktop\ZH-Engine`, siehe [[Start]]), hier nur Wissen.
