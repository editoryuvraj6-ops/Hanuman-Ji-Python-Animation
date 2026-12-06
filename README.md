# Jai Hanuman – Python Animation

A standalone Python/Pygame animation in which the embedded Hanuman Ji image is
formed from falling “JAI SHRI RAM” characters, then transitions into the
original image with a glowing halo and a “JAI HANUMAN” finale.

## Features
- Hanuman Ji image is embedded inside the Python file; no separate image file is required.
- Image pixels are represented using the text `JAI SHRI RAM`.
- Characters assemble in stages from top to bottom.
- The text formation transitions into the original image.
- Includes a glowing halo, rays, falling character rain, and floating text.

## Requirements
- Python 3
- Pygame

## Installation
```bash
python -m pip install pygame
```

## Run
```bash
python hanuman_animation_standalone.py
```

## Keyboard Controls
- `SPACE` – Pause / resume
- `R` – Restart the animation
- `ESC` – Exit

## Customization
Open the Python file and look for the `SETTINGS` section near the top.
You can adjust the window size, animation speed, text phrase, title, character
cell size, and timing values there.

## Notes
- The source file contains the image data in its `#DATA-START` section.
  Do not remove or edit that section, or the embedded image may stop loading.
- The current source uses Pygame; OpenCV is not required.
- Install Pygame in the same Python environment used to run the script.

## Credits
Created for **DesignByYuvraj**. Please credit the creator when sharing or modifying.
