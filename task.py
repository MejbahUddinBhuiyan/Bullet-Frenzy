import numpy as np
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math

# Constants
GRID_LENGTH = 600
player_life = 5
score = 0
game_over = False

# Game state
camera_pos = np.array([0, 500, 500])
camera_angle = 0
player_pos = np.array([0, 30, 0])
player_angle = 180
player_gun_angle = 180

store_bullets = []
store_enemies = []
shrink_enemies = [True] * 5
enemy_size = [30] * 5

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_grid():
    cell = 93
    for x in range(-GRID_LENGTH, GRID_LENGTH, cell):
        for z in range(-GRID_LENGTH, GRID_LENGTH, cell):
            row, col = x // cell, z // cell
            glColor3f(1, 1, 1) if (row + col) % 2 == 0 else glColor3f(0.6, 0.5, 0.7)
            glBegin(GL_QUADS)
            glVertex3f(x + cell, 0, z + cell)
            glVertex3f(x, 0, z + cell)
            glVertex3f(x, 0, z)
            glVertex3f(x + cell, 0, z)
            glEnd()

def draw_player():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], player_pos[2])
    glRotatef(player_angle, 0, 1, 0)
    if game_over:
        glRotatef(-90, 1, 0, 0)
    
    # Optimized body and limbs drawing
    body_parts = [
        (0.33, 0.42, 0.18, [40, 50, 30]),  # Body
        (0, 0, 1, [15, -50, 0], -90),      # Left leg
        (0, 0, 1, [-15, -50, 0], -90),     # Right leg
        (0.75, 0.75, 0.75, [0, 20, 15], player_gun_angle, 'gun'),  # Gun
        (0.8, 0.7, 0.6, [-15, 20, 15], player_gun_angle, 'left_hand'),  # Left hand
        (0.7, 0.6, 0.5, [15, 20, 15], player_gun_angle, 'right_hand')  # Right hand
    ]

    for color, translate, angle, *extra in body_parts:
        glPushMatrix()
        glColor3f(*color)
        glTranslatef(*translate)
        if isinstance(extra, list):  # Limbs and gun rotation logic
            glRotatef(angle, 0, 0, 1)
        if 'gun' in extra:
            gluCylinder(gluNewQuadric(), 5, 3, 40, 10, 10)
        else:
            gluCylinder(gluNewQuadric(), 9, 5, 20, 10, 10)
        glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 0)  # Head color
    glTranslatef(0, 50, 0)
    glutSolidSphere(20, 20, 20)  # Head
    glPopMatrix()

    glPopMatrix()

def initialize_enemy():
    global store_enemies, shrink_enemies, enemy_size
    store_enemies = []
    shrink_enemies = [True] * 5
    enemy_size = [30] * 5
    for i in range(5):
        store_enemies.append([random.randint(-GRID_LENGTH+1, GRID_LENGTH-1), 0, random.randint(-GRID_LENGTH+1, GRID_LENGTH-1)])

def enemy_moving():
    global store_enemies, player_pos, score
    for enemy in store_enemies:
        pos_x_diff, pos_z_diff = player_pos[0] - enemy[0], player_pos[2] - enemy[2]
        distance = np.sqrt(pos_x_diff ** 2 + pos_z_diff ** 2)

        if distance > 0:
            direction = np.array([pos_x_diff, 0, pos_z_diff]) / distance
            enemy[:3] += direction * 0.02  # Apply movement speed

        if distance < 30:
            score += 1  # Handle score update and reset enemy
            store_enemies[store_enemies.index(enemy)] = [random.randint(-GRID_LENGTH + 1, GRID_LENGTH - 1), 0, random.randint(-GRID_LENGTH + 1, GRID_LENGTH - 1)]

def reset_game():
    global player_pos, game_over, store_bullets, cheat_mode
    player_pos = np.array([0, 30, 0])
    game_over = False
    store_bullets = []
    cheat_mode = False
    initialize_enemy()

def idle():
    enemy_moving()
    glutPostRedisplay()

def show_screen():
    global game_over, score
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setupCamera()
    if game_over:
        draw_text(10, 770, f"Game Over! Your score is: {score}")
        draw_text(10, 740, "Press 'R' to RESTART the Game")
    else:
        draw_text(10, 770, f"Score: {score}")
        draw_grid()
        draw_player()
        draw_bullets()
        draw_enemies()
    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutCreateWindow(b"Bullet Frenzy")
    initialize_enemy()
    glutDisplayFunc(show_screen)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()
