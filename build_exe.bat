@echo off
title Build RigLab
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python logo.py
python -m PyInstaller --noconfirm --clean --onefile --windowed --name RigLab --icon logo.ico rig_lab.py
echo.
if exist "dist\RigLab.exe" (
  echo Build successful: dist\RigLab.exe
) else (
  echo Build failed. Check the messages above.
)
pause
