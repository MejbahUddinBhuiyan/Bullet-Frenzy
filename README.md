# 🎮 Bullet Frenzy

**Bullet Frenzy** is a 3D shooter game built using Python and PyOpenGL.  
Control a hero, dodge enemies, and survive as long as possible.

---

## 🚀 Features
- 3D environment using PyOpenGL + GLUT
- Player movement and shooting
- Enemy AI tracking
- Bullet collision system
- Cheat mode (auto-target)
- First-person & third-person camera

---

## 🎮 Controls

**Movement**
- W / w → Forward  
- S / s → Backward  
- A / a → Rotate left  
- D / d → Rotate right  

**Mouse**
- Left Click → Shoot  
- Right Click → Toggle camera  

**Cheat Mode**
- C → Toggle cheat  
- V → Lock aim (first-person)

**Restart**
- R → Restart game  

---

## 🕹️ Gameplay
- Start at center of arena  
- Enemies chase player  
- Shooting increases score  
- Game ends if:
  - Life = 0  
  - Too many missed bullets  

---

## ⚙️ Installation

```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # Mac/Linux
pip install numpy PyOpenGL
Bullet_frenzy.py
```
## Project Structure

- Bullet_frenzy.py


## Notes

- The game requires `PyOpenGL` and a working OpenGL context.
- If you encounter import errors, verify the virtual environment is active and dependencies are installed.

## GitHub

Repository: https://github.com/MejbahUddinBhuiyan/Bullet-Frenzy.git
