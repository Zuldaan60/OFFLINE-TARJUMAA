@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\activate.bat (
  echo Marka hore socodsii RAKIB.bat.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m tarjumaa
pause
