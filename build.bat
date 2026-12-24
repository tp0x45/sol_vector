@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv" (
    python -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

pyinstaller --noconfirm --onefile --windowed --add-data "assets;assets" --name sol_vector main.py
echo Build complete: %CD%\dist\sol_vector.exe
endlocal
