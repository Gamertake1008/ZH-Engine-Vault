@echo off
rem 6g8: Profil-Build (Tracy) im Worktree D:\ZH-Messung\wt-dx11 (beide exes)
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d D:\ZH-Messung\wt-dx11
if not exist build\win32-profile\CMakeCache.txt cmake --preset win32-profile
cmake --build build\win32-profile --config Release --target z_generals z_generals_dx11
