@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d D:\ZH-Messung\wt-dx11
cmake --preset win32-profile
