# Bullet Frenzy

Bullet Frenzy is a 3D OpenGL-based shooter game built with Python and PyOpenGL. Players move a hero character around a grid, avoid enemies, and fire bullets to stay alive as long as possible.

## Key Features

- 3D game view rendered using PyOpenGL and GLUT
- Player movement and aiming controls
- Enemy movement and collision detection
- Bullet firing and score tracking
- Cheat mode with auto-targeting behavior
- First-person and third-person camera modes

## Controls

### Movement
- `W` / `w`: Move forward
- `S` / `s`: Move backward
- `A` / `a`: Turn left
- `D` / `d`: Turn right

### Shooting
- Left mouse click: Fire a bullet in the hero's current direction

### Camera
- Right mouse click: Toggle between first-person and third-person camera modes

### Cheat Mode
- `C` / `c`: Toggle cheat mode on or off
- `V` / `v`: Enable first-person camera mode while cheat mode is active and toggle gun lock

### Restart
- `R` / `r`: Restart the game after a game over

## Gameplay

- The hero starts in the center of a square arena.
- Enemies move toward the hero continuously.
- Each enemy hit increases the score and respawns the enemy at a random location.
- If the hero is hit too many times or bullets go out of bounds, the game ends.

## Installation

1. Create and activate a Python virtual environment.
2. Install dependencies:
   ```bash
   python -m pip install numpy PyOpenGL
   ```
3. Run the game:
   ```bash
   python final.py
   ```

## Project Structure

- `final.py` — Main Bullet Frenzy game implementation
- `task.py` — Alternative version or related game logic
- `23301366_Sec16_assign3.py` — Additional assignment/game file

## Notes

- The game requires `PyOpenGL` and a working OpenGL context.
- If you encounter import errors, verify the virtual environment is active and dependencies are installed.

## GitHub

Repository: https://github.com/MejbahUddinBhuiyan/Bullet-Frenzy.git
