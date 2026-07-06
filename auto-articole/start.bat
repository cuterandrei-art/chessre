@echo off
REM Porneste panoul de aprobare pentru Windows. Dublu-click pe acest fisier.
cd /d "%~dp0"

if not exist .venv (
  echo Nu am gasit .venv. Ruleaza intai setup.bat (dublu-click).
  pause
  exit /b 1
)

echo.
echo Pornesc panoul. Deschide in browser:  http://localhost:8000
echo Opreste cu Ctrl+C sau inchizand fereastra.
echo.
call .venv\Scripts\autoart-web.exe
pause
