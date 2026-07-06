@echo off
REM Instalare pentru Windows. Dublu-click pe acest fisier.
setlocal
cd /d "%~dp0"
echo === auto-articole: instalare ===

where python >nul 2>nul
if errorlevel 1 (
  echo EROARE: nu am gasit Python. Instaleaza Python 3.10+ de la
  echo https://www.python.org/downloads/ si bifeaza "Add Python to PATH".
  pause
  exit /b 1
)

if not exist .venv (
  echo -^> Creez mediul virtual...
  python -m venv .venv
)
echo -^> Instalez dependintele (poate dura un minut)...
call .venv\Scripts\python.exe -m pip install --quiet --upgrade pip
call .venv\Scripts\pip.exe install --quiet -e ".[web]"

if not exist config.yaml copy config.example.yaml config.yaml >nul
if not exist .env copy .env.example .env >nul

echo.
echo Ai nevoie de o cheie ANTHROPIC_API_KEY (de la https://console.anthropic.com/).
set /p KEY=Lipeste cheia aici (sau Enter ca sa o pui mai tarziu):
if not "%KEY%"=="" (
  set "ANTKEY=%KEY%"
  call .venv\Scripts\python.exe -c "import os,re,pathlib;p=pathlib.Path('.env');t=p.read_text(encoding='utf-8');t=re.sub(r'^ANTHROPIC_API_KEY=.*$','ANTHROPIC_API_KEY='+os.environ['ANTKEY'],t,flags=re.M);p.write_text(t,encoding='utf-8')"
  echo -^> Cheia a fost salvata in .env
)

echo.
echo === Gata! Porneste cu dublu-click pe start.bat ===
pause
