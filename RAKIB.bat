@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
title OFFLINE TARJUMAA - Rakibid
echo OFFLINE TARJUMAA - Rakibid
where py >nul 2>nul
if errorlevel 1 (
  echo Python lama helin. Waxaan isku dayeynaa Winget...
  where winget >nul 2>nul
  if errorlevel 1 (
    echo Ku rakib Python 3.11 x64: https://www.python.org/downloads/
    pause
    exit /b 1
  )
  winget install --id Python.Python.3.11 -e --scope user
)
py -3.11 --version
if errorlevel 1 (
  echo Python 3.11 lama helin. Dib u fur Windows kadib isku day mar kale.
  pause
  exit /b 1
)
if not exist .venv py -3.11 -m venv .venv
call .venv\\Scripts\\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
  echo Rakibiddu way fashilantay. Hubi internetka.
  pause
  exit /b 1
)
echo Rakibidda aasaasiga ah way dhammaatay. Hadda fur BILOW.bat.
pause
