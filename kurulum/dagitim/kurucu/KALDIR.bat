@echo off
rem NewWorld kopyasini kaldirir / removes the NewWorld copy. Ozgun oyuna dokunmaz.
setlocal DisableDelayedExpansion
cd /d "%SystemRoot%"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0araclar\kur.ps1" -Kaldir -Hedef "%~dp0."
set "KOD=%ERRORLEVEL%"
echo.
if not defined NW_BEKLEME pause
if not "%KOD%"=="0" exit /b %KOD%
rem Son satir: betik kendini, bos kaldiysa klasoru de siler. Satir bastan okundugu icin dosya silinince hata vermez.
(goto) 2>nul & del /q "%~f0" & rd "%~dp0." 2>nul
