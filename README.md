# PPI Radar (OpenGL / GLUT) – Christmas Tree Demo

A simple radar-like PPI (Plan Position Indicator) visualization built with Python + PyOpenGL (GLUT).
The scene renders range rings, a rotating beam, a “tree” drawn as point targets, and illuminated falling snow.

## Demo
![PPI 2025-12-30 02-45-38](https://github.com/user-attachments/assets/054abd4f-f341-4f6b-a911-582b4338daae)


## Features
- PPI range rings (multiple rings)
- Rotating beam with configurable RPM, angle step, and beamwidth
- Target brightness model (per-point decay + beam illumination)
- Falling snow points illuminated by the beam
- Simple static “star” marker

## How it works (high-level)
- **GLUT callbacks**: `display()` draws the frame, `timer()` updates simulation state.
- **Math**:
  - Bearing calculation from (x,y) via `atan2`
  - Beam gating via angular difference wrapped to [-180, 180]
  - Intensity decay: `I <- I * DECAY`
  - Beam shape: `1 - |d|/half`

## Run
```bash
pip install -r requirements.txt
python src/ppi_tree.py
