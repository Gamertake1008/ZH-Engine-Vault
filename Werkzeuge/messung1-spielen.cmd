@echo off
rem Neues Mess-Replay messung1 aufnehmen (Weg Schritt 9). Exe = dx11 5170c4426 (Retail aus).
rem Spielen: Gefecht auf "Twilight Flame", du + 7 KI auf Schwer (3 in deinem Team, 4 dagegen), 10-12 Minuten.
rem Danach: Spiel normal beenden (Replay wird als "Letztes Replay" gespeichert), dann messung1-pruefen.cmd starten.
cd /d D:\ZH-Engine-Test
tasklist | find /i "generalszh" >nul && (echo Es laeuft schon ein Spiel. Erst beenden. & pause & exit /b 1)
start "" generalszh-messung-dx11.exe
