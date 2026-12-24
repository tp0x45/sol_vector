@echo off
setlocal
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)
pyinstaller --noconfirm --onefile --windowed ^
  --name sol_vector ^
  --icon=assets\icon.ico ^
  --add-data "assets;assets" ^
  main.py
echo Build complete: dist\sol_vector.exe
pause
