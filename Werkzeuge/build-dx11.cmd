@echo off
rem B13: dx11-Stand im Worktree D:\ZH-Messung\wt-dx11 bauen (beide exes)
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d D:\ZH-Messung\wt-dx11
if not exist build\win32\CMakeCache.txt cmake --preset win32
cmake --build build\win32 --config Release --target z_generals z_generals_dx11
