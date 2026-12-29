@echo off
rem Zero Hour NewWorld: ayri kopyayi, ayri ayar ve kayit klasoruyle acar.
rem -rk7 olmadan generals.exe resmi baslaticiyi acar.
setlocal DisableDelayedExpansion
set "KOK=%~dp0"
set "OYUN=%~dp0oyun"
set "ZH_USER_DATA_DIR=%~dp0veri"
if not exist "%KOK%kurulum-tamam.txt" goto :yarim
if not exist "%OYUN%\generals.exe" goto :yarim
"%SystemRoot%\System32\tasklist.exe" /fi "imagename eq generals.exe" /nh 2>nul | "%SystemRoot%\System32\find.exe" /i "generals.exe" >nul
if not errorlevel 1 goto :acik
rem Gorev sesleri oyunun metin dilini izler; ses yoksa hicbir sey yapmaz.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%KOK%araclar\ses-dili.ps1" -Hedef "%OYUN%" -Sessiz >nul 2>&1
start "" /d "%OYUN%" "%OYUN%\generals.exe" -rk7
exit /b 0

:yarim
echo NewWorld kurulumu tamamlanmamis ya da generals.exe silinmis. KUR.bat dosyasini yeniden calistirin.
echo NewWorld is not fully installed, or generals.exe was removed. Run KUR.bat again.
pause
exit /b 1

:acik
echo Zero Hour zaten acik. Once onu kapatin.
echo Zero Hour is already running. Close it first.
pause
exit /b 1
