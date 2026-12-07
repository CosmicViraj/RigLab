<div align="center">

<img src="logo.png" alt="RigLab logo" width="100" />

# RigLab

**PC Hardware Learning and Assembly Studio**

An interactive desktop application for learning computer hardware and assembling a PC graphically, with live compatibility checking, guided assembly and a power-on simulation.

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/GUI-Tkinter-7c5cff" alt="Tkinter" />
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey" alt="Platforms" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License" />
</p>

[Releases](https://github.com/CosmicViraj/RigLab/releases) |
[Installation](#installation) |
[Usage](#usage) |
[Issues](https://github.com/CosmicViraj/RigLab/issues)

</div>

---

## Screenshots

<div align="center">

**Build workspace**

<img src="docs/screenshot-build.png" alt="RigLab build workspace" width="680" />

<br/><br/>

<table>
  <tr>
    <td align="center" width="50%">
      <b>Learn</b><br/>
      <img src="docs/screenshot-learn.png" alt="RigLab Learn tab" width="100%" />
    </td>
    <td align="center" width="50%">
      <b>Quiz</b><br/>
      <img src="docs/screenshot-quiz.png" alt="RigLab Quiz tab" width="100%" />
    </td>
  </tr>
</table>

</div>

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Installation](#installation)
4. [Usage](#usage)
5. [Compatibility Rules](#compatibility-rules)
6. [Power and Boot Model](#power-and-boot-model)
7. [Example Builds](#example-builds)
8. [Project Structure](#project-structure)
9. [Architecture](#architecture)
10. [Customization](#customization)
11. [Saved File Format](#saved-file-format)
12. [Troubleshooting](#troubleshooting)
13. [Roadmap](#roadmap)
14. [Contributing](#contributing)
15. [Disclaimer](#disclaimer)
16. [License](#license)

---

## Overview

Assembling a computer for the first time involves many interdependent decisions: CPU sockets, memory generations, physical clearances, and power requirements. Mistakes are costly when they involve real hardware.

RigLab provides a safe environment to practise. The user selects components from a catalogue, installs them onto a graphical motherboard and case, and receives immediate, explained feedback on compatibility. A guided assembly mode walks through the standard build order, and a Learn section documents the purpose of each component.

**Intended audience**

- Students and beginners learning computer hardware
- Instructors teaching IT fundamentals or computer assembly
- First-time builders who want to plan a configuration before purchasing parts

---

## Features

### Build workspace

| Capability | Description |
|---|---|
| Parts library | 38 components across eight categories: case, motherboard, CPU, cooler, memory, graphics card, storage and power supply |
| Installation methods | Select a part and click a slot, or drag the part directly onto the board |
| Visual feedback | Compatible slots are outlined in green and incompatible slots in red while a part is selected |
| Explained rejections | An incompatible installation is refused with a message describing the reason |
| Guided assembly | A 12-step walkthrough with highlighted target slots, instructions and tips |
| Live build checks | Continuous evaluation of memory channels, cooling capacity, power load, missing parts and display output |
| Power-on simulation | Animated fans and lighting, followed by a first-boot (POST) screen |
| Failure diagnostics | Starting an incomplete build reports what would occur on real hardware |
| Cable rendering | Main power, CPU power, PCIe and SATA cables are drawn automatically |
| Editing tools | Undo, redo, context menu, zoom and removal with dependency handling |
| File operations | Save and open builds, export a PNG image, export a parts list |

### Learn tab

- One lesson per component type covering function, key terms, selection criteria and common mistakes
- Illustrations of representative parts for each category
- A glossary of 18 hardware terms
- A shortcut that opens the relevant category in the builder

### Quiz tab

- 15 multiple-choice questions presented in random order
- Immediate feedback with an explanation after each answer
- A final score with a recommendation for further study

---

## Installation

### Requirements

| Requirement | Version |
|---|---|
| Python | 3.10 or newer |
| Pillow | Installed through `requirements.txt` |
| Tkinter | Included with Python on Windows and macOS |

### Run from source

```bash
git clone https://github.com/CosmicViraj/RigLab.git
cd RigLab
python -m pip install -r requirements.txt
python rig_lab.py
```

On Linux, Tkinter may need to be installed separately:

```bash
# Debian / Ubuntu
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter
```

### Build a Windows executable

1. Run `build_exe.bat` from the project folder.
2. Wait for the build to complete.
3. The executable is created at `dist/RigLab.exe`. It is a single file and does not require Python on the target machine.

To build manually on any operating system:

```bash
python -m pip install -r requirements.txt
python logo.py
python -m PyInstaller --noconfirm --clean --onefile --windowed --name RigLab --icon logo.ico rig_lab.py
```

PyInstaller does not cross-compile. Build on each operating system that you intend to support.

---

## Usage

### Recommended build order

1. **Motherboard.** Select a motherboard in the Parts Library and click the highlighted board area.
2. **CPU.** The CPU socket must match the motherboard socket (AM4, AM5 or LGA1700).
3. **Memory.** When installing two modules on a four-slot board, use slots A2 and B2 to enable dual-channel operation.
4. **Storage (M.2).** An NVMe M.2 drive installs directly onto the motherboard.
5. **CPU cooler.** It must support the CPU socket and fit within the case limits.
6. **Case.** Selecting a case places the assembled board inside it.
7. **Power supply, then graphics card.** Verify wattage and card length.
8. **Power on.** Press Power On to run the first-boot simulation.

The Assembly Guide panel on the right-hand side always displays the next recommended step and highlights the target slot.

### Controls

| Action | Method |
|---|---|
| Select a part | Click it in the Parts Library |
| Install a part | Click a highlighted slot, or drag the part onto it |
| Cancel selection | `Esc` |
| Remove an installed part | Double-click it, or select it and press `Delete` |
| Inspect an installed part | Click it, or right-click and choose Inspect |
| Undo | `Ctrl+Z` |
| Redo | `Ctrl+Y` |
| Save build | `Ctrl+S` |
| Zoom | Mouse wheel, or the Zoom buttons in the toolbar |

### Dependency handling

Some components depend on others. Removing a part also removes the parts that rely on it:

| Removed part | Also removed |
|---|---|
| Motherboard | CPU, cooler, memory, M.2 drives, graphics card |
| CPU | Cooler |
| Case | Power supply, graphics card, SATA drives |

Use Undo to restore removed parts.

---

## Compatibility Rules

RigLab enforces the following checks. Rules marked "blocking" prevent installation; rules marked "advisory" appear in the Build Checks panel.

| Rule | Type | Description |
|---|---|---|
| CPU socket | Blocking | CPU socket must equal the motherboard socket |
| Memory type | Blocking | DDR4 modules only fit DDR4 boards; DDR5 only DDR5 |
| Board size | Blocking | Motherboard form factor (ATX, mATX, ITX) must be supported by the case |
| Cooler socket support | Blocking | Cooler mounting kit must support the CPU socket |
| Cooler height | Blocking | Air cooler height must not exceed the case limit |
| Radiator size | Blocking | Liquid-cooler radiator must not exceed the case limit |
| GPU length | Blocking | Graphics card length must not exceed the case limit |
| PSU format | Blocking | Power supply format (ATX or SFX) must be accepted by the case |
| Installation order | Blocking | Parts that mount on others (for example the cooler on the CPU) require the base part first |
| Dual-channel placement | Advisory | Two modules should occupy different memory channels |
| Mixed memory | Advisory | Modules of different size or speed run at the slowest module's speed |
| Cooling capacity | Advisory | Cooler rating should meet or exceed the CPU's heat output |
| PSU load | Advisory | Estimated load above 85 percent produces a warning; above 100 percent an error |
| GPU power recommendation | Advisory | PSU should meet the graphics card's suggested wattage |
| Display output | Error | CPUs without integrated graphics require a graphics card |
| Storage | Advisory | At least one drive is required to install an operating system |

---

## Power and Boot Model

### Estimated power draw

The estimate is the sum of:

- CPU maximum heat output (watts)
- Graphics card board power (watts)
- 35 W for the motherboard
- 4 W per memory module
- 6 W per storage drive
- 15 W for cooling

The suggested power supply capacity is the estimate multiplied by 1.4, rounded up to the nearest 50 W.

### Boot requirements

The Power On action requires:

- A motherboard and a power supply
- A CPU and a CPU cooler
- At least one memory module
- A display output (integrated graphics or a graphics card)

If any requirement is missing, RigLab lists the problems and describes the expected real-world behaviour, such as an error indicator for missing memory or a thermal shutdown without a cooler.

---

## Example Builds

Quick Start Builds load complete, valid configurations:

| Build | CPU | Graphics | Typical use |
|---|---|---|---|
| Budget gaming (AM4) | Ryzen 5 5600 | Mid-range 12 GB | 1080p gaming |
| Home and office | Core i3-12100 | Integrated | Everyday computing |
| High-end gaming (AM5) | Ryzen 7 7800X3D | High-end 16 GB | 1440p and entry-level 4K |
| Compact Mini-ITX | Ryzen 5 7600 | Entry 8 GB | Small-form-factor system |
| Creator workstation | Core i7-14700K | Enthusiast 24 GB | Rendering and video editing |

---

## Project Structure

```
RigLab/
├── rig_lab.py        Application window, interaction, guide, Learn and Quiz views
├── engine.py         Compatibility rules, power model, slot geometry (no GUI code)
├── drawing.py        Part artwork for the Tk canvas and Pillow (PNG export)
├── parts_data.py     Parts catalogue, lessons, glossary, quiz and guide text
├── logo.py           Generates logo.png and logo.ico
├── logo.png          Logo used in this README
├── logo.ico          Windows application icon
├── build_exe.bat     One-step Windows build script
├── requirements.txt  Python dependencies
└── docs/             Screenshots used in this README
```

---

## Architecture

RigLab separates data, logic, rendering and interface:

| Module | Responsibility |
|---|---|
| `parts_data.py` | Pure data: component specifications, lesson text, quiz questions |
| `engine.py` | Build state, compatibility validation, power estimation, slot geometry. Contains no GUI code and can be tested independently |
| `drawing.py` | A single painter interface with two back-ends (Tk canvas and Pillow). All artwork is drawn once and reused for on-screen display and PNG export |
| `rig_lab.py` | Window layout, event handling, guided assembly state, file operations |

This separation allows the engine and data to be reused in other front ends, such as a web application.

---

## Customization

All content is defined in `parts_data.py`. No other code changes are required to extend the catalogue.

### Add a component

Append an entry to the `PARTS` list. Example for a CPU:

```python
dict(id="cpu_example", cat="cpu", name="Example CPU", short="Example", brand="Generic",
     socket="AM5", cores=8, threads=16, boost=5.0, tdp=105, heat=120, igpu=True,
     ram=["DDR5"], price=300, desc="Short description shown in the Part Inspector."),
```

Each category requires its own fields (for example, motherboards require `socket`, `form`, `ram`, `dimms` and `m2`). Use an existing entry of the same category as a template.

### Add a quiz question

Append a tuple to the `QUIZ` list. The number is the zero-based index of the correct option:

```python
("Question text?", ["Option A", "Option B", "Option C", "Option D"], 1, "Explanation shown after answering."),
```

### Add a quick-start build

Add an entry to `QUICK_BUILDS` mapping slot names to part identifiers. The slots are `case`, `mobo`, `cpu`, `cooler`, `ram1` to `ram4`, `gpu`, `m2_1`, `m2_2`, `psu`, `sata1` and `sata2`.

---

## Saved File Format

Builds are saved as JSON with the extension `.rig.json`:

```json
{
  "app": "RigLab",
  "version": 1,
  "name": "My first PC",
  "slots": {
    "mobo": "mobo_b650",
    "cpu": "cpu_r5_7600",
    "ram2": "ram_d5_16",
    "ram4": "ram_d5_16"
  }
}
```

Unknown slot names or part identifiers are ignored when a file is opened.

---

## Troubleshooting

| Problem | Resolution |
|---|---|
| `No module named tkinter` | Install Tkinter (see [Installation](#installation)) |
| `No module named PIL` | Run `python -m pip install -r requirements.txt` |
| A part will not install | Read the message displayed at the top of the workspace; it states the reason |
| Power On reports problems | Add the listed missing components and try again |
| Fonts look different | RigLab requests Segoe UI; the system substitutes a similar font where unavailable |
| Windows reports an unknown publisher | The executable is not code-signed. Choose More info, then Run anyway |

---

## Roadmap

- [ ] Move the parts catalogue to external JSON files
- [ ] Automated builds for Windows, macOS and Linux through GitHub Actions
- [ ] Web-based version reusing the engine
- [ ] Additional components: case fans, memory kits, expansion cards
- [ ] BIOS setup tutorial module
- [ ] Cable-routing exercise

---

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes with a clear message.
4. Push the branch and open a pull request describing the change.

Please open an issue first for substantial changes. When adding components or quiz questions, keep specifications simplified and clearly labelled as approximate.

---

## Disclaimer

Specifications and prices in RigLab are simplified and approximate and are intended for educational use only. RigLab does not guarantee real-world compatibility. Always confirm specifications with the manufacturer before purchasing hardware.

---

## License

Released under the [MIT License](LICENSE).

---

<div align="center">

Maintained by [CosmicViraj](https://github.com/CosmicViraj)

</div>
