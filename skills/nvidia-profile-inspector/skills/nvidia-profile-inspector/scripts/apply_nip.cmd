@echo off
rem Back up, merge-import a .nip, and export again. Run elevated (UAC).
rem Usage: apply_nip.cmd "<nvidiaProfileInspector.exe>" "<file.nip>" "<log file>"
if "%~3"=="" (
  echo usage: apply_nip.cmd "npi.exe" "file.nip" "log.txt"
  exit /b 2
)
set "NPI=%~1"
set "NIP=%~2"
set "LOG=%~3"
echo started %date% %time% > "%LOG%"
"%NPI%" -exportCustomized >> "%LOG%" 2>&1
echo backup rc=%errorlevel% >> "%LOG%"
"%NPI%" -silentImport -mergeImport "%NIP%" >> "%LOG%" 2>&1
echo import rc=%errorlevel% >> "%LOG%"
rem exports are named to the second; wait so the verification export gets a new name
timeout /t 2 /nobreak >nul
"%NPI%" -exportCustomized >> "%LOG%" 2>&1
echo verify rc=%errorlevel% >> "%LOG%"
