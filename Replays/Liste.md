# Replays für die Prüflücken

Aufgenommen mit der selbst gebauten `generalszh.exe` vom Zweig `dx11` (Commit steht je Zeile dabei). Jedes Replay ist mit derselben exe bis zum Ende abgelaufen, ohne Meldung über eine Abweichung (`generalszh.exe -headless -replay <name>.rep`, Exitcode 0). Wozu: [[Plan/DirectX11]], „Bekannte Prüflücken“. Zum Abspielen die Datei in den Replay-Ordner der Nutzerdaten kopieren (`-replay` sucht nur dort).

| Datei | Karte | exe (Commit) | Länge (Frames) | Was zu sehen ist |
|---|---|---|---|---|
| `lights-out.rep` | Lights Out | `bddba6f8` | 6.400 (3:33) | Fallender Schnee (`map.ini`), Nacht, Schnee-Modelle; 1 Spieler gegen 3 KI (leicht) |
| `bitter-winter.rep` | Bitter Winter | `bddba6f8` | 2.103 (1:10) | Fallender Schnee bei Tag, Schnee-Modelle; 1 gegen 1 KI (schwer) |
| `winding-river.rep` | Winding River | `bddba6f8` | 2.584 (1:26) | Flüsse, Regen über die Schnee-Punkt-Sprites; 1 gegen 1 KI (schwer) |
| `tournament-city.rep` | Tournament City | `bddba6f8` | 18.042 (10:01) | Nacht, Flüsse, 1 Spieler gegen 5 KI (schwer, verschiedene Fraktionen, jeder gegen jeden) |

Was zu sehen ist, folgt aus den Kartendaten und den Spieleinstellungen im Replay-Kopf; angesehen wurden die Replays noch nicht. Welche Frames sich für Bildvergleiche eignen, zeigt erst ein Durchlauf mit `-captureFrames`.

## Noch offen
- Bitter Winter, Winding River und Lights Out sind kürzer als die gewünschten 5–10 Minuten; reicht das nicht für die Bildvergleiche, länger neu aufnehmen.
- Wasser-Gitter: nur auf Generals-Kampagnenkarten (CHI03, GLA01, USA06), siehe [[Plan/DirectX11]].
