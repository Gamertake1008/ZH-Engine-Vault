@echo off
rem Kollege 2026-12-16: Verteil-exe aus D:\ZH-Messung\wt-wege MIT Launcher-Sperre (game.secret), eigener Bauordner build\win64-release.
rem Nach Anleitung-Veroeffentlichen.md (Vault). Test-exes kommen weiter aus build\win64 (ohne Sperre).
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
set VCPKG_ROOT=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\vcpkg
cd /d D:\ZH-Messung\wt-wege
cmake --preset win64 -B build\win64-release -DRTS_LAUNCHER_SECRET_FILE=C:\Users\leonh\judgement-schluessel\game.secret || exit /b 1
cmake --build build\win64-release --config Release --target z_generals
