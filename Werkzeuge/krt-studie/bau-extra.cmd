@echo off
cd /d D:\ZH-Messung\werkzeuge\krt-studie
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul 2>nul
cl /nologo /DWIN32 /D_WINDOWS /EHsc /O2 /Ob2 /DNDEBUG -std:c++20 -MD krt-extra.cpp /Fe:extra-x86.exe /Fo:extra-x86.obj || exit /b 1
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cl /nologo /DWIN32 /D_WINDOWS /EHsc /O2 /Ob2 /DNDEBUG -std:c++20 -MD krt-extra.cpp /Fe:extra-x64.exe /Fo:extra-x64.obj || exit /b 1
