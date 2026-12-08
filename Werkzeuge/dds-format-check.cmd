@echo off
cd /d %~dp0
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul 2>nul
set E=C:\Users\tanki\Desktop\ZH-Engine
cl /nologo /TP /O2 /Ob2 /DNDEBUG /DBUILD_WITH_D3D8 /DRTS_RELEASE /DRTS_ZEROHOUR=1 /D_CRT_NONSTDC_NO_WARNINGS /D_CRT_SECURE_NO_WARNINGS /DWIN32 /D_WINDOWS /EHsc /std:c++20 /Zc:__cplusplus -I%E%\build\win32\_deps\gamemath-src\include -I%E%\GeneralsMD\Code\Libraries\Source\WWVegas\WW3D2 -I%E%\Core\Libraries\Source\WWVegas\WW3D2 -I%E%\GeneralsMD\Code\Libraries\Source\WWVegas -I%E%\Core\Libraries\Source\WWVegas -I%E%\build\win32\_deps\dx8-src -I%E%\Core\Libraries\Source\Lib\Include -I%E%\Dependencies\Precompiled -I%E%\Core\Libraries\Source\profile\Include -I%E%\Dependencies\Utility /FIPrecompiled/BasePrecomp.h /FIPrecompiled/precompiled.h check.cpp %E%\Core\Libraries\Source\WWVegas\WW3D2\formconv.cpp /Fe:check.exe
