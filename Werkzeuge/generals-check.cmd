@echo off
rem Kontrolle: einzelne Generals-Dateien uebersetzen (Generals ist im normalen Bau aus). Danach build\win32-generals loeschen.
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul 2>&1
cd /d C:\Users\tanki\Desktop\ZH-Engine
set D=C:/Users/tanki/Desktop/ZH-Engine/build/win32/_deps
if not exist build\win32-generals\CMakeCache.txt cmake --preset win32 -B build/win32-generals -DRTS_BUILD_GENERALS=ON -DRTS_BUILD_ZEROHOUR=OFF -DRTS_BUILD_OPTION_TESTS=OFF -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_SOURCE_DIR_DX8=%D%/dx8-src -DFETCHCONTENT_SOURCE_DIR_GAMEMATH=%D%/gamemath-src -DFETCHCONTENT_SOURCE_DIR_GAMESPY=%D%/gamespy-src -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=%D%/googletest-src -DFETCHCONTENT_SOURCE_DIR_LZHL=%D%/lzhl-src -DFETCHCONTENT_SOURCE_DIR_STB=%D%/stb-src > C:\Users\tanki\ZH-Engine-Test\generals-check.log 2>&1
if errorlevel 1 exit /b 1
cd build\win32-generals
if "%~1"=="" exit /b 0
ninja -f build-Release.ninja %* >> C:\Users\tanki\ZH-Engine-Test\generals-check.log 2>&1
exit /b %ERRORLEVEL%
