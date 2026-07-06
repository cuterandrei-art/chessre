@echo off
REM ===== PORNESTE auto-articole (Windows) =====
REM Dublu-click pe acest fisier. La prima pornire instaleaza singur, apoi doar
REM porneste. Cheia o adaugi in browser, la pagina ⚙ Setari.
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo Nu am gasit Python. Descarca-l de la https://www.python.org/downloads/
  echo si bifeaza "Add Python to PATH", apoi ruleaza din nou acest fisier.
  echo.
  pause
  exit /b 1
)

if not exist .venv (
  echo.
  echo Prima pornire: instalez tot ce trebuie... (dureaza 1-2 minute, o singura data)
  python -m venv .venv
  call .venv\Scripts\python.exe -m pip install --quiet --upgrade pip
  call .venv\Scripts\pip.exe install --quiet -e ".[web]"
)

if not exist config.yaml copy config.example.yaml config.yaml >nul
if not exist .env copy .env.example .env >nul

echo.
echo Pornesc panoul. Se deschide singur in browser: http://localhost:8000
echo (Prima data: apasa "Setari" si lipeste cheia Anthropic.)
echo Opreste inchizand aceasta fereastra.
echo.
call .venv\Scripts\autoart-web.exe
pause
