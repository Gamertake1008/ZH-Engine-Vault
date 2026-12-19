@echo off
rem Kollege 2026-12-16: Etappe 3b im Worktree D:\ZH-Messung\wt-wege (Zweig kollege/grafik-3b) bauen, x64 win64 (wie der Judgement-Launcher verteilt).
rem  build-3b-x64.cmd            Spiel-exe (z_generals)
rem  build-3b-x64.cmd <ziele...> diese Ziele
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d D:\ZH-Messung\wt-wege
if not exist build\win64\CMakeCache.txt cmake --preset win64 || exit /b 1
if "%1"=="" (cmake --build build\win64 --config Release --target z_generals) else (cmake --build build\win64 --config Release --target %*)
