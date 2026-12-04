# Anleitung: Vault auf deinem PC einrichten

Einmalig ca. 10 Minuten. Danach synchronisiert sich alles von selbst.

## 1. Einladung annehmen
- Du bekommst eine E-Mail von GitHub („invited you to collaborate on ZH-Engine-Vault“) → **Accept invitation**.
- Alternativ: https://github.com/Gamertake1008/ZH-Engine-Vault/invitations öffnen und annehmen.
- Noch kein GitHub-Konto? Auf https://github.com/signup kostenlos anlegen und den Namen weitergeben.

## 2. Programme installieren (kostenlos)
1. **Git:** https://git-scm.com/download/win → Installer starten → überall **Weiter** klicken (Standard passt).
2. **GitHub Desktop:** https://desktop.github.com → installieren → mit deinem GitHub-Konto anmelden.
3. **Obsidian:** https://obsidian.md → installieren.

## 3. Vault herunterladen (einmalig)
1. In **GitHub Desktop**: **File → Clone repository**.
2. Reiter **GitHub.com** → **Gamertake1008/ZH-Engine-Vault** auswählen.
3. Bei **Local path** einen Ort wählen, z. B. `C:\Users\<DEIN NAME>\Desktop\ZH-Engine-Vault`.
4. **Clone** klicken. Fertig — GitHub Desktop brauchst du danach nicht mehr.

## 4. In Obsidian öffnen
1. Obsidian starten → **„Ordner als Vault öffnen“** → den Ordner aus Schritt 3 wählen.
2. Fragt Obsidian, ob du dem Autor vertraust → **„Vertrauen und Plugins aktivieren“** (das Git-Plugin ist schon mitgeliefert und eingestellt).
3. Falls nicht gefragt: **Einstellungen (Zahnrad unten links) → Community-Plugins → Eingeschränkten Modus ausschalten** → bei **Git** den Schalter einschalten.

## 5. Prüfen
- **Strg + P** → „**Git: Open source control view**“ → rechts steht **main** ohne Fehler = alles verbunden.
- Fängt mit **Start.md** an.

## Im Alltag
- Einfach Obsidian öffnen und schreiben. Beim Start werden neue Änderungen geholt, alle 5 Minuten wird gespeichert und hochgeladen.
- Sofort hochladen/holen: **Strg + P → „Git: Commit-and-sync“**.
- Nicht gleichzeitig dieselbe Notiz bearbeiten — sonst kann ein Konflikt entstehen (beide Fassungen bleiben dann in der Datei stehen und müssen von Hand zusammengeführt werden).
