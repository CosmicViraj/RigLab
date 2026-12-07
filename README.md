# RigLab

A desktop app to **learn PC hardware** and **assemble a computer graphically** - with a dark studio interface.

## Run
1. Install Python 3.10 or newer (on Linux also `sudo apt install python3-tk`).
2. Open a terminal in this folder.
3. `python -m pip install -r requirements.txt`
4. `python rig_lab.py`

## Build a Windows executable
Double-click `build_exe.bat`. The executable is created at `dist/RigLab.exe`.

## What you can do
**BUILD tab**
- Parts library (38 parts: cases, motherboards, CPUs, coolers, RAM, GPUs, storage, PSUs). Click a part, then click a
  highlighted slot - or drag it onto the board.
- Green slots = compatible, red = incompatible. Incompatible installs are refused with an explanation
  (socket mismatch, DDR4 vs DDR5, cooler too tall, GPU too long, board too big for the case, PSU format...).
- 12-step **Assembly Guide** with pulsing highlights, tips and automatic step advance.
- Live **Build Checks**: dual-channel RAM, cooler rating, PSU load, missing parts, no display output, and more.
- **POWER ON**: fans spin, RGB animates and a first-boot (POST) screen shows. Missing parts explain what would
  really happen (no RAM, no cooler, no power...).
- Quick-start example builds, undo/redo, double-click to remove, right-click menu, zoom.
- Save/open builds (`.rig.json`), export a PNG picture of your PC, export a parts list with price and checks.

**LEARN tab** - what each part does, key terms, how to choose, common mistakes, with drawings, plus a glossary.

**QUIZ tab** - 15 questions with explanations.

## Files
- `rig_lab.py` - the app window and interaction
- `engine.py` - compatibility rules, power maths, slot geometry (no GUI)
- `drawing.py` - artwork for every part (Tk canvas + Pillow for PNG export)
- `parts_data.py` - catalogue, lessons, quiz (edit this to add parts or questions)
- `logo.py` - generates `logo.png` / `logo.ico`

## Notes
Specs and prices are simplified/approximate for learning. RigLab is an educational tool, not a
guarantee of real-world compatibility - always check manufacturer specifications before buying.
