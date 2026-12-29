@echo off
rem NewWorld kurucusu / installer. Yonetici izni gerekmez / no administrator rights needed.
setlocal DisableDelayedExpansion
title NewWorld
if not exist "%~dp0dosyalar\kur.ps1" goto :cikar
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0dosyalar\kur.ps1" %*
set "KOD=%ERRORLEVEL%"
echo.
if not defined NW_BEKLEME pause
exit /b %KOD%

:cikar
echo Once zip dosyasinin TAMAMINI bir klasore cikarin, sonra oradaki KUR.bat dosyasini acin.
echo Extract the WHOLE zip into a folder first, then run KUR.bat from there.
if not defined NW_BEKLEME pause
exit /b 1
