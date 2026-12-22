# GLA-Gebäude (Kollege)

Stand 2026-12-22. Wunsch des Nutzers: Der Stil von Flugplatz und Panzerschmiede soll für alle GLA-Gebäude gelten, und jeder General soll seine Gebäude aufrüsten können. Zweig `kollege/gla-bauten` (auf `kollege/forschung` aufgesetzt), verteilt als Build 72/73.

## Was drin ist

- Neun Gebäude (Kommandozentrale, Kaserne, Waffenhändler, Palast, Lager, Schwarzmarkt, Scud-Sturm, Stinger-Stellung, Tunnel) in je vier Fassungen: GLA, Toxin, Stealth, Demolition. Dazu die Attrappen. Jeweils mit Schäden, Einsturz, Schnee und Nachtlichtern.
- Neue Knopfbilder. Attrappen zeigen dasselbe Bild, aber blasser und mit Warnstreifen. Der Scud-Sturm behält sein altes Bild.
- Leben, Maße, Ausgänge und Preise der Gebäude sind unverändert. Die Raketen und Hebebühnen des Scud-Sturms sind die des Originals.

## Aufrüstung je Gebäude (500 $)

| Fraktion | Aufrüstung | Wirkung |
|---|---|---|
| GLA | Flickwerk | 8 Leben je Sekunde, sobald 4 Sekunden kein Treffer kam. Stinger-Stellung und Tunnel behalten ihr Tarnnetz. |
| Toxin | Giftschutz | Bei Treffern tritt Giftnebel aus; ein Ranger stirbt nach etwa 12 Sekunden Dauerbeschuss aus der Nähe. |
| Stealth | Tarnnetz | Wie im Original, jetzt auch an Flugplatz und Panzerschmiede und mit sichtbarem Netz. Stellung und Tunnel sind von Haus aus getarnt. |
| Demolition | Sprengladung | Beim Zerstören trifft die Explosion nahe Feinde, eigene Gebäude nicht. |

- Bei Kaserne (GLA) und Waffenhändler (GLA, Toxin, Demolition) war die Leiste voll. Der Knopf steht dort bis zum Kauf auf dem Platz des Sammelpunkts; danach ist der Sammelpunkt-Knopf wieder da.
- Die KI kauft diese Aufrüstungen nicht.

## Technik

- Modelle: `scripts/models/gla_bauten/` (`python aus.py <Ziel.big>`), Paket `GlaBautenZH.big` (242 MB, 901 Dateien). Daten: `GameData/Judgement/gla_bauten.py`. Keine Engine-Änderung.
- Die Aufrüstung setzt `USER_2`, die Panzerung `GARRISONED` (Palast `USER_1`); beide sind eigene Modelle über dem Gebäude.
- Nebenbei behoben: Die Nachtlampen an Flugplatz und Schmiede leuchteten am Tag, sobald Schnee lag oder das Gebäude beschädigt war (steckt in Build 70/71).

## Geprüft

Im versteckten Fenster: alle 44 Gebäude ohne und mit Aufrüstung, beschädigt, zerstört, bei Nacht und Schnee, Bauen und Verkaufen, Scud-Start, Produktion, Speichern und Laden. KI-Partie zweimal: 181 Prüfsummen gleich.

**Offen:** Test durch den Nutzer, Mehrspieler, Balance. Verteilt in zwei Teilen (`GlaBautenZH.big`, `GlaBauten2ZH.big`), weil der Launcher abgebrochene Dateien nicht fortsetzt.
