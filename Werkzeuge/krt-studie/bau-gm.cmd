@echo off
cd /d D:\ZH-Messung\werkzeuge\krt-studie
set GMI=C:\Users\leonh\ZH-Engine\build\win32\_deps\gamemath-src\include
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul 2>nul
cl /nologo /DWIN32 /D_WINDOWS /EHsc /O2 /Ob2 /DNDEBUG -std:c++20 -MD /I"%GMI%" gm-alle.cpp /Fe:gm-x86.exe /Fo:gm-x86.obj /link C:\Users\leonh\ZH-Engine\build\win32\_deps\gamemath-build\Release\gm.lib || exit /b 1
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cl /nologo /DWIN32 /D_WINDOWS /EHsc /O2 /Ob2 /DNDEBUG -std:c++20 -MD /I"%GMI%" gm-alle.cpp /Fe:gm-x64.exe /Fo:gm-x64.obj /link C:\Users\leonh\ZH-Engine\build\win64\_deps\gamemath-build\Release\gm.lib || exit /b 1
