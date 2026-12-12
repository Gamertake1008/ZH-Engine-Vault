@echo off
rem x86-Bau einzelner Ziele im Haupt-Repo (Zweig kollege/x64), build\win32
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d C:\Users\leonh\ZH-Engine
cmake --build build\win32 --config Release --target %*
