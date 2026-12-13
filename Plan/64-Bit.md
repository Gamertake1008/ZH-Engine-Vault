# 64-Bit-Umbau (Wunsch Nutzer 2026-12-04: „das Wichtigste“)

## Was dagegen steht (alles 32-Bit-only)
| Teil | Heute | 64-Bit-Ersatz |
|---|---|---|
| Grafik | **DirectX 8** — Windows hat **keine** 64-Bit-d3d8.dll | **DirectX 11** (entschieden, läuft: [[Plan/DirectX11]]) |
| Audio | **Miles Sound System** (`mss32.dll`, fertige 32-Bit-DLL) | **OpenAL Soft** (Nutzer 2026-12-08) |
| Videos | **Bink** (`binkw32.dll`) | FFmpeg |
| Code | Zeiger in `int` gespeichert, Inline-Assembler, x87-Gleitkomma | durchsuchen und korrigieren |
| Build | CMake erlaubt nur 32 Bit (`cmake/mingw.cmake` bricht bei 64 Bit ab) | Presets für x64 |

## Wer schon daran arbeitet
- **GeneralsX** (Fork, plattformübergreifend, SDL3 + DXVK + OpenAL, 64 Bit): Linux/macOS laufen laut README, **64-Bit-Windows noch unfertig**. https://github.com/fbraz3/generalsX
- Wiki-Seite bei TheSuperHackers zu einem MSVC-2022-x64-Build (jmarshall2323).
- TheSuperHackers selbst: kein offizielles 64-Bit (Stand Recherche 2026-12-04).

## Folgen
- **Determinismus:** 64-Bit nutzt SSE statt x87 → Rechenergebnisse ändern sich minimal → alte Replays laufen auseinander, Mischen von 32-/64-Bit-Spielern = Mismatch. Für uns okay (alle bekommen dieselbe exe), aber **Messbasis-Replays müssen nach dem Umbau neu aufgenommen werden**.
- **Gewinn:** mehr als 4 GB Speicher (keine Speicher-Abstürze in Riesen-Schlachten, Platz für HD-Texturen/Effekte), moderne Bibliotheken. Reine Geschwindigkeit: eher wenig — das Langsamwerden kommt von der Wegfindung.

## Reihenfolge
1. Messen: erledigt (Basis `messung1`, [[Ist-Stand/Messungen]]).
2. Grafik auf DirectX 11 (läuft, braucht man für 64 Bit zwingend).
   - Danach zuerst die sichtbaren Grafik-Verbesserungen (Etappe 3b in [[Plan/Roadmap]], vorgezogen vom Nutzer am 2026-12-08), dann erst 64 Bit.
3. Audio + Video ersetzen. **Macht der Kollege auf `kollege/x64`** (Nutzer 2026-12-08, [[Entscheidungen]]), parallel zu DirectX 11, Aufgaben in [[Anleitung-Kollege]].
   - **Erst Ton, dann Videos:** Der FFmpeg-Videospieler im Code (`Core/GameEngineDevice/Source/VideoDevice/FFmpeg`, Build-Schalter `RTS_BUILD_OPTION_FFMPEG`, aus) gibt seinen Ton über ein `OpenALAudioDevice` aus, und das gibt es bei uns nicht. Ohne neues Tongerät also auch kein FFmpeg-Video.
   - **Der Ton ist logik-nah:** Kartenskript-Sounds ziehen beim Auswählen der Variante den Logik-Zufall (`AudioEventRTS::generateFilename`, [[Technik-Fallen]]), und mehrere Logik-Module fragen `isCurrentlyPlaying` ab (Geschützturm, Jet, Dauerfeuer, Zug, Raketenstellung; nur um ihren eigenen Sound neu zu starten). Der logik-nahe Teil steht in `GameAudio.cpp`/`AudioEventRTS.cpp` und bleibt unverändert; ersetzt wird nur das Gerät (`MilesAudioManager`).
4. Code 64-Bit-fest machen, x64-Build (Vorbereitung auch beim Kollegen; bauen und starten erst nach DirectX 11).
   - **Harte Abhängigkeit (Haupt-PC, 2026-12-08, `dx11` `f7ab5c44f`):** `d3d8`/`d3dx8` gibt es nur in 32 Bit.
     - Sie brauchen zum einen der DX8-Renderer, die eigene Bibliothek `z_ww3d2_dx8`.
     - Zum anderen die Bezier-Flugbahn: `BezierSegment`, `BezFwdIterator` und `DumbProjectileBehavior` nutzen D3DX und sind Spiellogik.
     - **Ein x64-Spiel geht darum nur als DX11-exe (`generalszh-dx11.exe`, ab Weg Schritt 6d) und erst nach Weg Schritt 9**, wenn die Bezier-Rechnung eigene Mathe hat ([[Plan/DirectX11]]; erledigt 2026-12-11, Engine `823bf63ae`).
     - Nicht umgehen: kein Stub, nichts weglassen. Die Bezier-Rechnung ist Logik und muss bitgenau bleiben.
     - Bis dahin bauen und prüfen wir Ton, Video und Code in der 32-Bit-exe.
5. Prüfen, was GeneralsX schon gelöst hat, bevor wir es selbst bauen.

## Bestandsaufnahme (Kollege, 2026-12-08, `dx11` `aecb86c3a`, Zweig `kollege/x64` angelegt)
Nur gelesen, nichts geändert. Zeilen gelten für `aecb86c3a`. `MAM` = `Core/GameEngineDevice/Source/MilesAudioDevice/MilesAudioManager.cpp`, `GA` = `Core/GameEngine/Source/Common/Audio/GameAudio.cpp`.

### Ton: was das neue Gerät können muss
- **Ersetzt wird nur `MilesAudioManager`.** `AudioManager` (`GA`), `AudioEventRTS`, `GameSounds.cpp` und die Logik-Aufrufer bleiben, wie sie sind. Das neue Gerät muss alle Funktionen überschreiben, die `MilesAudioManager` heute überschreibt (Wiedergabe, Stopp, Pause, Lautstärke, Position, Abfragen wie `isCurrentlyPlaying`, Dateilänge, Anbieter-Liste, `notifyOfAudioCompletion`).
- **Kanäle:** Die Zahl kommt aus `AudioSettings` (`SampleCount2D`, `SampleCount3D`, `StreamCount`). Ströme (Musik, Sprache) sind nicht begrenzt. Die GameLOD-Werte 6/24/2 werden nirgends gelesen.
- **Wenn alle Kanäle belegt sind:** `canPlayNow` (`GameSounds.cpp:157-271`), `killLowestPrioritySoundImmediately` (`MAM:2108`), `doesViolateLimit`. Das neue Gerät muss **genau so viele Kanäle** melden und dieselbe Verdrängung haben. Sonst hört man andere Sounds. Die Logik ändert sich dadurch nicht, die Bilder schon (der Menü-Fall von `e66a8a4bd`).
- **Bink hält dauerhaft einen 2D-Kanal** (`BinkVideoPlayer.cpp:314-323`), auch unter `-mute`. Ein Ersatz muss diesen Kanal genauso abziehen, solange das Gerät Bink spielt.
- **Lautstärke-Kette:** `getEffectiveVolume` (`MAM:2660-2725`) = Ereignis × Skript-Lautstärke × System-Lautstärke. `-mute` setzt nur die System-Lautstärken auf 0 (`GA:244-252`). Sounds werden trotzdem ausgewählt und „gespielt“, damit der Logik-Zufall gleich gezogen wird.
- **`-noaudio` ist kein Vorbild:** Es verlässt `addAudioEvent` vor `generateFilename` und bricht Replays.
- **Aussortieren leiser Sounds:** `MinSampleVolume` in `GA:472-477` und `MAM:2343-2376`.
  - Auffällig in `MAM:2354`: `volForConsideration /= (m_sound3DVolume > 0.0f ? m_soundVolume : 1.0f);` prüft die 3D-Lautstärke, teilt aber durch die 2D-Lautstärke.
  - Das sieht nach einem Fehler aus dem Original aus. **Im Ersatz genau so übernehmen**, sonst werden andere Sounds aussortiert. Erst danach als eigenen Punkt prüfen.
- **Formate:**
  - Samples: WAV PCM und IMA-ADPCM. 3D-Samples müssen Mono sein.
  - Ströme: WAV und MP3 über `AIL_open_stream`.
  - Der Ersatz braucht also einen IMA-ADPCM- und einen MP3-Dekoder.
- **Wo die Logik vom Ton abhängt (das ist das Gefährliche):**
  1. `ScriptEngine.cpp:7301/7336` `getAudioLengthMS` → `getFileLengthMS`. Skripte warten so lange, wie eine Sprachdatei dauert. **Der Ersatz muss auf die Millisekunde dieselbe Länge liefern wie Miles**, auch gerundet wie Miles. Prüfbar: alle Werte aus der Miles-exe mitschreiben (Zähl-Patch) und mit dem Ersatz vergleichen.
  2. `ScriptConditions.cpp:2704` `hasMusicTrackCompleted`: Ein Skript fragt, ob ein Musikstück zu Ende ist. Das hängt an der Abspielzeit, die mit Ton über die Wanduhr läuft.
     - Unter `-mute` und in Replays ist es nur deterministisch, wenn das Gerät „fertig“ wie heute meldet.
     - Nachsehen, ob eine der 11 Prüf-Karten das benutzt.
  3. Logik-Sounds (`ScriptActions.cpp:349/366/2803/2817`) ziehen in `AudioEventRTS.cpp:343/391/409` `GameLogicRandomValueUnchanged`. Das liegt vor dem Gerät, bleibt also gleich, solange die frühen Ausstiege in `addAudioEvent` (`isOn`, `DisallowSpeech`) gleich bleiben.
  4. `isCurrentlyPlaying` wird abgefragt von `TurretAI`, `FiringTracker`, `JetAIUpdate`, `RailroadGuideAIUpdate`, `MissileLauncherBuildingUpdate`, `SpectreGunshipUpdate` und `TensileFormationUpdate`. Diese Module starten damit nur ihren eigenen Sound neu, eine Logik-Entscheidung hängt nicht daran. Trotzdem gilt: Das Ergebnis muss dasselbe wie heute sein, sonst ziehen die neu gestarteten Sounds den Zufall anders.

### Videos: was FFmpeg braucht
- Der FFmpeg-Spieler (`Core/GameEngineDevice/Source/VideoDevice/FFmpeg`) braucht `OpenALAudioManager::getALFormat` und `OpenALAudioStream` (`reset`, `play`, `update`, `bufferData`). **Beides gibt es bei uns nicht.**
- Die Schalter sind uneinheitlich: `RTS_HAS_OPENAL` und `RTS_USE_OPENAL`.
- Der Spieler hat noch Lücken:
  - `setVolume` ist leer.
  - Es gibt keinen `-mute`-Weg.
  - Die Zeit kommt von der Wanduhr.
  - Den Miles-Kanal hält er trotzdem.
- Gewählt wird er in `W3DGameClient.h:114-117` unter `RTS_HAS_FFMPEG`.
- CMake: `RTS_BUILD_OPTION_FFMPEG` (vcpkg, aus). Miles und Bink werden immer gelinkt. Einen OpenAL-Schalter gibt es nicht.
- **Wo Videos laufen:** Intro, Ladebildschirm Kampagne, Ladebildschirm Generals-Herausforderung, Skript-Vollbild- und Radarfilme, Einheiten-Bild (Cameo), Abschlussfilm nach dem Sieg. Kein Menü-Video.

### Was 64 Bit sonst noch bricht (gezählt in `aecb86c3a`)
- **Zeiger in 32 Bit:**
  - Viele Zeiger-Umwandlungen hat `2bdb1bee4e` schon behoben.
  - Übrig: `simpleplayer.cpp:472-473` (`(DWORD)WaveProc`, `(DWORD)this`); Miles-Griffe als `UnsignedInt` (`GameAudio.h:71` `AudioHandle`, `notifyOfAudioCompletion` `MAM:3034-3046`); `thread.h:94` (`unsigned long`-Griff); Adressen als `DWORD` in StackDump, Except und Debug.
  - `debug_except.cpp:198`: `DLGPROC` gibt `BOOL` zurück.
  - `GetWindowLong` sonst nur in Werkzeugen.
- **Inline-Assembler** (MSVC x64 kann keinen): 86 Stellen mit `__asm`/`_asm`.
  - Fürs Spiel wichtig: `debug_debug.cpp:311/439/716`, `debug_stack.cpp:368`, `Except.cpp:1029`, `StackDump.cpp:73/333`, die nackten Funktionen in profile.
  - In `BaseFunctions.h` gibt es für jede asm-Variante schon eine C++-Variante (`std::bit_cast`).
  - Dazu 175 Stellen mit x86-`CONTEXT`/DbgHelp (Eip/Esp/Ebp) in Absturzbericht und Stapel-Ausgabe.
- **Gleitkomma:**
  - `setFPMode` (`GameLogic.cpp:200-220`, 17 Aufrufstellen in Core/GeneralsMD) stellt x87 auf 24 Bit Genauigkeit und Runden zum Nächsten. **Unter x64 wirkt `_MCW_PC` nicht.** Die Rundung bleibt, die Genauigkeit fällt weg.
  - Das trifft nur Rechnungen, die heute auf x87 laufen. MSVC rechnet auf x86 sonst schon mit SSE2.
  - `fast_float_floor`/`fast_float_ceil` in `BaseFunctions.h:84-105` verlassen sich ausdrücklich auf Runden zum Nächsten. „Retail Zero Hour depends on these results.“
  - sin, cos und Co. kommen aus **GameMath** (`cmake/gamemath.cmake`, `USE_DETERMINISTIC_MATH`), nicht aus der Laufzeitbibliothek. Das ist gut für 64 Bit.
  - **Erst eine laufende x64-exe zeigt, ob die Prüf-Replays gleich bleiben.** Wenn nicht, gilt der Punkt „Messbasis neu aufnehmen“ oben.
- **Spielstände:** `RadiusDecal` enthält Zeiger und wird per `xferUser` roh geschrieben, aber nur für alte Spielstände (`SpectreGunshipUpdate.cpp:889-893`, `version < 2`).
  - Neue Spielstände betrifft das nicht. Alte 32-Bit-Spielstände dieser Version wären unter 64 Bit kaputt.
- **Grafik-Dateikopf:** `LegacyDDSURFACEDESC2` (`Generals/…/WW3D2/ddsfile.h:141`, das GeneralsMD-`ddsfile.cpp:129` benutzt ihn auch) hat ein `void* Surface`. Er wird mit `sizeof` aus der DDS-Datei gelesen. Unter 64 Bit wird er 4 Byte größer, und jede DDS-Textur wird falsch gelesen. Vor dem ersten x64-Build durch ein 32-Bit-Feld ersetzen.
- **Nur-32-Bit-Bibliotheken:**
  - d3d8/d3dx8 (`cmake/dx8.cmake`, nur bei `SIZEOF_VOID_P == 4`, `CMakeLists.txt:54`). Die Spiellogik braucht `d3dx8math` seit Engine `823bf63ae` nicht mehr.
  - Miles `mss32` und Bink `binkw32`: Ihre Lader sind unter `_WIN64` abgeschaltet.
- **Build:**
  - Es gibt kein x64-Preset.
  - `cmake/mingw.cmake:7-11` bricht bei 64 Bit mit `FATAL_ERROR` ab.
  - Warnung C4244 (Verlust bei Umwandlung) ist überall aus (`BasePragmas.h:79`). Für die Suche nach 64-Bit-Kürzungen einmal mit C4244 und C4267 bauen und zählen.

## Tonbibliothek: **OpenAL Soft** (entschieden vom Nutzer, 2026-12-08 spät)
- Gewählt: OpenAL Soft für die Ausgabe, `dr_wav` und `dr_mp3` zum Entpacken. miniaudio ist damit raus.
- Vorschlag und Vergleich (Kollege, 2026-12-08):
| | OpenAL Soft | miniaudio |
|---|---|---|
| Was es ist | Ausgabe mit 3D-Ton (Position, Abstand, Doppler). Dekoder sind nicht dabei. | Eine Kopf-Datei: Ausgabe, Mischer, 3D-Ton (einfacher) und Dekoder (WAV mit IMA-ADPCM, MP3, FLAC) |
| Passt zum Code | **Der FFmpeg-Videospieler ist schon gegen `OpenALAudioManager`/`OpenALAudioStream` geschrieben.** GeneralsX nutzt OpenAL, dort kann man abschauen. | Für die Videos müsste der Tonteil des FFmpeg-Spielers umgeschrieben werden. |
| Dekoder | brauchen wir extra: `dr_wav`/`dr_mp3` (gleicher Autor wie miniaudio) oder FFmpeg (kommt für Videos ohnehin) | eingebaut |
| Lizenz, Einbau | LGPL. Als DLL beilegen, über vcpkg. | Gemeinfrei/MIT-0. Eine Datei, kein DLL. |
| 64 Bit | ja | ja |

- **Empfehlung: OpenAL Soft, Dekoder `dr_wav` und `dr_mp3`.**
  - Der Video-Weg ist schon dafür gebaut. Mit miniaudio bauen wir den FFmpeg-Tonteil um.
  - GeneralsX hat denselben Weg genommen.
  - Kanäle sind bei OpenAL einzelne Quellen. Die feste Kanalzahl von Miles (2D, 3D, Ströme) lässt sich damit genau nachbauen.
  - miniaudio wäre die einfachere Bibliothek, aber der Umbau am Video wiegt das auf.
- **Unabhängig von der Wahl, als erstes:**
  1. Einen Zähl-Patch schreiben, der unter Miles alle `getFileLengthMS`-Werte der 11 Prüf-Replays mitschreibt. Der Ersatz muss dieselben Werte liefern.
  2. Nachsehen, welche Prüf-Karten `hasMusicTrackCompleted` benutzen.
  3. Danach den Ersatz hinter einem Build-Schalter bauen. Miles bleibt Standard, bis Stummtest (kein Mismatch) und Vergleich 78/78 mit dem neuen Gerät stimmen.

## Ton und Logik: gemessen (Kollege, 2026-12-08 spät, `dx11` `aecb86c3a`)
**Wie gemessen:**
- Zähl-Patch, nur lokal: `D:\ZH-Messung\werkzeuge\audiolen-apply.py` und `audiodump-apply.py`, Diff in `audiolen-dump-test.patch`.
- Mit `ZH_TEST_AUDIOLEN` wird jeder Aufruf von `getFileLengthMS` mitgeschrieben, jede erste Abfrage „Sprache/Ton fertig?“ (Länge → Logik-Frames) und jede Auswertung von `MUSIC_TRACK_HAS_COMPLETED`.
- Mit `ZH_TEST_AUDIODUMP` wird beim Laden für jede Datei jedes Ton-Ereignisses die Miles-Länge geschrieben.
- Alle 11 Prüf-Replays liefen bis zum Ende mit `-mute`, zweimal.

**1. Tonlängen (`getFileLengthMS`):**
- **In keinem der 11 Prüf-Replays fragt die Logik eine Tonlänge ab** (0 Aufrufe).
- Die Bedingungen, die das tun, stehen nur in Kampagnen- und Herausforderungskarten:
  - `HAS_FINISHED_SPEECH`: 18 Karten, z. B. `MD_USA01`, `MD_USA04`, `MD_CHI03`, `GC_AirGeneral`.
  - `HAS_FINISHED_AUDIO`: 3 Karten (`GC_Stealth`, `MD_USA01`, `MD_USA01_CINE`).
  - Gesucht in den Symboltabellen aller 150 Karten- und Skriptdateien.
- Die Kampagne zeichnet keine Replays auf. Ein falscher Wert bricht also kein Replay, er verschiebt aber den Missionsablauf: Ein Skript wartet einen Frame zu kurz oder zu lang.
- **Referenzliste:** [[Messungen/miles-laengen-2026-12-08.txt]], alle 6.510 Dateien aus den Ton-Ereignissen mit der Miles-Länge in ms. Zwei Läufe sind gleich.
  - Typen: 5.291 Effekt-, 2.569 Strom- (Sprache) und 69 Musik-Einträge. 6.450 WAV, 57 MP3, 4.760 Dateien in der deutschen Fassung.
  - 118 Einträge haben die Länge 0, die Datei fehlt (z. B. `Silence`, `NoFilename`, einige Sprüche).
  - Länge von 26 ms bis 256 s, Median 1,7 s.
- **Wie genau der Ersatz sein muss:** Die Logik rechnet `Frames = (ganzzahlig) ms / 33,33`. **491 Dateien liegen weniger als 1 ms neben einer Frame-Grenze.** Dort ändert schon 1 ms Abweichung den Frame.
  - Darum: Die OpenAL-Seite muss die Länge genau so rechnen wie Miles, nämlich als Gesamtlänge des Stroms in ganzen ms (`AIL_stream_ms_position`).
  - **Abnahme:** Die neue exe schreibt dieselbe Liste, und sie muss Zeile für Zeile gleich sein.

**2. Musik (`MUSIC_TRACK_HAS_COMPLETED`): fragt die Wanduhr ab, ist aber für Replays harmlos.**
- **Jedes Gefecht fragt in jedem Logik-Frame 29 Musikstücke ab** (`Game_USA_01` …), über `MultiplayerScripts.scb` und `SkirmishScripts.scb` (`Data\Scripts`, lose Dateien). Im Anschluss kommt `MUSIC_SET_TRACK`, so läuft die Musik-Rotation im Gefecht.
- Miles beantwortet das mit der Schleifenzahl des laufenden Musik-Stroms (`AIL_stream_loop_count`), also nach Abspielzeit.
  - Gemessen: In `tournament-city` wird die Abfrage bei Frame 6172 und 12170 wahr, im zweiten Lauf bei **6179 und 12168**. In `acht-farben-2` bei 6194/12160 und **6194/12173**.
  - **Das Ergebnis hängt also an der Wanduhr, auch unter `-mute`.** Trotzdem laufen beide Replays ohne Mismatch zu Ende.
- Warum das nicht bricht:
  - `doMusicTrackChange` erzeugt kein Logik-Ton-Ereignis (`setIsLogicalAudio` fehlt), zieht also nur den Ton-Zufall.
  - `setCurrentTrackName` geht nicht in die Prüfsumme ein: `ScriptEngine::crc` ist leer, der Name steht nur im Spielstand.
  - Fürs Gefecht heißt das: Jeder Rechner wechselt die Musik zu seiner eigenen Zeit, ohne Folgen für die Logik.
- **Für OpenAL:** `hasMusicTrackCompleted` muss „Stück ist mindestens n-mal durchgelaufen“ liefern, sonst bleibt die Musik-Rotation stehen. Für die Logik ist es egal.
  - Die 16 Kampagnenkarten (`MD_*`) und 6 Herausforderungen (`GC_*`) mit derselben Bedingung warten vermutlich darauf, dass ein Musikstück zu Ende ist. Ohne eine richtige Antwort käme die Mission dort nicht weiter.

## OpenAL-Tongerät gebaut (Kollege, 2026-12-08 spät, `kollege/x64` `53743447b5` + Bink-Ton `40b6ba8d20`, auf `dx11` `f7ab5c44f`)
**Stand: fertig und geprüft, hinter dem Schalter `RTS_BUILD_OPTION_OPENAL` (aus). Miles bleibt Standard.** Bitte Diff durchsehen und nach `dx11` übernehmen.

**Aufbau:**
- `OpenALAudioManager` ist eine Kopie von `MilesAudioManager`. Die Spielseite ist unverändert: Prioritäten, Grenzen, Schleifen, Lautstärken, Datei-Cache.
  - So startet das Spiel dieselben Töne zur selben Zeit und zieht denselben Logik-Zufall.
  - `GameAudio.cpp` und `AudioEventRTS.cpp` sind nicht angefasst.
- Darunter liegt `OpenALMiles.h/.cpp`: die rund 70 Miles-Funktionen, die der Manager braucht, nachgebaut auf OpenAL Soft. Entpackt wird mit `dr_wav`/`dr_mp3`.
- Alles liegt im Namensraum `OpenALDevice`, deshalb gibt es keinen Namenskonflikt mit Miles.
- Gewählt wird das Gerät in `Win32GameEngine.h` unter `RTS_HAS_OPENAL`, auch die Dummy-Fassung für headless.
- CMake: Die Datei `cmake/openal.cmake` lädt OpenAL Soft 1.24.3 und `dr_libs` mit festem Commit `dfbebc36`. Beide Downloads sind mit `URL_HASH SHA256` festgenagelt.
  - `OpenAL32.dll` (LGPL) entsteht neben der exe und muss mit ins Spielverzeichnis.
- Bauen: eigener Ordner, `cmake --preset win32 -B build\win32-openal -DRTS_BUILD_OPTION_OPENAL=ON` (Skript `D:\ZH-Messung\werkzeuge\build-openal.cmd`).

**Miles-Eigenheiten, die bewusst nachgebaut sind:**
- **Länge** (`AIL_stream_ms_position`):
  - WAV: Bytes des data-Blocks (wie angegeben, höchstens bis Dateiende) × 1000 / `nAvgBytesPerSec`.
  - MP3: Dateigröße (mit ID3) × 8000 / Bitrate des ersten gültigen Layer-III-Rahmens.
  - Beides wird auf ganze ms gerundet, bei genau ,5 zur geraden Zahl.
- **Schleifenzahl der Ströme** zählt je gehörtem Durchlauf eins herunter. Davon hängt `hasMusicTrackCompleted` ab.
- `AIL_set_sample_file` setzt die Abspielrate auf die der Datei zurück. Dadurch geht die 2D-Tonhöhen-Verschiebung verloren, wie bei Miles.
- **Kein Abstandsabfall:** Das Spiel übergibt min/max vertauscht und blendet selbst aus. In OpenAL ist das Abstandsmodell darum `AL_NONE`, wirksam ist nur die Richtung.
  - Miles rechnet linkshändig, deshalb wird z umgedreht.
- Stoppen bedeutet Pausieren, ohne Ende-Rückruf. Die Rückrufe kommen aus einem Arbeits-Thread, wie bei Miles.
- Lässt sich kein Tongerät öffnen, sind alle Längen 0, wie bei Miles.

**Unterschiede zu Miles:**
- **Bink-Videos bekommen ein eigenes DirectSound-Objekt** (`AIL_get_DirectSound_info`, Commit `40b6ba8d20`). Windows mischt es mit OpenAL. Der Videospieler bleibt unverändert.
  - Wichtig, weil die Briefings in Zero Hour fast alle Bink-Filme sind (Ladebildschirm und Intro). Nur das USA-Training hat eine eigene Sprachdatei (`BriefingVoice`).
  - Beim ersten Probehören waren die Briefings stumm, mit dem Fix gibt es wieder Ton.
  - Fällt mit den FFmpeg-Videos weg.
  - Nachgeprüft: Stummtest ohne Mismatch, 78/78.
- Kein Dolby-Surround-Anbieter. OpenAL Soft nimmt die Lautsprecher-Einstellung von Windows selbst.
- Der Mono-Delay-Filter fehlt. Das Spiel setzt seinen Anteil ohnehin auf 0, zu hören war er also nie.
- Verdeckte Töne bekommen einen EFX-Tiefpass mit `GAINHF = 1 − Verdeckung`. Das ist eine Näherung, Miles' genaue Kurve ist unbekannt.
- WAV-Dateien, die mehr Daten angeben, als sie enthalten, werden im Speicher auf die Dateilänge gekürzt (`OAL_WAV_info_of_file`). Es wird also nie über das Ende gelesen.
- 64 Bit: Die Rückrufe übergeben den Griff als Zeiger (`notifyOfCompletedHandle`), nicht mehr als `UnsignedInt`.

**Geprüft (alles mit `-mute`, wo nicht anders gesagt):**
- **Längen:** Die Zähl-exe (`audiolen-openal-apply.py`, `audiodump-openal-apply.py`, nur lokal) schreibt eine `dump.txt`, die **byte-gleich mit der von Miles** ist.
  - Das sind alle 6.510 Dateien, 0 Abweichungen gegen [[Messungen/miles-laengen-2026-12-08.txt]].
- **Stummtest** (`mute-test.ps1`, 9 Replays): kein Mismatch, alle stumm (0).
  - Das Kontrollspiel ohne `-mute` war hörbar (0,53). OpenAL gibt also wirklich Ton aus.
- **multi-check, 11 Replays:** base `0812t` gegen OpenAL-exe **78/78, 0 Pixel**.
- **Musik-Rotation** `tournament-city` bis Frame 13500: 2 Treffer, `Game_USA_01` bei 6219 und `Game_USA_02` bei 12207. Unter Miles waren es 6172/12170 bzw. 6179/12168.
  - Das hängt an der Wanduhr, siehe oben.
- **Gegenprobe:** Der normale Miles-Bau (Schalter aus) baut und hängt nicht an OpenAL.
- **Nach dem Rebase auf `dx11` `f7ab5c44f`:** keine Konflikte. Beide Bauten gehen durch, `d3d8-readers.py` meldet für beide OK.

**Offen:**
- **Probehören:** Der Nutzer hat am 2026-12-08 alles bestätigt (Menü, Einheiten, Ansagen, links/rechts, Entfernung, Musikwechsel, Lautstärkeregler), nur die Briefings waren stumm. Mit Commit `40b6ba8d20` hat der Nutzer sie nachgehört: **passt alles** (2026-12-08). Das Probehören ist damit abgeschlossen.
- **FFmpeg-Videos:** erledigt, siehe unten.
- **x64-Build.**


## FFmpeg-Videos gebaut (Kollege, 2026-12-08/09 nachts, `kollege/x64` `f90bd5f856` + Zeit `3af7fd3eb2`, auf `dx11` `ef7aeacaa`)

- **Schalter:** `RTS_BUILD_OPTION_FFMPEG` (zusammen mit `RTS_BUILD_OPTION_OPENAL`). Ohne den Schalter bleibt alles bei Bink.
  - Gebaut mit dem Preset `win32-vcpkg` (Triplet `x86-windows`, das vcpkg aus Visual Studio). Bauordner `build/win32-vcpkg-openal`, Skript `D:/ZH-Messung/werkzeuge/build-ffmpeg.cmd`.
- **Schlankes FFmpeg 8.1.2:** Overlay-Port `cmake/vcpkg-ports/ffmpeg`. Er baut nur den Bink-Demuxer, Bink-Video, Bink-Ton (`binkaudio_rdft`, `binkaudio_dct`), swscale und swresample.
  - Ausgeschaltet: alle Encoder, Netzwerk und Hardware-Beschleunigung.
  - Festgenagelt durch die `builtin-baseline`.
  - DLLs neben der exe: `avcodec-62` (294 KB), `avformat-62`, `avutil-60`, `swscale-9`, `z.dll` und `OpenAL32.dll`.
- **Ton:** Der Videoton läuft über `OpenALAudioStream`, eine Streaming-Quelle auf dem OpenAL-Gerät. Das Format ist 32-Bit-Float (`AL_EXT_float32`).
  - Läuft die Quelle leer, startet sie neu. Ohne das war jedes Video nach etwa 0,8 s stumm.
  - `getHandleForBink` belegt weiter das 2D-Sample. Die Sample-Zählung ist also gleich wie mit Bink.
- **Zeit (Aufgabe A1, `3af7fd3eb2`):**
  - Die Bildzeit war auf 33 ms abgerundet (1000/30). Im Ladebildschirm wartet die Schleife nur auf das Video, deshalb lief das Bild dort 1 % zu schnell. Nach der 64-s-Einleitung USA 1 war das Bild 0,7 s vor dem Ton, und die letzten Worte fehlten (vom Nutzer gehört).
  - Im Intro (`Display::update`) bremst die Bildrate des Spiels. Dort war nur der Ton gleichbleibend 70 ms vor dem Bild.
  - Jetzt ist jedes Bild auf die Mikrosekunde genau fällig, auf einer stetigen Uhr (`steady_clock`).
  - `frameIndex()` zählt wie Bink ab 0. Ab 1 gezählt hörten die Aufrufer ein Bild zu früh auf, und das erste Bild wartete eine Bildzeit.
  - Die Bildzahl kommt aus dem Container (Bink-Kopf), nicht mehr aus Dauer mal Bildrate.
- **Gemessen** mit lokalem Zähl-Patch (`D:/ZH-Messung/werkzeuge/videozeit.patch`: Zeit je gezeigtem Bild, bei FFmpeg dazu die Ton-Uhr aus `AL_SEC_OFFSET`):

  | Einleitung USA 1 (1919 Bilder) | gezeigt | Dauer | Ton gegen Bild |
  |---|---|---|---|
  | Bink | 1918 | 63,90 s | (Bink regelt selbst) |
  | FFmpeg vorher | 1917 | 63,23 s | Bild 0,7 s voraus, Ende abgeschnitten |
  | FFmpeg jetzt | 1918 | 63,90 s | −3 bis +7 ms |

  Das Intro (Logo 96, Sizzle 2088 Bilder) zeigt jetzt alle Bilder, mit Ton gegen Bild unter 1 ms.
- **Alle 41 Videos** (Messprogramm `D:/ZH-Messung/werkzeuge/bink-laenge`, dekodiert jede Datei mit demselben schlanken FFmpeg): Alle öffnen und dekodieren ohne Fehler, die Bildzahl ist überall gleich der im Bink-Kopf. Der Ton ist 0 bis 39 ms länger als das Bild (Rest im letzten Tonblock).
  - Zero Hour hat 41 Videos: EA-Logo und Sizzle (je zwei Größen, 3,2 s und 69,6 s), 15 Missions-Einleitungen (36,6 bis 64,0 s), 20 Generäle-Bilder der Generals-Herausforderung (13 Bilder, ohne Ton), `GC_Background` (6 s, mit Ton) und `VS_small` (2,4 s, ohne Ton). Radar- und Skriptvideos gibt es in Zero Hour nicht (`Video.ini`).
  - Ton: 44,1 kHz Stereo, nur das EA-Logo hat 48 kHz.
- **Geprüft** (`3af7fd3eb2`):
  - `d3d8-readers.py` OK (Miles, OpenAL, FFmpeg).
  - Alle 11 Prüf-Replays stumm ohne Mismatch; die Kontrolle ohne `-mute` ist hörbar.
  - Streng 78/78 gegen die Basis-exe.
  - Intro mit `-mute` ganz stumm (lautester Wert 0, ohne `-mute` 0,37; Skript `D:/ZH-Messung/werkzeuge/video-stumm.ps1`).
  - Nutzer: Intro und Einleitung USA 1 mit Bild und Ton bis zum letzten Wort (2026-12-09).
  - Offen: Generals-Herausforderung im Spiel ansehen (mit Aufgabe A2).
- **Hauptmenü wiederholbar (Aufgabe A2, 2026-12-09):** `generalszh-ffmpeg.exe` (`3af7fd3eb2`) gegen `generalszh-ef7aeaca.exe` (Bink, `dx11` `ef7aeacaa`). Je exe 10 Starts nacheinander, nie zwei Spiele gleichzeitig, `-mute -win 1280×720`. Streng verglichen (0 Pixel) gegen den ersten FFmpeg-Lauf. Skript `D:/ZH-Messung/werkzeuge/menue-10.ps1`.

  | Fall | FFmpeg | Bink |
  |---|---|---|
  | `-nologo`, Bild 900 | 10/10 gleich | 10/10 gleich, **und gleich wie FFmpeg** |
  | mit Intro, Bild 3000 | 13 Starts (10 + 3 Nachläufe), 12 Bilder: Bild A 10×, Bild B 2× | Bild A 4×, Bild B 6× |

  - **Mit Intro gibt es bei beiden exes dieselben zwei Bilder** A und B (98.471 Pixel anders, nur im Menü-Hintergrund: Rauch und Partikel um den Hubschrauber, Ausschnitt x 0–806, y 0–548). Das Video selbst ist bei Bild 3000 vorbei. FFmpeg zeichnet also nichts anders als Bink, und der Bink-Kanal bleibt belegt wie vorher (Fall von `e66a8a4bd` kommt nicht vor).
  - Vermutete Ursache für A/B (nicht weiter gemessen): Das Intro läuft nach echter Zeit, `-captureFrames` zählt gezeichnete Bilder. Je nach Lauf läuft der Menü-Hintergrund bis Bild 3000 deshalb leicht verschoben. Für strenge Bildvergleiche im Menü also immer `-nologo`.
  - Ein FFmpeg-Lauf mit Intro (Lauf 9) hat kein Bild geschrieben, ohne Zeitüberschreitung und ohne Absturzbericht. Die drei Nachläufe waren wieder in Ordnung (Exitcode 0, 181 s). Ursache unbekannt; nicht wiederholt aufgetreten.

## x64-Preset und erster x64-Bau (Kollege, 2026-12-09, Aufgabe A6, `kollege/x64` `1c592227bc`)
- **Presets** `win64`, `win64-profile`, `win64-debug` (Konfiguration, Bau, Ablauf) neben `win32`, an `win32` nichts geändert.
  - Sie erben von `default-vcpkg` mit Triplet `x64-windows` und schalten OpenAL und FFmpeg ein: Miles, Bink und D3D8 gibt es nicht in 64 Bit.
  - Bauordner `build/win64`, Skript `D:/ZH-Messung/werkzeuge/build-win64.cmd` (`konfig`, `alles`, `ziele …`, mit `-k 0`).
- **Konfigurieren geht durch** (vcpkg baut FFmpeg 8.1.2 für x64 mit dem schlanken Overlay-Port, OpenAL Soft kommt wie bei 32 Bit über FetchContent).
- **Bau mit `-k 0`:** 1607 von 1636 Schritten, 54 Objektdateien scheitern, kein Linkschritt wird erreicht. 208 Compiler-Fehler (ohne Doppelte), Auswertung mit `D:/ZH-Messung/werkzeuge/win64-fehler.py`:

  | Ordner | Datei | Fehler | Was |
  |---|---|---|---|
  | GeneralsMD/…/Common/System | `StackDump.cpp` | 94 | `__asm` (Rücksprungadresse), x86-`CONTEXT` (`Eip`, `Esp`, `Ebp`), DbgHelp mit 32-Bit-Typen |
  | Core/…/WWVegas/WWLib | `Except.cpp` | 51 | x86-`CONTEXT`, `SymGetSymFromAddr` (32 Bit), `__asm` |
  | Core/…/debug | `debug_except.cpp` | 25 | x86-`CONTEXT` (`Eip`, `Eax` …) |
  | Core/…/debug | `debug_debug.cpp`, `debug_stack.cpp` | 8 + 8 | `__asm`, x86-Register |
  | Core/GameEngine/Include | `BezierSegment.h` | 1 | `d3dx8math.h` fehlt: **Logik, Weg Schritt 9** |
  | Grafik (nur aufgeschrieben) | `dx8wrapper.h`, `dx8caps.h`, `formconv.h` | 4 | `d3d8.h` fehlt: DX8-Renderer |
  | Werkzeuge (nur aufgeschrieben) | W3DView, WorldBuilder, GUIEdit, SurfaceOpsTest, MaterialTest, D3DXMathTest | 16 | `GWL_WNDPROC`, `DLGPROC`/`BOOL`, MFC `UINT_PTR`, `d3d8.h` |

  Außerhalb von Grafik und Logik scheitert also **nur der Absturzbericht mit Stapel-Ausgabe** (5 Dateien). Alles andere übersetzt.
- **Warnungen, die für 64 Bit zählen** (ohne Doppelte; Auswertung `D:/ZH-Messung/werkzeuge/win64-warnungen.py`, Liste je Stelle mit Code als zweitem Argument):
  - **C4311/C4302 Zeiger gekürzt: 23.** WWAudio 6 (Miles-Griffe), `debug_debug.cpp` 4, WWLib 3 (`Except.cpp` 2, `registry.cpp:82` `HKEY` zu `int`), `MilesAudioManager.cpp:3034-3046` 3 (Miles-Griffe als `UnsignedInt`), `StackDump.cpp` 2, `BinkVideoPlayer.cpp:331` 1, W3DView 4.
  - **C4312 Zahl wird Zeiger: 159.** WWAudio 72, GameClient 26, WWLib 21, `debug_stack.cpp` 11, GameLogic 6 (nur aufschreiben), GameSpy 6, GameNetwork 5, Miles 3, Werkzeuge 6, MapUtil 1, LANAPICallbacks 1.
  - **C4267 `size_t` wird kleiner: 519**, davon WW3D2 74, WorldBuilder 69, GameLogic 58, WWLib 42, Common/System 37.
  - C4244 ist im ganzen Code aus (`BasePragmas.h`). Die eigentlichen Korrekturen folgen in Aufgabe A8.
- **Daraus für CMake:** Unter x64 werden `MilesAudioDevice` und `Bink` noch übersetzt (deshalb ihre Warnungen). Für x64 müssen sie ganz wegfallen, OpenAL und FFmpeg sind dort Pflicht. Das gehört zu Aufgabe A7.

## Drittbibliotheken für x64 (Kollege, 2026-12-09, Aufgabe A7)
Gezählt aus `cmake/*.cmake`, `Dependencies/`, `dumpbin /dependents` der exe und allen `LoadLibrary`-Aufrufen außerhalb von Grafik und Werkzeugen.

| Bibliothek | heute (32 Bit) | x64-Quelle | Lizenz | DLL nötig? |
|---|---|---|---|---|
| Miles `mss32.dll` + `MSS/*.m3d/.asi` | Laufzeit-DLL, Lader `MilesLoader` | **entfällt**, ersetzt durch OpenAL Soft | – | – |
| Bink `binkw32.dll` | Laufzeit-DLL, Lader `BinkLoader` | **entfällt**, ersetzt durch FFmpeg | – | – |
| D3D8 / D3DX8 (`min-dx8-sdk`: `d3d8.lib`, `d3dx8.lib`) | statisch, nur 32 Bit | **entfällt**, ersetzt durch DirectX 11; D3DX-Mathe der Bezier-Bahn durch eigene Mathe (Weg Schritt 9) | – | – |
| OpenAL Soft 1.24.3 | FetchContent (SHA256), eigener Bau | gleiche Quelle, baut für x64 mit (gerade gesehen) | LGPL-2.1 | ja, `OpenAL32.dll` (LGPL: als DLL ausliefern) |
| dr_wav / dr_mp3 (dr_libs `dfbebc36`) | FetchContent, nur Kopfdateien | gleiche Quelle | Public Domain oder MIT-0 | nein |
| FFmpeg 8.1.2 (nur Bink-Demuxer und -Decoder, swscale, swresample) | vcpkg, Overlay-Port | vcpkg `x64-windows`, gleicher Port (gebaut) | LGPL-2.1 (ohne `gpl`/`nonfree`) | ja, `avcodec-62`, `avformat-62`, `avutil-60`, `swscale-9`, `swresample-6`, `z.dll` |
| zlib 1.1.4 (`TheSuperHackers/zlib-1.1.4`) | FetchContent, statisch | gleiche Quelle, C | zlib | nein |
| LZH-Light 1.0 | FetchContent, statisch | gleiche Quelle, C++ | eigene freie Lizenz (Hinweis behalten, Änderungen kennzeichnen) | nein |
| GameMath (`59f7ccd4`) | FetchContent, gemeinsame DLL laut CMake-Meldung | gleiche Quelle | FreeBSD msun / FDLIBM (BSD-artig) | baut als DLL („Gamemath will be built as a shared library“), klären ob statisch |
| GameSpy SDK | FetchContent, statisch | gleiche Quelle, übersetzt für x64 ohne Fehler (nur Warnungen) | BSD-3 (IGN) | nein |
| stb | FetchContent, nur Kopfdateien | gleiche Quelle | MIT oder Public Domain | nein |
| ICU (`icu.dll`) | zur Laufzeit aus Windows geladen (`IcuLoader`), sonst Win32-Ersatz | Windows 10 bringt `icu.dll` auch in 64 Bit | Unicode-Lizenz (Windows) | Teil von Windows |
| DbgHelp, Usp10, ICMP, SNMP | zur Laufzeit aus Windows | Windows (64 Bit vorhanden) | Windows | Teil von Windows |
| DirectInput 8 (`deps_dinput`: `dinput8`, `dxguid`) | Windows-SDK | Windows-SDK x64 | Windows-SDK | Teil von Windows |
| Tracy (nur `-profile`) | FetchContent | gleiche Quelle | BSD-3 | nein |
| googletest / google-benchmark (nur Tests) | FetchContent | gleiche Quelle | BSD-3 / Apache-2.0 | nein |
| STLport 4.5.3 (nur VC6-Bau) | FetchContent | entfällt (VC6 bleibt 32 Bit) | – | – |
| Max-SDK (nur VC6-Werkzeug max2w3d) | Kopfdateien | entfällt | – | – |
| `DebugWindow.dll`, `ParticleEditor.dll` | eigene Werkzeuge, nur in Debug-Bauten geladen | selbst für x64 bauen (MFC x64 ist installiert) | eigene | ja, wenn benutzt |

- **Im Testordner, aber nicht von unserer exe benutzt:** `patchw32.dll`, `P2XDLL.DLL`, `steam_api.dll` (Steam-Installation; `patchw32` lädt nur der alte Launcher, `Core/Tools/Launcher/patch.cpp`).
- **Was für x64 in CMake fehlt:**
  - Unter x64 `MilesAudioDevice`, `Bink` und ihre Lader nicht übersetzen. `RTS_BUILD_OPTION_OPENAL` und `RTS_BUILD_OPTION_FFMPEG` dort erzwingen statt nur im Preset setzen.
  - `cmake/mingw.cmake:7-11` bricht bei 64 Bit ab (nur MinGW).
- **Kein Ersatz nötig:** Alles außer Miles, Bink und D3D8/D3DX8 liegt als Quelle vor oder kommt aus Windows. Neue Lizenzpflichten bringen nur die beiden LGPL-DLLs (OpenAL Soft, FFmpeg): Lizenztext beilegen, DLLs austauschbar lassen.

## Zeiger-Korrekturen außerhalb von Grafik und Logik (Kollege, 2026-12-09, Aufgaben A8–A10, `kollege/x64` `ab4fe73a9b`…`a2949f59ea`)
Sechs Commits auf `kollege/x64`, keiner in Grafik oder Logik. Unter 32 Bit ändert sich am Verhalten nichts (bei MSVC x86 ist `uintptr_t` = `unsigned int`); das Spiel nutzt im Normalbetrieb keinen der geänderten Wege außer Registry und Thread-Griff.

| Commit | Was |
|---|---|
| `ab4fe73a9b` WWLib | `registry.h/.cpp`: der Schlüssel ist `HKEY` statt `int` (vorher `C4311` bei `registry.cpp:82`). `thread.h/.cpp`: der Griff aus `_beginthread` ist `uintptr_t`, das Protokoll gibt ihn mit `%p` aus. |
| `0937e09e95` debug | `debug_except.cpp:198`: Dialog-Funktion gibt `INT_PTR` zurück (`DLGPROC`). |
| `447ee3ddd1` StackDump | Stapel-Ausgabe auch unter x64: `RtlCaptureContext` statt `__asm`, `STACKFRAME` mit AMD64-Registern (`Rip`/`Rsp`/`Rbp`), Kopie des Kontexts für `StackWalk64` (der Abwickler schreibt hinein), DbgHelp-Adressen als `DWORD64` (`DbgHelpLoader`: Typ `DbgHelpAddress`, Exportnamen nach Makro-Auflösung). Registerausgabe für x64 (Rip … R15), Adressen mit `%llX`. |
| `bbbf3cee06` WWLib Except | dasselbe für `Except.cpp` (Typ `ImagehlpAddress`, Namenstabelle mit `…64`-Exporten unter `_IMAGEHLP64`, x64-Register und `FltSave`), `Stack_Walk(uintptr_t*…)`. |
| `7dcb4dbc83` debug | `debug_stack`, `debug_except`, `debug_debug`: `uintptr_t`-Adressen, `_ReturnAddress()` statt `mov eax,[ebp+4]`, `__debugbreak()` statt `int 3`, `#undef StackWalk` (das SDK benennt sonst die Methode `DebugStackwalk::StackWalk` in `StackWalk64` um). |
| `a2949f59ea` Except, debug | x87-Register (80 Bit) unter x64 exakt in `double` umrechnen (eine Rundung, gerade bei Gleichstand, NaN für Pseudo-Formate). |

**Geprüft:**
- **x87-Umrechnung:** eigenes Testprogramm (`D:/ZH-Messung/werkzeuge/x87-test/`), Funktion wörtlich aus `Except.cpp`, gegen `fld`/`fstp` der FPU. 10.001.820 Werte (Zufall, alle Grenzfälle: Denormale, Überlauf, Gleichstände, Pseudo-Formate), **0 anders**, 626.800 NaN gegen NaN.
- **Absturzbericht alt gegen neu (32 Bit):** lokaler Test-Patch `absturz-test-apply.py` (WinMain, mit `ZH_TEST_CRASHREPORT`): StackDump, `FillStackAddresses` + `StackDumpFromAddresses`, `Stack_Walk` + `Lookup_Symbol`, `DebugStackwalk`, dann eine echte Zugriffsverletzung mit `DumpExceptionInfo` und `Exception_Handler`. Je exe zwei Läufe (Skripte `absturz-pruef.ps1`, `absturz-vergleich.py`). **Alt und neu geben dasselbe aus:** gleicher Aufbau, gleiche Zeilenzahl (18 bzw. 2.090 in `_except.txt`), Absturzort in beiden `exe+0x1dffa`, gleiche Bytes an EIP, gleiche Abschnitte. Anders sind nur Adressen (ASLR), Registerinhalte, Stapelinhalt und die gemessene CPU-Frequenz, und die sind schon zwischen zwei Läufen derselben exe anders. **Lücke:** Die Test-exes haben keine passende `.pdb`, deshalb lösen beide keine Namen auf (`<Unknown>`), und StackDump und `Stack_Walk` finden im Release-Bau ohne Rahmenzeiger nur das erste Glied. Die Namensauflösung ist damit nicht verglichen. Unter x64 kann der Bericht erst geprüft werden, wenn eine x64-exe läuft.
- **x64-Bau danach** (`build-win64.cmd alles`, Auswertung `win64-fehler.py`): **208 → 22 Compiler-Fehler**, 0 Linker-Fehler. Außerhalb von Grafik und Werkzeugen bleibt nur `BezierSegment.h` (`d3dx8math.h`, Logik, Weg Schritt 9). Rest: `d3d8.h` im DX8-Kern (4) und die Werkzeuge (W3DView `GWL_WNDPROC`, `LPOFNHOOKPROC`, `DoModal`; WorldBuilder MFC `UINT_PTR`; GUIEdit `DLGPROC`; SurfaceOpsTest, MaterialTest, D3DXMathTest `d3d8.h`/`d3dx8math.h`).
- **Replays und Bilder (32 Bit, `generalszh-a10.exe`):** alle 11 Prüf-Replays stumm **ohne Mismatch** (Kontrolle ohne `-mute` hörbar, 0,27), **streng 78/78** gegen `generalszh-ef7aeaca.exe` (gleicher Grafik-Stand). Danach gepusht.

**Nur aufgeschrieben (Grafik, Logik, Werkzeuge):**
- **Logik, sicher:** `PartitionManager.cpp:4064ff` und `SabotageInternetCenterCrateCollide.cpp:182/191` stecken Zahlen in `void*`-Nutzerdaten und lesen sie mit `(Int)(intptr_t)` bzw. `(UnsignedInt)(uintptr_t)` zurück. Unter x64 nur Warnung `C4312`, kein Fehler. Ebenso GUI- und GameSpy-Nutzerdaten.
- **Logik:** 58 `C4267` (`size_t` → `Int`) in GameLogic, zum Beispiel Längen von Listen und Zeichenketten. Keine davon geht in eine Datei (siehe A11).
- **Grafik:** `renderwindow.cpp:67` (`GWL_STYLE`, passt), `C4267` in WW3D2 (74).
- **Werkzeuge:** `SetWindowLongPtr`/`GWLP_WNDPROC` (W3DView `ColorBar.cpp:216/239`, `ColorPicker.cpp:181/217`), `DLGPROC` mit `INT_PTR` (GUIEdit `WinMain.cpp:357/363`, `ColorDialog.cpp:277`), `UINT_PTR` für MFC-Zeitgeber (WorldBuilder `EditAction.cpp:53`, `EditCondition.cpp:65`).
- **Vorhandene Fehler unter 32 Bit (nicht behoben, nur gemeldet):**
  - `Except.cpp:142`: der Exportname heißt `"SymGetModuleBaseType"`, richtig wäre `"SymGetModuleBase"`. `_SymGetModuleBase` ist deshalb immer leer, `StackWalk` bekommt keine Modulbasis-Funktion.
  - x86-Ausgabe der FPU-Register (`Except.cpp`, `debug_except.cpp`): `(double)(*(long double*)…)` liest nur 8 der 10 Byte, weil `long double` unter MSVC `double` ist. Die ausgegebenen Werte sind falsch. Unter x64 rechnet jetzt die exakte Umrechnung; für x86 dieselbe Funktion einsetzen wäre die Korrektur.

### `__asm` (Aufgabe A10)
Gezählt in allen Quellen außerhalb von `Dependencies/`:
- **Tot** (nie übersetzt): nur VC6 (`_MSC_VER < 1300`): `crc.h`, `BaseFunctions.h`, `profile/internal.h`, `cpudetect.cpp`, `TARGA.cpp`, `Utility/*_x86asm.inl`, `intrin_compat.h`. Nur Intel-Compiler (`__ICL`): `vp.cpp`. `#if 0`: `matrix3d.cpp`, `quat.cpp`. Abgeschaltet: `wwmemlog.cpp` (`MEMLOG_USE_FASTCRITICALSECTION 0`), `mpu.cpp` (`ASM_RDTSC` definiert, nie benutzt). `profile_funclevel.cpp` (`_penter`, nur `HAS_PROFILE`, x86 nackte Funktion; unter x64 bräuchte es `/Gh` mit eigener Assembler-Datei).
- **Lebendig:** nur der Absturzbericht (StackDump, `Except.cpp`, `debug_debug.cpp`, `debug_stack.cpp`), ersetzt wie oben, geprüft wie oben.
- **Logik, nur aufgeschrieben:** `wwmath.h` (`fast_float_floor`/`fast_float_ceil`/`Float_To_Long`, unter MSVC x86 `__asm` mit FPU-Rundungsmodus). Unter x64 der C++-Zweig. Ob der bitgleich rechnet, ist Teil von A5 (x64math).

## Dateiformate unter 32 und 64 Bit (Kollege, 2026-12-09, Aufgabe A11, `kollege/x64` `a2949f59ea`)
Gesucht: alles, was roh (Speicherabbild einer Struktur) in Spielstände, Replays, Karten, `.w3d`, `.big`, `.csf`, `.tga` oder ins Netz geht. Gemessen, nicht geschätzt: `D:/ZH-Messung/werkzeuge/groessen/` erzeugt ein Programm mit `sizeof` aller Typen und übersetzt es mit genau den Schaltern von `z_gameengine` aus `build/win32` und `build/win64` (`groessen-gen.py`, `groessen-bau.py`, Ergebnis `groessen.txt`). Die `xferUser`-Aufrufe zählt `D:/ZH-Messung/werkzeuge/xferuser-typen.py`: 270 Stellen, 141 verschiedene Typen.

**Ergebnis: 2 Stellen ändern sich unter 64 Bit, beide in der Logik.** Beide hat der Haupt-PC umgesetzt (siehe „Umgesetzt vom Haupt-PC“ unten).

| Stelle | Was | 32 Bit | 64 Bit | Folge |
|---|---|---|---|---|
| `GeneralsMD/Code/GameEngine/Include/Common/BitFlagsIO.h:218` | `xfer->xferUser( this, sizeof( this ) )` im CRC-Zweig unter `RETAIL_COMPATIBLE_CRC` (Standard an) | 4 Byte | 8 Byte | Die CRC nimmt die ersten 4 bzw. 8 Byte der Bitmaske. Aufgerufen aus `Player::crc` (`Player.cpp:4024-4025`, `m_validKindOf`/`m_invalidKindOf` der Schlachtplan-Boni, `KindOfMaskType` = 16 Byte). **Sobald ein Spieler einen Schlachtplan hat, rechnet x64 eine andere CRC als x86**: gemischte Spiele und x86-Replays auf x64 melden Mismatch. Vorschlag: `sizeof( UnsignedInt )` statt `sizeof( this )` (x86 bleibt bitgleich, x64 rechnet dasselbe; Bitset-Speicher ist auf beiden `unsigned long long`, die ersten 4 Byte sind gleich). |
| `GeneralsMD/…/Object/Update/SpectreGunshipUpdate.cpp:889-893` | `xferUser( &m_attackAreaDecal, sizeof( RadiusDecal ) )` nur beim Laden alter Spielstände (`version < 2`) | 12 Byte | 24 Byte | `RadiusDecal` enthält zwei Zeiger (`m_template`, `m_decal`). Schon unter 32 Bit werden alte Zeiger aus der Datei zurückgeschrieben (vorhandener Fehler); unter 64 Bit liest es außerdem 12 Byte zu viel, der Rest des Spielstands verrutscht. Betrifft nur Spielstände mit Gunship-Modul-Version 1. Vorschlag: unter 64 Bit 12 Byte (bzw. 2×12) überlesen statt hineinschreiben, die Decals danach leer lassen. |

**Alles andere ist unter 32 und 64 Bit gleich groß** (Auszug, ganze Liste in `groessen.txt`):

| Format | Typen | Größe | `static_assert` heute |
|---|---|---|---|
| Spielstand/CRC (`xferUser`) | `GameClientRandomVariable` 12, `Matrix3D` 48, `Vector3`/`Coord3D` 12, `IRegion2D` 16, alle IDs und Enums 4, `PlayerMaskType` 2, `Int64` 8, `ObjectStatusMaskType` 8, `ModelConditionFlags`/`KindOfMaskType` 16, `UpgradeMaskType` 64, `DisabledMaskType` 4, `DozerTaskInfo` 8, `DoorInfo` 16, `XferBlockSize` 4, `XferVersion` 1 | gleich | keine |
| Replay (`Recorder.cpp`) | `replay_time_t` = `int32_t` 4, `SYSTEMTIME` 16, sonst `Int`/`UnsignedInt`/`Bool` einzeln | gleich | keine |
| Karte (`DataChunk.cpp`) | nur `Int`, `Real`, `Byte`, `UnsignedShort`, `UnsignedInt` einzeln | gleich | – |
| `.big` | `BIGFileHeader` 16, `BIGFileEntryHeader` 8 | gleich | **ja** (`BIGFileSystem.cpp:61-62`) |
| `.csf` | `CSFHeader` 6×`Int` = 24 | gleich | keine |
| `.w3d` (`w3d_file.h`, Grafik) | 89 Strukturen, z. B. `W3dMeshHeader3Struct` 116, `W3dEmitterInfoStruct` 332, `W3dTextureReplacerStruct` 1492 | alle gleich | keine |
| WWLib `chunkio.h` | `ChunkHeader` 8, `MicroChunkHeader` 2 | gleich | keine |
| `.tga` (`TARGA.h`) | `TGAHeader` 18, `TGA2Footer` 26, `TGA2Extension` 495 | gleich | keine |
| Netz | `LANMessage` 471, `ManglerData` 20, `ManglerMessage` 30, `NetPacketStructs.h` (alle Felder 1–5 Byte) | gleich | keine |

- `long` steht nur in `TARGA.h` (`TGA2Footer`, `TGA2Extension`): unter Windows (auch x64) 4 Byte, unter Linux 64 Bit wären es 8. `size_t`, `time_t` und Zeiger stehen in keiner rohen Dateistruktur außer `RadiusDecal`.
- `xferInt( (Int*)&production->m_exitDoor )` (`ProductionUpdate.cpp:1316, 1405`): `ExitDoorType` ist `enum : Int`, also sicher.

**`static_assert`** (je an der Typdefinition, Größe wie oben; eingebaut vom Haupt-PC bis auf `.w3d` und `xferUserT`, siehe unten):
- `CSFHeader == 24`, `ChunkHeader == 8`, `MicroChunkHeader == 2`, `TGAHeader == 18`, `TGA2Footer == 26`, `TGA2Extension == 495`, `ManglerData == 20`, `LANMessage == 471`, `replay_time_t == 4`.
- Spielstand: `GameClientRandomVariable == 12`, `Matrix3D == 48`, `DozerTaskInfo == 8`, `DoorInfo == 16`, `XferBlockSize == 4`.
- `.w3d`: je Struktur in `w3d_file.h` (Grafik, Haupt-PC), am einfachsten als Liste am Dateiende.
- Allgemein: Typprüfung für `xferUser` beim Übersetzen. Umgesetzt vom Haupt-PC, siehe „`xferUser` typsicher“ unten.

**Spielstand-Test** (lokaler Test-Patch `D:/ZH-Messung/werkzeuge/spielstand-test-apply.py`: mit `ZH_TEST_SAVE_AT`/`_NAME`/`_LOG` speichert die exe bei Frame N über `TheGameState->saveGame` und beendet sich; Skripte `spielstand-test.ps1`, `spielstand-vergleich.py` vergleichen Byte für Byte und ordnen jede Abweichung einem Xfer-Block zu). Alt = Dateien von `1c592227bc` (vor A8–A10), neu = `a2949f59ea`, beide 32 Bit. Gespeichert aus den Replays `bitter-winter` (Frame 1500), `messung1` (3600), `tournament-city` (9000).
- **Alt gegen neu gleich:** alle drei Spielstände gleich groß (1.517.797 / 3.745.349 / 5.747.604 Byte), 18 Blöcke. Anders sind nur 4 Byte Uhrzeit des Speicherns (`CHUNK_GameState`+16) und bei `tournament-city` 3.164 Byte in `CHUNK_ParticleSystem`, und die sind Zufall:
  - **Vorhandener Fehler (Client, nur aufgeschrieben):** `ParticleSys.cpp:958-970` (`ParticleSystemInfo::xfer`): `GameClientRandomVariable tempRandom;` hat keinen Konstruktor und wird ungesetzt viermal je Partikelsystem geschrieben (Platzhalter für die alten X/Y-Winkel). Im Spielstand stehen also 48 Byte Stapelinhalt je System (im Test Werte wie Zeiger). Beim Laden werden sie verworfen, deshalb harmlos; aber kein Spielstand ist byte-gleich wiederholbar, und für einen Vorher/Nachher-Vergleich muss man diese Bytes ausnehmen. Korrektur: `tempRandom.setRange( 0.0f, 0.0f )` vor dem Schreiben. Größe unter x64 unverändert (12).
- **Laden geht nicht mit Spielständen aus Replays (vorhandener Fehler, Logik, nur aufgeschrieben):** `-loadsave` beendet das Spiel nach 2 s ohne Meldung, mit alter, neuer und unveränderter exe (`generalszh-a10.exe`) gleich. Lokaler Protokoll-Patch `ladefehler-apply.py`: Es wirft `TeamFactory::xfer` (`Team.cpp:454`, „Prototype count mismatch“, `SC_INVALID_DATA`). Grund: `GameState::loadQueuedSaveGame` (`GameState.cpp:794`) bereitet immer ein Einzelspieler-Spiel vor (`prepareNewGame( GAME_SINGLE_PLAYER, … )`); ein Replay-Spiel hat aber die Teams aller Spieler aus der Spielbeschreibung des Replays. Auch ein Kampagnen-Replay (`all-maps-campaign/chi01.rep`) scheitert so. `loadGame` meldet den Fehler nur mit `DEBUG_LOG`, danach `setQuitting( TRUE )`, deshalb sieht man nichts.
  - Folge für den Test: Der Rundweg speichern → laden → speichern ist auf dem zweiten PC nur mit einem echten Spielstand möglich (vom Nutzer gespielt). **Offen, zusammen mit A4.** Bis dahin prüft der Test „vor und nach jeder Änderung“ nur das Speichern.

## OpenAL mit hörbarem Ton (Kollege, 2026-12-09, Aufgabe A3)
**Ergebnis:** Die Logik bleibt gleich, aber **OpenAL antwortet bei `isCurrentlyPlaying` anders als Miles**, systematisch und schon ab Frame 2. Die Antworten ändern in den 11 Prüf-Replays nichts an der Logik (kein Mismatch, gleiche Aufrufe). Die Ursache ist noch nicht eingegrenzt.

- **Aufbau:** Zähl-Patch `playlog-apply.py` (Miles und OpenAL, nur lokal; exes `generalszh-miles-playlog.exe`, `generalszh-openal-playlog.exe`) schreibt jeden Aufruf von `isCurrentlyPlaying` im Tongerät als `Frame Handle 0|1`. Alle 11 Replays **mit Ton**, normale Geschwindigkeit (ohne `-noFPSLimit`, die Antwort hängt an der echten Abspielzeit), 11 Spiele gleichzeitig. Drei Durchgänge: Miles, OpenAL, Miles noch einmal. Skripte `playlog-run.ps1`, `a3-laeufe.ps1`, Vergleich Aufruf für Aufruf `playlog-reihe.py` (alle in `D:/ZH-Messung/werkzeuge/`; die Handle-Nummern unterscheiden sich zwischen den Geräten, darum nach Reihenfolge).
- **Logik:** alle drei Durchgänge 11 von 11 **ohne Mismatch**. Die Aufrufe sind in Zahl, Frame und Reihenfolge **in allen Läufen gleich** (z. B. `messung1` 1.472.589, `tournament-city` 2.863.623).
- **Antworten:**

  | Replay | Miles gegen Miles | Miles gegen OpenAL | davon „OpenAL spielt, Miles nicht“ | gleichzeitig „spielt“ je Frame, Miles / OpenAL |
  |---|---|---|---|---|
  | acht-farben-2 (8 Spieler) | 0 | 1,39 % | 25.299 von 25.392 | 1 / 7 |
  | bitter-winter | 0 | 7,97 % | 8.514 von 9.436 | 14 / 22 |
  | blitze | 0,60 % | 6,35 % | 55.837 von 59.790 | 21 / 28 |
  | emp-patriot | 2 Aufrufe | 14,36 % | 66.257 von 86.918 | 20 / 30 |
  | lights-out | 0 | 6,75 % | 35.049 von 37.137 | 18 / 24 |
  | messung-wasser | 0 | 20,99 % | 14.875 von 14.969 | 1 / 6 |
  | messung1 | 0 | 2,91 % | 29.202 von 42.879 | 28 / 32 |
  | textur-schatten | 1 Aufruf | 7,43 % | 33.774 von 37.836 | 18 / 25 |
  | tournament-city | 5 Aufrufe | 3,59 % | 97.467 von 102.728 | 14 / 23 |
  | wellen | 0 | 9,03 % | 1.723 von 1.863 | 31 / 42 |
  | winding-river | 0,33 % | 9,36 % | 20.257 von 21.449 | 22 / 31 |

  Miles ist mit sich selbst fast gleich; OpenAL meldet viel öfter „spielt noch“.
- **Wer die Antwort benutzt:** Client (`Eva.cpp:551`, `W3DView.cpp:1199`, `Drawable.cpp:1299/1326`) und Logik (`TurretAI.cpp:778/791`, `FiringTracker.cpp:161`, `JetAIUpdate.cpp:2693/2702`, `RailroadGuideAIUpdate.cpp:319/757`, `MissileLauncherBuildingUpdate.cpp:59-179`, `SpectreGunshipUpdate.cpp:719/728`, `TensileFormationUpdate.cpp:241`). Überall wird damit nur ein Ton gestartet oder gestoppt; dass die Prüfsumme in allen Läufen gleich bleibt, passt dazu. Hörbar kann es sein: Ein Ton, der länger als „spielt“ gilt, wird später neu gestartet (Geschütztürme, Nachbrenner, Umgebungsgeräusche, EVA-Sprache). Das gehört zu A4.
- **Code:** `isCurrentlyPlaying` ist in beiden Geräten gleich gebaut (`OpenALAudioManager.cpp:1479`, `MilesAudioManager.cpp:1486`), die Kanäle werden gleich vergeben (`OpenALAudioManager.cpp:2855-2880`, `MilesAudioManager.cpp:2893-2918`). Verdacht: wann ein Ton als fertig gilt (Miles: Rückruf am Ende, `AIL_register_EOS_callback`, `MilesAudioManager.cpp:2783/2810`; OpenAL: Zustand beim Update) oder Töne, die Miles gar nicht erst startet (Miles hat in `acht-farben-2` und `messung-wasser` höchstens **einen** Ton je Frame „spielend“). **Nächster Schritt:** Zähl-Patch um den Ereignisnamen je Handle erweitern, dann zeigt sich, welche Töne abweichen.
- **8-Spieler-Schlacht:** `acht-farben-2` (1 gegen 7 KI) ist dabei, füllt die Kanäle aber nicht (Miles höchstens 1, OpenAL höchstens 7 „spielend“ je Frame; die Kamera bleibt im Replay an der Startbasis). Eine Schlacht mit vollen Kanälen und Verdrängung nach Priorität ist **noch nicht geprüft**: geht nur in einem echten Spiel mit Blick aufs Gefecht (zusammen mit A4).

### Ursache der anderen Antworten (Aufgabe 22, Kollege, 2026-12-09 abends)
**Nicht OpenAL, sondern die 11 gleichzeitigen Spiele.** In A3 liefen alle 11 Replays gleichzeitig, jedes mit eigenem Tongerät. Einzeln gestartet (nur ein Spiel, mit Ton, normale Geschwindigkeit, [[Werkzeuge/a3-einzeln.ps1]]) antworten Miles und OpenAL fast gleich:

| Replay (einzeln) | Miles gegen OpenAL, Lauf 1 | Lauf 2 | Miles gegen Miles | OpenAL gegen OpenAL | „spielt“ je Frame, Miles / OpenAL |
|---|---|---|---|---|---|
| messung-wasser | **0** (vorher 20,99 %) | – | – | – | 6 / 6 (vorher 1 / 6) |
| wellen | **0** (vorher 9,03 %) | – | – | – | 42 / 42 (vorher 31 / 42) |
| bitter-winter | 106 (0,09 %, vorher 7,97 %) | **5** | 111 | 2 | 22 / 22 (vorher 14 / 22) |

- Alle Läufe ohne Mismatch, Aufrufe gleich.
- **Was die großen Unterschiede machte:** Miles spielte bei 11 gleichzeitigen Spielen weniger Klänge (in messung-wasser und acht-farben-2 nie mehr als 1 gleichzeitig, also wohl nur die Musik über den Stream). Miles legt seine Kanäle nur an, wenn beim Start Treiber und 3D-Anbieter aufgehen (`MilesAudioManager::selectProvider` → `initSamplePools`; schlägt `AIL_open_3D_provider` fehl, gibt es keine Kanäle, `isCurrentlyPlaying` sagt dann für jeden Klang „spielt nicht“). Unter der Last von 11 Spielen geschieht das offenbar in manchen Instanzen, und dann gleich in jedem Lauf (Miles gegen Miles war unter Last 0). OpenAL hat dieses Problem nicht. Welche Miles-Aufrufe genau scheitern, ist nicht gemessen (Release-exe ohne Protokoll); für die Ursache nicht nötig.
- **Der kleine Rest (0–0,09 %) ist das Rauschen der echten Abspielzeit:** `isCurrentlyPlaying` hängt am Ende eines Klangs in Echtzeit (Miles meldet es per EOS-Rückruf, die OpenAL-Schicht fragt alle 5 ms im eigenen Thread, `OpenALMiles.cpp`, `workerMain`). Miles weicht von sich selbst genauso stark ab (111 Antworten) wie von OpenAL (106 bzw. 5). Das 5-ms-Abfragen ist kleiner als dieses Rauschen.
- **Angleichen:** nicht nötig. OpenAL verhält sich wie Miles; die Echtzeit-Abhängigkeit hat das Original genauso (die Logik fragt `isCurrentlyPlaying` ab, z. B. `TurretAI.cpp`, `FiringTracker.cpp`; in allen Läufen ohne Mismatch). Ob die Logik davon überhaupt abhängen darf, ist eine Frage für den Haupt-PC (logik-naher Teil), nicht für das Tongerät.
- **Für künftige Ton-Messungen:** nie mehrere Spiele mit Ton gleichzeitig, sonst misst man den Miles-Start unter Last.

## OpenAL im Alltag (Kollege mit Nutzer, 2026-12-09, Aufgabe A4)
- **Probehören** mit `generalszh-openal.exe` (OpenAL, Bink-Videos), Vollbild, ohne `-mute`, Optionsdateien vorher gesichert (`D:/ZH-Messung/optionen-sicherung-a4`):
  - Menü und Menümusik: sauber.
  - Gefecht 8 Spieler, **13 Minuten**, Replay gespeichert (`Replays/pruefluecken/acht-spieler-ton.rep`, Sicherung `D:/ZH-Messung/acht-spieler-ton.rep`, SHA256 beginnt `0A6EC21050800EAE`): laut Nutzer „alles okay“, Dauertöne „super“, Fähigkeiten gut, Atomrakete „perfekt“. Nichts klingt anders als mit Miles.
  - **Nachgeholt (Aufgabe 23, 2026-12-09 abends)** mit frisch gebautem `generalszh-a4-a2949f.exe` (Stand `kollege/x64` a2949f59ea mit OpenAL und FFmpeg), Vollbild, mit Ton, Optionsdateien vorher gesichert (`D:/ZH-Messung/a4-rest/optionen-vorher`):
    - Gefecht vom Nutzer gespielt, mehrmals **Alt+Tab** während Ton lief und **Ausgabegerät gewechselt** (Kopfhörer): laut Nutzer 
- **Die Schlacht mit vollen Kanälen (Rest aus A3)** mit diesem Replay, Miles- und OpenAL-Zähl-exe nebeneinander, mit Ton, bis Frame 22.000 (Skript `D:/ZH-Messung/werkzeuge/a3-acht.ps1`):
  - beide **ohne Mismatch**;
  - 3.744.621 Aufrufe von `isCurrentlyPlaying`, in Frame und Reihenfolge **gleich**;
  - Antworten zu **1,63 %** anders, diesmal in beide Richtungen etwa gleich oft (30.298 „nur Miles spielt“, 30.654 „nur OpenAL spielt“);
  - bis zu **27 (Miles) / 25 (OpenAL)** Töne je Frame „spielend“, die Kanäle sind also gut gefüllt.

  Auch unter voller Last ändert OpenAL die Logik nicht. Die anderen Antworten kamen von den gleichzeitig laufenden Spielen (siehe A3, Ursache).

## FPU-Studie (Kollege, 2026-12-09, Aufgabe A5)

**Ergebnis:** Unter x64 weicht die Logik ab, und zwar **allein wegen `WWMath::Inv_Sqrt_Legacy`**. Mit einem `float`-Nachbau der x87-Schritte (bitgleich) und `lrintf` in `Float_To_Long` laufen alle 11 Prüf-Replays in 32 Bit mit den x64-Zweigen ohne Mismatch. **Die Logik braucht für x64 also eigene Mathe, aber nur an dieser einen Stelle** (plus `Float_To_Long` für die Grafik). Noch nicht abgedeckt: die C-Laufzeit von x64 (siehe Teil 2 und Prüflücke unten).
- **Der 32-Bit-Bau rechnet schon mit SSE2.** In `build/win32` steht kein `/arch`, MSVC nimmt für x86 seit VS 2012 `/arch:SSE2`. Gezählt im fertigen `generalszh.exe` (`dumpbin /disasm`, Skript `D:/ZH-Messung/werkzeuge/fpu-zaehlen.cmd`): 40.808 `movss`, 13.541 `mulss`, 8.656 `addss` gegen 3.459 `fld`, 2.815 `fmul`. Der x87-Rest kommt aus D3DX8, aus Grafik-Code und aus den `__asm`-Wegen in `WWMath/wwmath.h`. Eine eigene SSE2-exe zu bauen bringt also nichts Neues; **was sich unter x64 ändert, sind genau diese `__asm`-Wege und die C-Laufzeit.**
- **Warum die `__asm`-Wege rechneten (bis 2026-12-11):** `USE_DETERMINISTIC_MATH` war aus, weil `RETAIL_COMPATIBLE_CRC` an war (`BaseDefines.h:29-41`); seit Engine `823bf63ae` ist es an. Dann nimmt `wwmath.h` unter `_M_IX86` x87-Assembler, sonst (x64) einen C++-Zweig.
- **Teil 1, x87-Weg gegen den C++-Zweig von x64** (Testprogramm `D:/ZH-Messung/werkzeuge/fpu-studie/`, Funktionen wörtlich kopiert, mit der Genauigkeit des Spiels: `setFPMode`, 24 Bit, Runden zum Nächsten; 100.000 Werte):

  | Funktion | anders | Bemerkung |
  |---|---|---|
  | `Inv_Sqrt_Legacy` | **53 %** | x87: Näherung nach Intel mit Newton-Schritten; x64: `1/sqrt`. Steckt in `Vector2/3/4::Normalize` und damit in der Logik (z. B. `Thing::getUnitDirectionVector3D`, `DumbProjectileBehavior::update`, `WeaponTemplate::dealDamageInternal`, `Locomotor`). |
  | `Sinf_Legacy`, `Cosf_Legacy` | 0 | |
  | `Float_To_Long(float/double)` | **49 %** | x87 `fistp` rundet zur nächsten Zahl, der x64-Zweig `(long)f` schneidet ab. Das ist ein echter Fehler im x64-Zweig, nicht nur eine Rundungsstelle (`lrintf` wäre gleich: 0 anders). Benutzt nur in der Grafik: `htree.cpp:491` und `hrawanim.cpp:310/356/429` (Animationsbild), `visrasterizer.cpp`, `lookuptable.h`. In den 11 Replays ohne Einfluss auf die Logik (`nurlong`, siehe unten). |
- **Teil 2, C-Laufzeit x86 gegen x64** (4 Mio. Werte je Funktion): `sqrt`, `sqrtf`, `fmod`, `floor`, `ceil` gleich. Bis 1 ULP anders: `sin` 3,1 %, `cos` 3,1 %, `tan` 4,4 %, `asin` 6,4 %, `acos` 7,6 %, `exp` 0,8 %, `pow`/`atan2`/`atan`/`log` unter 0,2 %; `float`-Fassungen `asinf` 6,4 %, `acosf` 1,9 %, `sinf`/`cosf` 0,13 %; **`powf`** hat einzelne Werte mit sehr großem Abstand (noch nicht angesehen).
- **Replays mit den x64-Mathe-Wegen in 32 Bit** (alle mit `-mute -ignoreReplaySyncErrors`, Schluss-Frame jedes Replays erreicht, Skript `D:/ZH-Messung/werkzeuge/sync-pruef.ps1`; Test-Patches mit `x64emul-apply.py` erzeugt, alle in `D:/ZH-Messung/werkzeuge/`, nie eingecheckt):

  | exe (lokaler Patch in `wwmath.h`) | Mismatch | erster Mismatch-Frame |
  |---|---|---|
  | unverändert (Vergleich, 2026-12-09 nachts) | 0 von 11 | – |
  | `x64math`: alle sechs `_M_IX86`-Zweige auf den C++-Zweig, wie x64 | **7 von 11** | `acht-farben-2` 2004, `messung1` 2200, `blitze` 2900, `tournament-city` 2900, `emp-patriot` 3000, `textur-schatten` 3100, `messung-wasser` 3800; ohne: `bitter-winter`, `lights-out`, `wellen`, `winding-river` |
  | `nursqrt`: nur `Inv_Sqrt_Legacy` auf `1/sqrt`, Rest x87 | **7 von 11** | dieselben Frames **und dieselben Prüfsummen** wie `x64math` |
  | `nurlong`: nur `Float_To_Long` abschneidend, Rest x87 | 0 von 11 | – |
  | `x64emul`: wie `x64math`, aber `Inv_Sqrt_Legacy` als `float`-Nachbau der x87-Schritte, `Float_To_Long` mit `lrintf`/`lrint` | **0 von 11** | – |

  Die erste abweichende Rechnung ist damit `Inv_Sqrt_Legacy`, also `Vector2/3/4::Normalize` in der Logik. `Sinf_Legacy`, `Cosf_Legacy`, `Fabsf_Legacy` und `Float_To_Long` ändern in diesen Replays nichts an der Logik.
- **Der Nachbau** (`D:/ZH-Messung/werkzeuge/fpu-studie/emul-test.cpp`): die x87-Befehlsfolge Schritt für Schritt in `float`, ohne Assembler:
  ```cpp
  const uint32_t ab = std::bit_cast<uint32_t>(a);
  const float r  = std::bit_cast<float>((0xBE6EB508u - ab) >> 1);
  const float y0 = std::bit_cast<float>(ab - 0x800000u);
  float y = (r * r) * y0, x = r, k = 1.5f - y;
  y = (y * k) * k; x = x * k; k = 1.5f - y;
  y = (y * k) * k; x = x * k; k = 1.5f - y;
  return x * k;
  ```
  Weil `setFPMode` die x87-Genauigkeit auf 24 Bit stellt (`GameLogic.cpp:200`, Runden zum Nächsten), rundet x87 jeden Schritt wie `float`. Geprüft gegen den Assembler über **alle 2,16 Mrd. positiven Bitmuster**: von 1e-30 bis 1e30 **0 anders**. Anders sind nur 6,2 Mio. Werte an den Rändern (unter 1e-30, über 1e30), wo Zwischenwerte den `float`-Bereich verlassen, x87 aber nicht. `Normalize` fängt 0 ab (`vector3.h:277`), Längenquadrate im Spiel liegen weit innerhalb.
- **Umgesetzt vom Haupt-PC** (Engine `5237ce110`, siehe unten): `Inv_Sqrt_Legacy` im `#else`-Zweig als dieser Nachbau, `Float_To_Long` im `#else`-Zweig mit `lrintf`/`lrint`. x86 nimmt weiter den Assembler.
- **Prüflücke, bleibt offen:** Diese Messung läuft in 32 Bit, also mit der x86-C-Laufzeit. Unter x64 rechnet die x64-C-Laufzeit; nach Teil 2 weichen dort `sinf`/`cosf` (0,13 %), `asinf` (6,4 %), `acosf` (1,9 %), `sin`/`cos`/`tan`/`asin`/`acos` (3–8 %, je 1 ULP) und einzelne `powf`-Werte ab. Ob die Logik das trifft, zeigt erst die echte x64-exe mit den 11 Replays. Falls ja: für die betroffenen Funktionen GameMath (`gm_*`) nehmen, das ist auf beiden Architekturen gleich, muss dann aber auch in 32 Bit genommen werden (bricht die CRC zu Retail, `BaseDefines.h:39-41`).

## x64-C-Laufzeit (Kollege, 2026-12-10, Aufgabe 33 = Rest von 28, `kollege/x64` `827ae72d3`)
**Ergebnis:** Unter x64 rechnet die Logik mit anderen `float`-Winkelfunktionen als unter x86. Fast alles lässt sich bitgleich machen, nur `atan2` nicht ganz.
- **Ursache:** Unter x86 definiert der Header der C-Laufzeit (`corecrt_math.h`, `#if !_M_X64…`) `acosf`, `asinf`, `atan2f`, `atanf`, `cosf`, `expf`, `log10f`, `logf`, `powf`, `sinf`, `tanf` (und `ceilf`, `floorf`, `fmodf`, `sqrtf` …) als Hülle: `return (float)sin(_X);`. Unter x64 sind es eigene `float`-Funktionen, die anders runden.
- **Wo die Logik sie ruft** (Stand `dx11` `ccb733dfe`, Logik = `GameLogic`, `Common`, Lib, WWMath):
  - `Lib/Trig.cpp` `Sin`/`Cos`/`Tan`/`ACos`/`ASin` = `sinf`… (56 `Sin`, 53 `Cos`, 5 `ACos`, 3 `ASin` in der Logik).
  - `WWMath::Sinf`/`Cosf` in den Drehungen von `Matrix3D`, `Matrix3`, `Vector3` (`Rotate_X/Y/Z`, `Make_*_Rotation`, `Set`), damit in jeder Objekt-Ausrichtung; dazu `DynamicShroudClearingRangeUpdate`, `NeutronMissileSlowDeathUpdate`.
  - Die Tabellen von `WWMath::Init` (`_FastAcosTable`, `_FastAsinTable`, `_FastSinTable`, `_FastInvSinTable`): `acos(cv)` mit `float cv` nimmt die `float`-Fassung. Unter x64 sind 19, 74 und 4 von je 1024 Einträgen anders.
  - Nicht betroffen: `WWMath::Sin/Cos/Atan2/Acos/Asin(float)` (schon `(float)f((double)x)`), `Sqrt` (exakt), `Ceil`/`Floor`, `WWMath::Pow(Real, 2)` (`PartitionManager`, `BuildAssistant`, `POWTruckAIUpdate`: über alle 2³² `float` gleich und exakt `x*x`). Direkte Aufrufe der C-Laufzeit gibt es in der Logik keine.
- **Gemessen** (Werkzeuge in [[Werkzeuge/krt-studie/krt-studie.cpp]] und daneben; gleiche Compiler-Schalter wie das Spiel `/O2 /Ob2 -MD -std:c++20`; x86 mit `setFPMode`, das ändert hier nichts):
  - 10 Mio. Werte je Funktion, ¾ im Spielbereich: `sinf`/`cosf` 0,13 % anders (1 ULP), `asinf` 6,5 %, `acosf` 2 %, `powf`/`expf`/`logf`/`atan2f` unter 0,01 %. Für riesige Winkel (beliebige Bits) bis zum Vorzeichen anders. Die `double`-Fassungen weichen um 1 ULP ab (`sin` 2,4 %, `asin` 11 %). [[Werkzeuge/krt-studie/erg-spiel-x64.txt]]
  - Unter x86 ist `sinf(x)` in allen 10 Mio. Werten bitgleich `(float)sin((double)x)`, ebenso `cosf`, `tanf`, `acosf`, `asinf`, `atanf`, `atan2f`, `powf` (passt zum Header).
  - **`(float)f((double)x)` über alle 2³² `float`-Bitmuster, x86 gegen x64:** `acos`, `asin`, `atan`, `exp`, `log` überall gleich. `sin` gleich bis Betrag 872.448, `cos` bis 1.019.904, `tan` bis 247.808. `pow` mit 4,3 Mrd. Zufallspaaren gleich.
  - **`atan2` nicht ganz:** 4 von 4,3 Mrd. Zufallspaaren im Spielbereich runden in `float` anders (z. B. `atan2(-1588.3928, -1121.971)` = -2.1857755 gegen -2.1857753). Dort liegt das `double`-Ergebnis (1 ULP anders) genau an einer Rundungsgrenze von `float`. Nachbauen ginge nur mit dem x86-Algorithmus.
  - x87-Wege `Sinf_Legacy`/`Cosf_Legacy` (x86) gegen `(float)sin/cos((double)x)` (x64): gleich bis Betrag 9.792 bzw. 1.019.904.
  - Die Winkel der Logik bleiben weit darunter: Ausrichtungen in ±π; der größte Fall ist `FloatUpdate` (Bildnummer × 0,0515, nur Darstellung), nach 1 Mio. Bildern 51.500.
  - Die alten `powf`-„Ausreißer“ aus A5 waren ein Messfehler: `float`-Ergebnisse als `double` verglichen, an 1,4e-45 gegen 0 wird daraus ein riesiger ULP-Abstand. In `float` höchstens 1 ULP.
- **Umgesetzt auf `kollege/x64` `827ae72d3`** (Mathe-Bibliotheken, keine Logik-Datei): überall, wo ohne `USE_DETERMINISTIC_MATH` eine `float`-Funktion der C-Laufzeit gerufen wird, steht jetzt die x86-Form `(float)f((double)x)`:
  - `wwmath.h`: `Powf`, `Acosf`, `Asinf`, `Atanf`, `Atan2f`, `Cosf`, `Sinf`, `Tanf`, `Expf`, `Log10f`, `Logf` und die `#else`-Zweige von `Cosf_Legacy`/`Sinf_Legacy`.
  - `Trig.cpp`: `Sin`, `Cos`, `Tan`, `ACos`, `ASin`.
  - `wwmath.cpp` (`WWMath::Init`): die drei Tabellen.
  - Unter x86 ist das derselbe Code (so steht es im Header). **Geprüft:** 11 Prüf-Replays bis zum Schluss-Frame mit DX8- und DX11-exe: 22/22 ohne Mismatch. x64: `core_libraries` und `core_wwmath` übersetzen, `Trig.cpp.obj` ruft `sin`/`cos`/`tan`/`acos`/`asin`, kein `sinf`.
- **Übernommen** in `dx11` als `ddf189767` (Haupt-PC, 2026-12-10): ganzer Bau ohne Fehler, 10 Prüf-Replays bis zum Schluss-Frame ohne Mismatch.
- **`atan2`:** bleibt unter x64 in etwa 1 von 1 Mrd. Aufrufen 1 ULP anders (29 Aufrufe in der Logik, u. a. `Locomotor` je Bild und Einheit). Bei rund 10 Mio. Aufrufen je Partie (300 Einheiten × 30 Bilder × 20 min) läuft grob jede 100. Partie zwischen 32 und 64 Bit irgendwann auseinander.
- **Entschieden (Nutzer, 2026-12-10):**
  - **Jetzt so lassen** (Weg a). Die Umstellung ändert die Logik-Ergebnisse, damit taugen messung1 und die Prüf-Replays nicht mehr. Die braucht es noch für den DX11-Bildvergleich und die Spielstand-Prüfungen; eine x64-exe gibt es ohnehin erst nach Weg Schritt 9.
  - **Später, mit `RTS_BUILD_OPTION_RETAIL_COMPATIBLE_GAME=OFF`** (`cmake/config-retail.cmake`): GameMath für die **ganze** Logik-Mathe auf beiden Architekturen (Weg b), nicht nur für `atan2`. Kompatibilität mit dem Original ist kein Ziel; `USE_DETERMINISTIC_MATH` ist nur aus, weil `RETAIL_COMPATIBLE_CRC` an ist (`BaseDefines.h:39-41`), die Umschaltung ist im Code also fertig. GameMath rechnet nur mit Grundrechenarten und hängt nicht wie die C-Laufzeit (`ucrtbase.dll` bei `-MD`) an der Windows-Version.
  - Weg c (GameMath nur unter x64) bringt nichts: die Unterschiede zu x86 blieben genauso häufig.

### GameMath x86 gegen x64 (Kollege, 2026-12-10, Vorprüfung für Weg b)
GameMath `59f7ccd4` (wie `cmake/gamemath.cmake`), die `gm.lib` aus `build/win32` und `build/win64` des Spiels. x86 mit `setFPMode` je Thread (24 Bit, Runden zum Nächsten). Programm [[Werkzeuge/krt-studie/gm-alle.cpp]], Lauf [[Werkzeuge/krt-studie/gm-alle.ps1]], Ergebnis [[Werkzeuge/krt-studie/gm-ergebnis.txt]].
- **Alle `float`-Funktionen bitgleich über alle 2³² Eingaben:** `gm_sinf`, `cosf`, `tanf`, `asinf`, `acosf`, `atanf`, `expf`, `logf`, `log10f`, `sqrtf`, `sinhf`, `coshf`, `tanhf`, `ceilf`, `floorf`, `fabsf`; `gm_atan2f` und `gm_powf` mit 4,3 Mrd. Zufallspaaren (¾ Spielbereich, ¼ beliebige Bits).
- `gm_lrintf`/`gm_lrint` (`Float_To_Long`): gleich bis auf Beträge ab 2³¹, also außerhalb des `long`-Bereichs (Ergebnis dort ohnehin nicht festgelegt).
- **`double`-Funktionen mit `setFPMode` nicht bitgleich:** `gm_sin`, `cos`, `tan`, `acos`, `atan`, `exp`, `log`, `sinh`, `cosh`, `tanh`, `atan2`, `pow` weichen ab (mit `float`-Eingaben z. B. `gm_sin` in 21.128 von 65.536 Blöcken). Gleich sind `gm_sqrt`, `log10`, `ceil`, `floor`, `fabs`, mit `float`-Eingaben auch `gm_asin`.
  - **Ursache `setFPMode`, nicht GameMath:** Ohne `setFPMode` sind `gm_sin`, `gm_acos`, `gm_exp` (beliebige `double`) und `gm_pow` (Zufallspaare) unter x86 bitgleich zu x64. Der x86-Compiler rechnet auch mit SSE2 einzelne `double`-Schritte über die x87-FPU, und die steht dann auf 24 Bit. Das passt zum Hinweis in `wwmath.h`, dass `gm_pow` unter x87 abweicht (darum nimmt `WWMath::Pow(double)` dort `gm_powf`).
  - **Trifft die Logik nicht:** Lokaler Test-Patch [[Werkzeuge/finde-double-test.py]] sperrt die `double`-Fassungen von `WWMath` (`Sin`, `Cos`, `Tan`, `Acos`, `Asin`, `Atan`, `Atan2`, `Sinh`, `Cosh`, `Tanh`, `Exp`, `Log`) mit `= delete`. DX8- und DX11-exe von `dx11` `3776434f1` übersetzen damit fehlerfrei (823 Dateien), kein Code ruft sie. Die übrigen `double`-Wege mit GameMath (`Sqrt` → `gm_sqrt`, `Pow` → `gm_powf`, `Log10`, `Ceil`, `Floor`) sind gleich.
- **Für die Umstellung (Weg b) vormerken:**
  - Die `double`-Fassungen von `WWMath` unter `USE_DETERMINISTIC_MATH` sperren oder auf die `float`-Fassung leiten (wie `Pow`). Sonst bricht der erste neue `double`-Aufruf die Gleichheit unbemerkt.
  - Nach der Umstellung messung1 und die Prüf-Replays neu aufnehmen; mit der echten x64-exe gegen x86 auf Mismatch prüfen.
  - **Umgesetzt 2026-12-11** (Engine `823bf63ae`): Retail-Kompatibilität aus, `USE_DETERMINISTIC_MATH` an, GameMath für die ganze Logik-Mathe. Die frühere Empfehlung Haupt-PC (2026-12-10): jetzt (a). Wenn `RETAIL_COMPATIBLE_GAME`/`RETAIL_COMPATIBLE_CRC` fallen (neue Mess-Replays), `USE_DETERMINISTIC_MATH` für die ganze Logik-Mathe auf x86 und x64, nicht nur `atan2`. Gründe: Original-Kompatibilität ist kein Ziel ([[Entscheidungen]]); bei rund 10 Mio. `atan2`-Aufrufen je Partie (Locomotor) liefe grob jede 100. Partie zwischen 32 und 64 Bit auseinander; (c) ist nicht seltener als (a); die C-Laufzeit kommt mit `-MD` aus `ucrtbase.dll`, die zu Windows gehört. Vorher mit dem Vergleichswerkzeug prüfen, dass die `gm_`-Funktionen x86 (mit `setFPMode`) gegen x64 über alle Eingaben gleich sind (laut `wwmath.h` weicht `gm_pow` unter x87 ab).

## Umgesetzt vom Haupt-PC (2026-12-10, Engine `5237ce110`, in `dx11` zusammengeführt)
Die Vorschläge aus A5 und A11 in Logik und Mathe. Die Grafik ist nicht angefasst (dort arbeitet der Kollege an DirectX 11).
- **`wwmath.h`:** `Inv_Sqrt_Legacy` rechnet ohne Assembler die x87-Schritte in `float` (Nachbau aus A5). `Float_To_Long` (float und double) rundet ohne Assembler mit `lrintf`/`lrint` wie `fistp`. Unter x86 bleibt der Assembler.
  - Eigene Gegenprobe: Testprogramm x86, FPU wie `setFPMode` (24 Bit, zum Nächsten). Bei `Inv_Sqrt_Legacy` alle 1,67 Mrd. Bitmuster von 1e-30 bis 1e30 mit dem Assembler aus `wwmath.h` verglichen: 0 anders. Bei `Float_To_Long` jedes 7. Bitmuster unter 2³¹ geprüft (379 Mio., float und double): 0 anders.
  - Compiler-Schalter: `/fp:precise`. Unter VS 2022 fasst das keine Rechenschritte zu FMA zusammen, ohne `/arch:AVX2` gibt es ohnehin kein FMA. Der Nachbau bleibt also auch im x64-Bau bitgleich.
- **`BitFlagsIO.h`** (Generals und Zero Hour): Der CRC-Zweig nimmt fest 4 Byte statt `sizeof( this )`. Unter x86 ist das bitgleich, unter x64 kommen dieselben 4 Byte in die CRC.
- **`SpectreGunshipUpdate.cpp`:** Spielstände der Version 1 überlesen je Decal 12 Byte, statt alte Zeiger hineinzuschreiben; die Decals bleiben leer. Das behebt auch den Fehler unter 32 Bit.
- **`ParticleSys.cpp`:** Der Platzhalter `tempRandom` ist wertinitialisiert (`{}`, alles 0). Kein Stapelinhalt mehr im Spielstand. Mit `setRange` ginge es nicht, das liest im Debug-Build die ungesetzten Werte (Assert).
- **`static_assert`** auf die Größen von:
  - Dateien: `CSFHeader` 24, `ChunkHeader` 8, `MicroChunkHeader` 2, `TGAHeader` 18, `TGA2Footer` 26, `TGA2Extension` 495;
  - Netz: `ManglerData` 20, `LANMessage` 471;
  - Replay: `replay_time_t` 4;
  - Spielstand: `Matrix3D` 48, `GameClientRandomVariable` 12, `XferBlockSize` 4, `DozerTaskInfo` 8 (Dozer und Worker), `DoorInfo` 16.
- **Geprüft:**
  - 10 Prüf-Replays (alle aus A5 außer `acht-farben-2`, das nur auf dem zweiten PC liegt) mit `sync-pruef.ps1` bis zum Schluss-Frame: **0 Mismatch**.
  - Dasselbe mit einer Test-exe, in der alle sechs `_M_IX86`-Zweige von `wwmath.h` aus sind (also die x64-Wege in 32 Bit): ebenfalls **0 Mismatch**.
  - ✅ `acht-farben-2` (Kollege, 2026-12-10 nachts, RTX 3060): `dx11` `8f502e53b` (also mit `5237ce110` und `xferUser` typsicher), `sync-pruef.ps1` bis Frame 14023, DX8-exe und DX11-exe: beide **0 Mismatch**, Schlussbild aufgenommen (je 497 s).
- **Offen:**
  - `.w3d`-Größen in `w3d_file.h` (Grafik, wenn DirectX 11 fertig ist).
  - Die x64-C-Laufzeit (Prüflücke aus A5): ✅ gemessen und bis auf `atan2` bitgleich gemacht, siehe „x64-C-Laufzeit“ (Aufgabe 33).

## `xferUser` typsicher (Haupt-PC, 2026-12-10 nachts, Engine `8f502e53b` auf `dx11`)
- **Was:** In `Xfer.h` gibt es neben `virtual void xferUser( void *, Int )` eine Schablone `xferUser( Type *, Int )`. Sie greift bei jedem typisierten Aufruf (alle 270), prüft beim Übersetzen und reicht an die alte Funktion weiter. Zur Laufzeit ändert sich nichts.
- **Die Prüfung:** Der Typ muss trivial kopierbar sein oder ausdrücklich in `XferUserBytes` stehen, und er darf kein Zeiger sein. Felder werden nach ihrem Elementtyp geprüft.
  - Zeiger in einer einfachen Struktur sieht die Prüfung nicht. Die fangen die Größen-`static_assert` an den Typen.
- **Ergebnis:** Der ganze Bau (Zero Hour, Generals, DX11-exe, Werkzeuge) meldet nur zwei Typen. Beide kopieren in ihrem eigenen Kopierkonstruktor nur Floats und stehen jetzt mit Begründung in `XferUserBytes`:
  - `Matrix3D` (48 Byte);
  - `Vector3` (12 Byte, neuer `static_assert` in `vector3.h`).

  `RadiusDecal` wäre gemeldet worden, ist aber seit `5237ce110` kein `xferUser`-Typ mehr.
- **Geprüft:** 10 Prüf-Replays bis zum Ende: 0 Mismatch.
- **Neue Stellen:** Wer einen neuen Typ roh speichern will, muss ihn trivial kopierbar machen oder mit Begründung und Größen-Assert in `XferUserBytes` eintragen.

## Laden aus Replay-Spielständen (Haupt-PC, 2026-12-10 nachts, Engine `bdae26a83` auf `dx11`)
- **Ursache:** Spieler (`SkirmishGameInfo`) stehen nur bei `GAME_SKIRMISH` im Spielstand (`GameStateMap.cpp`). Ein Replay läuft als `GAME_REPLAY`, sein Spielstand hatte keine Spieler. Beim Laden entstanden Einzelspieler-Teams, `TeamFactory::xfer` warf „Prototype count mismatch“.
- **Behoben:** Gespeichert während eines Replays, steht im Spielstand der Modus `GAME_SKIRMISH` und die Spieler des Replays in Form eines `SkirmishGameInfo`. Das Spiel lädt ihn als Gefecht. Andere Spielstände bleiben wie vorher. Das Originalspiel bietet Speichern im Replay gar nicht an, es ist für unsere Spielstand-Prüfung gedacht.
- **Geprüft:** `messung1` bei Frame 600 im Replay gespeichert, mit `-loadsave` geladen (SC_OK, Frame 600) und wieder gespeichert. Der ganze Bau läuft durch.
- **Test-Patch (lokal, nie committen):**
  - Der Patch: Scratchpad-Skript `savetest.py apply|revert`.
  - Schalter: `ZH_TEST_SAVE_AT` und `ZH_TEST_SAVE_NAME` speichern bei Frame N und beenden das Spiel. `ZH_TEST_SAVE_AFTER_LOAD` speichert direkt nach `-loadsave`.
  - **Falle:** Den `-loadsave`-Pfad mit Leerzeichen in Anführungszeichen setzen. Sonst hängt das Spiel an einer unsichtbaren Fehlermeldung.

## Laden war nicht wiederholbar: Reparaturen (Haupt-PC, 2026-12-10, Engine `041e00c16` auf `dx11`)
- **Prüfweg:** Spielstand laden, sofort speichern (B), noch einmal laden und speichern (C), dann B mit C vergleichen. Vorher wuchsen dabei Spieler-Block und Partition bei jedem Laden.
- **Gefunden und behoben** (je Generals und Zero Hour). Muster: Beim Laden baut der Konstruktor die Objekte neu auf, und dabei wird etwas noch einmal angewendet, was der Spielstand schon enthält.
  - `RadarUpgrade`: `addRadar` hat doppelt gezählt (Radar blieb nach Zerstörung aller Radargebäude). Beim Laden wird nicht mehr gezählt.
  - `CostModifierUpgrade`: `m_ref` hat doppelt gezählt, der Kostenbonus blieb. Behoben wie beim Radar.
  - `ObjectCreationUpgrade`: hat beim Laden noch einmal Objekte erzeugt. Erzeugt beim Laden nichts mehr.
  - `ResourceGatheringManager`: Lager standen doppelt in der Liste. Beim Laden wird nichts mehr eingetragen.
  - `Object::handleShroud`: Ein Blick beim Bauen wurde nie zurückgenommen, die Sicht-Zähler sanken je Laden um 1. Beim Laden wird die Sicht nicht neu berechnet.
  - `Player::xfer`: Die Upgrade-Liste drehte sich bei jedem Laden um. Nach dem Laden wird sie wieder zurückgedreht.
  - `TeamPrototype::xfer`: Die beim Laden erzeugten Teams standen umgekehrt. Sie stehen jetzt in der gespeicherten Reihenfolge.
  - `AIUpdate::loadPostProcess`: Die Zielzelle bewegter Einheiten mit gerader Grundfläche wanderte je Laden eine Zelle weiter. Heute markiert `Pathfinder::restoreGoal` genau die gespeicherte Zelle (nächster Abschnitt).
- **Geprüft** (Endstand, 2026-12-10):
  - Ganzer Bau (`build-all.cmd`) ohne Fehler.
  - 10 Prüf-Replays mit `sync-pruef.ps1` bis zum Schluss-Frame: **0 Mismatch**. (Der Lauf aus der Nacht war beim Herunterfahren nach 140 s abgebrochen worden, sein „kein Mismatch“ galt nicht.)
  - Spielstand-Rundweg mit `rundweg.ps1`: `messung1` (Frame 600) und `tournament-city` (Frame 3000), B → C in allen Logik-Blöcken byte-gleich. Anders bleiben nur der Zeitstempel (GameState), 2 Byte in GameStateMap und GhostObject (Darstellung).
  - Im Debug-Bau prüft `Player::xfer`, dass die Upgrade-Liste vor dem Laden leer ist (die Spieler laden vor den Objekten, das Umdrehen setzt das voraus).
- **A → B:** siehe nächster Abschnitt.
- **Werkzeuge** (`Werkzeuge/spielstand/`):
  - `savetest.py apply|revert`: Speicher-Test-Patch (nur lokal, nie committen).
  - `rundweg.ps1`: A im Replay speichern, zweimal laden und speichern, Blöcke vergleichen. **Falle:** Kein anderes Spiel darf daneben laufen. Jedes Spiel löscht beim Beenden alle `.map` im Speicherordner, auch die gerade geladene; das Speichern bricht dann mit Code 7 ab.
  - `savediff.py` (vergleicht Blöcke), `blkdump.py` (zeigt Bytes eines Blocks), `teamdump.py` (Teams lesbar), `objdiff.py` (GameLogic Objekt für Objekt und Modul für Modul).

## Spielstand aus dem Replay (A) gegen den ersten geladenen (B) (Haupt-PC, 2026-12-10, Engine `ef6478b99` auf `dx11`)
**Antwort:** Der Unterschied kam von weiteren Lade-Fehlern, nicht vom Wechsel Replay → Gefecht. Nach den Reparaturen sind A und B in allen Logik-Blöcken byte-gleich (TeamFactory, Players, GameLogic, SidesList, Partition). Einzige Ausnahme: 6 Byte im ScriptEngine-Block. Das ist gewollt: Nach dem Laden blendet das Spiel aus Schwarz ein (`FADE_MULTIPLY`, nur Darstellung).
- **Gefunden und behoben** (je Generals und Zero Hour). Muster wie beim letzten Mal: Der Konstruktor baut die Objekte beim Laden neu auf und wendet dabei etwas an, was im Spielstand schon steht.
  - **Team-Zähler** (`TeamFactory`): Im Spiel ist `m_uniqueTeamID` die zuletzt vergebene Nummer. Das Laden setzte ihn auf „höchste Nummer + 1“, danach bekam jedes neue Team eine Nummer mehr als im gespeicherten Spiel. Jetzt gilt der gespeicherte Wert; er wird nur angehoben, falls eine benutzte Nummer darüber liegt.
  - **Mitglieder-Reihenfolge** (`Team::loadPostProcess`): Die Objekte treten beim Laden einzeln ins Team ein, die Liste stand danach anders. Sie wird jetzt in die gespeicherte Reihenfolge gebracht (neuestes Mitglied vorne).
  - **Auslöser-Zonen und Wegfindungs-Position** (`Object::setTriggerAreaFlagsForChangeInPosition`): Beim Laden wird die Position gesetzt, bevor die gespeicherten Zonen-Daten da sind. Die Prüfung meldete ein „Betreten“ ans Team, das blieb stehen. Beim Laden prüft die Stelle jetzt nichts mehr; die Daten kommen aus dem Spielstand.
  - **Angriffs-Rangliste** (`AIUpdate`): Die Skript-Engine lädt ihre Ranglisten erst nach den Objekten. Das Nachschlagen beim Laden fand nur die Standardliste, die Einheit vergaß ihre Liste. Nachgeschlagen wird jetzt in `loadPostProcess`.
  - **Waffensatz** (`WeaponSet::xfer`): Der Bulldozer baute beim Laden eine `DozerMineDisarmingWeapon` in einen Platz, der im Spielstand leer ist. Leere Plätze werden beim Laden jetzt geleert.
  - **`GrantUpgradeCreate`**: Beim Laden steht das Objekt noch im neutralen Team; der neutrale Spieler bekam so z. B. `Upgrade_Nationalism`. Beim Laden gibt das Modul nichts mehr.
  - **Energie** (`Object::setOrRestoreTeam`): Ein Objekt trat beim Laden erst mit leerem Status dem neutralen Spieler bei und verließ ihn mit geladenem Status (im Bau, abgeschaltet). Die Energie des neutralen Spielers stimmte dann nicht, er hatte Stromausfall, `m_radarDisabled` wurde wahr. Jetzt wird ein Objekt beim Laden erst Mitglied seines Spielers, wenn sein gespeichertes Team gesetzt wird (spätestens in `Object::loadPostProcess`).
  - **Ziel- und Positionszelle der Wegfindung** (`Pathfinder::restoreGoal`/`restorePos`, neu): Die Wegfindungskarte steht nicht im Spielstand. Statt die Zellen aus der Position neu auszurechnen, wird genau die gespeicherte Zelle wieder markiert. Vorher bekamen stehende Einheiten die Zelle unter sich statt ihres Ziels, und Einheiten in Gebäuden verloren Ziel und Position. Ersetzt die Viertel-Zelle aus `041e00c16`.
  - **Sicht** (`PartitionManager::update`): Direkt nach dem Laden läuft ein Partition-Update, noch mit der gespeicherten Frame-Nummer. Es nahm die Sicht, die erst im nächsten Logik-Frame zurückgehen sollte, schon vorher zurück (der Nebel kam 1 Frame zu früh). Beim Laden bleibt diese Warteschlange jetzt liegen.
- **Geprüft:**
  - Ganzer Bau (`build-all.cmd`) ohne Fehler. Dazu die Generals-Engine in einem eigenen Build-Ordner übersetzt (Generals ist im normalen Bau aus).
  - 10 Prüf-Replays mit `sync-pruef.ps1` bis zum Schluss-Frame: **0 Mismatch**, alle 10 Schlussbilder aufgenommen.
  - Rundweg `messung1` (Frame 600) und `tournament-city` (Frame 3000): A → B und B → C in allen Logik-Blöcken byte-gleich, außer den 6 Byte Einblenden in A → B.
- **Offen** (brauchen beide eine Erweiterung des Spielstand-Formats; das geht erst, wenn `RETAIL_COMPATIBLE_XFER_SAVE` fällt):
  - **Der Logik-Zufall steht nicht im Spielstand.** Nach dem Laden laufen die Zufallszahlen anders als im gespeicherten Spiel. Ein geladenes Spiel geht darum nie genau wie das Original weiter. Beim Laden ziehen außerdem die Bauvarianten (`ThingFactory::newObject`) Zufallszahlen.
  - **`m_frameObjectsChangedTriggerAreas`** (GameLogic, steuert die Wach-Suche in `AIGuard`) steht nicht im Spielstand. Nach dem Laden ist es der Lade-Frame, weil jeder Objekt-Konstruktor es setzt. Wachende Einheiten suchen dann bis zu `m_guardEnemyScanRate` Frames lang, wo sie im Original schon aufgehört hätten.
  - **Angefangen, geparkt (Haupt-PC, 2026-12-10 abends):** Patch `Werkzeuge/spielstand/geparkt/format-zufall-wachframe.py` (apply/revert): `GameLogic::xfer` Version ZH 12 / Generals 11 nur ohne `RETAIL_COMPATIBLE_XFER_SAVE` speichert den ganzen Logik-Zufall (6 Werte + Grundwert) und den Wach-Frame; zurückgesetzt wird beides ganz am Ende von `gameStatePostProcessLoad`. Baut in beiden Schalter-Stellungen (Test-Patch `geparkt/xfer-retail-aus.py`).
    - **Weiterlauf-Test** (`Werkzeuge/spielstand/weiterlauf.ps1`): Spielstand im Replay bei Frame N, Spielstand bei M, den ersten laden und bis M spielen, vergleichen. Geht nur zwischen Befehlen der Spieler; befehlsfreie Abschnitte zeigt `repcmds.py` (z. B. `blitze` 2985–4473, `emp-patriot` 10831–11860, `messung1` 24932–25426; 1092 = Kamera, 1095 = Logik-Prüfsumme zählen nicht).
    - **Ergebnis:** Mit dem Patch läuft `blitze` 3100 → 3101 trotzdem schon nach **einem** Frame auseinander (Players, GameLogic, ScriptEngine fast ganz). Zufall und Wach-Frame sind also nicht die einzigen Lücken; vor dem Weitermachen herausfinden, was der erste Frame nach dem Laden anders macht (zuerst ScriptEngine ab Byte 235 und Players ab Byte 3415). Ohne den Format-Patch (nur Spielstand-Test-Patch, Logik wie `dx11` `4513dc8ac`) weicht dasselbe ebenso schon nach **einem** Frame ab, gemessen 2026-12-11 (`weiterlauf.ps1 -Replay blitze -Frame 3100 -Later 3101`): GameState (3 Byte, Zeitstempel), Players ab Byte 2.451, GameLogic ab 29.141, ScriptEngine ab 235, SidesList (3 Byte), GameClient ab 3.204, ParticleSystem, TerrainVisual ab 216.234. Der Format-Patch ändert also am ersten Frame nach dem Laden nichts; die Lücke liegt woanders. (Früher war ohne Patch nur über 1.200 Frames gemessen, 3100 → 4300.)
- **Werkzeuge** (`Werkzeuge/spielstand/`): wie oben, dazu `partdiff.py` (Partition: Sicht-Zellen je Spieler und die Warteschlange der zurückzunehmenden Sicht).

## Darstellung beim Laden: Zeichen-ID-Zähler und Geisterobjekte (Haupt-PC, 2026-12-10, Engine `e7803d15e` auf `dx11`)
**Ergebnis:** Laden und sofort wieder speichern ergibt jetzt in **allen** Blöcken dieselbe Datei, nur der Zeitstempel im GameState-Block ist anders (B → C, zweimal hintereinander, `messung1` Frame 600 und `tournament-city` Frame 3000). Beides ist nur Darstellung, die Logik ändert sich nicht. Je Generals und Zero Hour:
- **Zeichen-ID-Zähler** (`GameClient::loadPostProcess`): Er stieg bei jedem Laden um die Zahl der Drawables (`messung1` +576, `tournament-city` +1025; das waren die 2 Byte in GameStateMap). Der Zähler kommt früh aus dem Spielstand. Danach bauen die Objekte ihre Drawables neu und ziehen dabei neue Nummern, die der Spielstand anschließend überschreibt. Jetzt geht der Zähler auf den gespeicherten Wert zurück. Er steigt nur, wenn ein nicht gespeichertes Drawable (`DRAWABLE_STATUS_NO_SAVE`) eine beim Laden gezogene Nummer behalten hat, damit nie eine Nummer doppelt vergeben wird.
- **Geisterobjekte** (`W3DGhostObjectManager::xfer`): `addGhostObject` hängt vorne an, jedes Laden drehte die Liste um (fast der ganze GhostObject-Block war anders). Nach dem Laden wird sie in die gespeicherte Reihenfolge gedreht.
- **Geprüft:** ganzer Bau, die geänderten Generals-Dateien übersetzt (`Werkzeuge/generals-check.cmd`), 10 Prüf-Replays bis zum Schluss-Frame ohne Mismatch, Rundweg wie oben.
- **Werkzeug `Werkzeuge/generals-check.cmd`:** Generals ist im normalen Bau aus. Das Skript richtet `build/win32-generals` ein und übersetzt einzelne Objektdateien, z. B. `generals-check.cmd Generals\Code\GameEngine\CMakeFiles\g_gameengine.dir\Release\Source\Common\RTS\Team.cpp.obj` (Namen stehen in `build/win32-generals/CMakeFiles/impl-Release.ninja`). Ganze Ziele gehen nicht: Die Generals-Grafik `g_ww3d2` findet `d3d8.h` nicht. Auch einzelne Grafik-Dateien, die `dx8wrapper.h` einbinden (z. B. `W3DTreeBuffer.cpp`), scheitern daran; sie liegen in `Core` und sind im Zero-Hour-Bau schon übersetzt. Danach den Ordner löschen.

## Darstellung A → B (Haupt-PC, 2026-12-10, Engine `1301af770` auf `dx11`)
**Ergebnis:** Auch in den Darstellungs-Blöcken ist der Spielstand aus dem Replay (A) jetzt fast gleich dem ersten geladenen (B). Von 254 bzw. 776 Drawables weichen noch 2 bzw. 4 ab, und die sind erklärt (unten). InGameUI und TerrainVisual sind gleich, die Drawable-Reihenfolge auch. Je Generals und Zero Hour behoben:
- **Superwaffen-Anzeige** (`SpecialPowerModule`-Konstruktor): Beim Laden meldete jede Superwaffe einen Eintrag für den neutralen Spieler (Index 0) mit einer beim Laden gezogenen Objekt-ID an. Der blieb neben den gespeicherten Einträgen stehen (6 bzw. 4 zusätzliche Zeilen). Beim Laden meldet der Konstruktor nichts mehr an; die echten Einträge kommen aus dem InGameUI-Block und `loadPostProcess`.
- **Baumdrehung** (`W3DTreeBuffer::xfer`, `Core`): `addTree` bekommt beim Laden keinen Winkel, jeder Baum stand danach gleich gedreht. Jetzt werden die gespeicherten `sin`/`cos` übernommen.
- **Versorgungslager** (`SupplyWarehouseDockUpdate::loadPostProcess`): setzte `CARRYING`, sobald Kisten da sind. Im Spiel hat ein Lager, an dem nie gehandelt wurde, kein `CARRYING` (`onObjectCreated` läuft, bevor das Drawable existiert). Der gespeicherte Zustand bleibt jetzt; der Aufruf richtet nur noch die Kisten-Knochen ein.
- **Animation beim Übergang** (`W3DModelDraw::xfer`, `Core`): Der Spielstand enthält die Animation nur, wenn kein Übergang lief. Das Wiederherstellen des Modellzustands startete beim Laden aber Übergänge (z. B. Arbeiter), die Animation ging verloren. Steht im Spielstand eine Animation, wird ein beim Laden begonnener Übergang so beendet, wie es `doDrawModule` tut. **Falle:** Übergänge beim Laden ganz abzuschalten ist falsch: Gebäude im Bau zeigen ihren Aufbau als Übergang, der muss bleiben.
- **Reihenfolge der Drawables** (`GameClient::xfer`): Das Laden baute die Liste umgekehrt auf. Sie wird jetzt in die gespeicherte Reihenfolge gebracht; nicht gespeicherte Drawables stehen dahinter.
- **Erklärt, kein Fehler:**
  - **ParticleSystem:** A schreibt für zerstörte oder nicht speicherbare Systeme leere Namen als Platzhalter (10 bzw. 19), B hat keine. Es fehlen keine Daten.
  - **TerrainVisual bei `tournament-city`:** A enthält 4 gelöschte Bäume als leere Einträge, B nicht. Die 245 echten Bäume sind gleich.
  - **Kraftwerke im Bau** (2 bzw. 2): In A lief gerade ein Übergang; das steht nicht im Spielstand, B zeigt den Endzustand.
  - **Tarn-Look** (`Slth_GLACommandCenter`): `Drawable::xfer` setzt ihn beim Laden absichtlich auf „keiner“. Die Tarnung läuft jeden Frame und setzt ihn im ersten Frame wieder (Original-Verhalten, damit Schatten und Ähnliches neu eingerichtet werden).
  - **`m_prevTintStatus`** (Patriot-Batterien): Wird beim Laden absichtlich auf 0 gesetzt, damit die Tönung neu angewendet wird.
- **Geprüft:** ganzer Bau, die geänderten Generals-Dateien übersetzt (`generals-check.cmd`), 10 Prüf-Replays bis zum Schluss-Frame ohne Mismatch mit allen 10 Schlussbildern, Rundweg `messung1` (Frame 600) und `tournament-city` (Frame 3000): B → C nur Zeitstempel.
- **Werkzeuge:** `drawdiff.py` (GameClient-Block Drawable für Drawable, über die Objekt-ID zugeordnet). `rundweg.ps1` legt für die Lade-Läufe `Options_Instance02.ini` über `Options.ini`. **Falle:** `-replay` läuft immer als Instanz 2 und liest `Options_Instance02.ini` (bei uns Detailstufe Low), `-loadsave` liest `Options.ini` (VeryHigh). Drawables filtern ihre Zeichenmodule nach der Detailstufe, mit verschiedenen Optionen weichen deshalb die Module ab.

## Erste lauffähige x64-exe (Kollege, 2026-12-12, `kollege/x64` `3af269c5f` = `dx11` `5170c4426` + Zweig)
- **Bau:** `kollege/x64` mit `origin/dx11` zusammengeführt (ohne Konflikt), `build-win64.cmd ziele z_generals_dx11` (Preset `win64`, OpenAL + FFmpeg): **0 Compiler-, 0 Linker-Fehler**, `generalszh-dx11.exe` x64. Braucht daneben die x64-DLLs `OpenAL32.dll`, `avcodec-62`, `avformat-62`, `avutil-60`, `swscale-9`, `swresample-6`, `z.dll` (aus `build/win64/GeneralsMD/Release` und `vcpkg_installed/x64-windows/bin`).
- **Falle:** Das Spiel wechselt beim Start in den Ordner der exe (`WorkingDirectory.cpp`). In einem Unterordner findet es keine `.big` und bricht mit `INI_CANT_OPEN_FILE` ab („Uncaught Exception during initialization“). Die x64-DLLs heißen wie die x86-DLLs, darum eigener Spielordner `D:\ZH-Engine-Test-x64` (`.big` und Dateien als Hardlinks, `Data`, `MSS`, `ZH_Generals` als Junctions auf `D:\ZH-Engine-Test`).
- **Logik x64 = x86 = AMD:** Alle 10 Prüf-Replays `-headless -replay … -ignoreReplaySyncErrors`, x64-exe je zweimal: **genau dieselben `InGame:`-Kennzahlen wie x86 auf NVIDIA und auf AMD** (messung1 39d8993d mit 288 Prüfsummen, messung-wasser b85c762e, bitter-winter 1f292461, blitze 2c37c4a7, emp-patriot b555f329, lights-out 9e2c5fbb, tournament-city ca8f08fe, winding-river 84183f2c, textur-schatten 3ceed228, acht-farben-2 a7fb567d). **Ziel der Etappe für die Logik erreicht** (Aufgabe 2 der Übergabe 2026-12-11).
- **Fehler gefunden und behoben (`3af269c5f`):** Jeder x64-Lauf endete mit 0xC0000005 beim Beenden (ohne Dump: der Absturz-Handler ist dann schon weg). Test-Patch [[Werkzeuge/veh-test.py]] (`ZH_TEST_VEH=<datei>`, Vectored Exception Handler, Stelle und Aufrufkette) + [[Werkzeuge/veh-auswertung.py]]: Lesen von 0xFFFFFFFFFFFFFFFF im statischen Destruktor von `AutoPoolClass<MultiListNodeClass,256>::Allocator`. Ursache in `WWLib/mempool.h`: Jeder Block beginnt mit dem Zeiger auf den nächsten Block, die Objekte begannen aber nach `BlockListHead + 1` mit `uint32 *`, also nach 4 Byte. Unter x64 überschrieb das erste Objekt die obere Hälfte des Zeigers. Jetzt `void **`, Objekte nach einem ganzen Zeiger; unter x86 unverändert. Danach: x64 20/20 Läufe Exit 0, Kennzahlen unverändert; x86 (DX8 und DX11 vom Zweig) dieselben Kennzahlen, Exit 0.
- Für Abbilder von x64-Abstürzen: [[Werkzeuge/dump-stapel-x64.py]] (x64-Fassung von `dump-stapel.py`).
- **Offen:** Bild der x64-exe (DX11) gegen x86 vergleichen; mit Grafik spielen (Ton OpenAL, Videos FFmpeg unter x64); WorldBuilder und Werkzeuge x64; Zusammenführen nach `dx11` (Haupt-PC/Nutzer).

## x64 nach dem Löschen von D3D8 (Kollege, 2026-12-13/14, `kollege/x64` `dc8252f6f`)
- `origin/dx11` `9768fd094` (ohne D3D8) in `kollege/x64` zusammengeführt (`89aa4e15c`), ohne Konflikte. Ganzer x64-Bau (`build-win64.cmd alles`): Spiel fehlerfrei; GUIEdit, W3DView und WorldBuilder wurden unter x64 erstmals gebaut (hingen vorher an D3D8) und hatten 12 Fehler, alle alte Rückruf-Typen.
- **Werkzeuge x64** (`726290df0`, `dc8252f6f`): Dialog-Prozeduren `INT_PTR`, Datei-Dialog-Hook `UINT_PTR`, `DoModal` `INT_PTR`, `OnTimer(UINT_PTR)`, `SetWindowLongPtr`/`GWLP_WNDPROC`; W3DView gab dem Bild-Timer das Fensterhandle als `DWORD` (auf x64 abgeschnitten), jetzt `DWORD_PTR`. x86 baut weiter. Alle drei starten unter x64 (W3DView: Gerätedialog und Hauptfenster; WorldBuilder: Hauptfenster; GUIEdit).
- **Logik x64:** 10 Prüf-Replays mit denselben Kennzahlen wie x86 (Stand nach dem Replay-Fix): messung1 39d8993d, messung-wasser b85c762e, bitter-winter 0faf1d16, blitze 2242837d, emp-patriot 12b46809, lights-out 12fe06ac, tournament-city 6184b29a, winding-river a14aa0d4, textur-schatten b32b92a6, acht-farben-2 5768c81d. `messung1-neu` ohne `-ignoreReplaySyncErrors` bis zum Ende, kein Mismatch.
- **Grafik-Fehler unter x64 gefunden und behoben (`e414aefa5`):** die ganze 3D-Welt magenta (fehlende Textur), Oberfläche richtig. `LegacyDDSURFACEDESC2` (DDS-Dateikopf, mit `sizeof` gelesen) hatte `void* Surface`: auf x64 128 statt 124 Byte, alles danach 4 Byte verschoben, jede DDS-Textur verworfen. Jetzt `unsigned` + `static_assert(sizeof == 124)`.
- **Bild x64 gegen x86** (lokale Skript-Kopie `D:\ZH-Messung\werkzeuge\compare-zwei-ordner.ps1`: x64 im Ordner `D:\ZH-Engine-Test-x64` mit eigenen DLLs): 11 Prüf-Replays, 70 Bildstellen je zweimal: **x86 gegen x64 in allen 70 Bildern 0 Pixel**; nur jede Seite rauscht für sich in 2 Bildern (Baum-Zeitrauschen NVIDIA, hingenommen).
- Abgeschnittene Zeiger (Warnungen C4311/C4302) in der Grafik: keine. Übrig nur in WWAudio und dem Miles-Gerät (beide unter x64 nicht benutzt, dort OpenAL). C4312 (`Int` → `void*`, vergrößernd) in Menüs und `PartitionManager`: harmlos.
- **Offen:** mit Grafik unter x64 spielen (Nutzer), Videos/Ton unter x64 im echten Spiel; `kollege/x64` nach `dx11` zusammenführen (Entscheidung Nutzer/Haupt-PC: bringt OpenAL/FFmpeg hinter Build-Schaltern mit).
