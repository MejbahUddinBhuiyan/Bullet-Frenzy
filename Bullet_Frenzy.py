from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math

fovY = 120
grid_boundary = 600

hero_lives = 5
bullets_missed = 0
total_score = 0
enemy_count = 5
enemy_movement_speed = 0.02
bullet_slowdown = 15

slowdown_helper = 0
gun_aiming = False

camera_position = [0, 500, 500]
camera_rotation_angle = 0
camera_view_mode = "third_person"
hero_position = [0, 30, 0]
hero_rotation_angle = 180
hero_gun_rotation_angle = 180

active_bullets = []
active_enemies = []
enemy_shrink_states = [True] * enemy_count
enemy_scales = [30] * enemy_count
cheat_enabled = False
current_lives = hero_lives
missed_shots = bullets_missed
current_score = total_score
game_ended = False
camera_fixed = 0

def display_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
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

def draw_game_grid():
    cell = 93
    for x in range(-grid_boundary, grid_boundary, cell):
        for z in range(-grid_boundary, grid_boundary, cell):
            row = x // cell
            col = z // cell
            if (row + col) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.6, 0.5, 0.7)
            glBegin(GL_QUADS)
            glVertex3f(x + cell, 0, z + cell)
            glVertex3f(x, 0, z + cell)
            glVertex3f(x, 0, z)
            glVertex3f(x + cell, 0, z)
            glEnd()

def draw_boundary():
    height = 90
    thick = 5

    glPushMatrix()
    glColor3f(1, 1, 1)
    glTranslatef(0, height / 2, grid_boundary + thick  / 2)
    glScalef(grid_boundary * 2, height, thick)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0.8, 0.8)
    glTranslatef(0, height / 2, -grid_boundary - thick / 2)
    glScalef(grid_boundary * 2, height, thick)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(-grid_boundary - thick / 2, height / 2, 0)
    glScalef(thick, height, grid_boundary * 2)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 1, 0)
    glTranslatef(grid_boundary + thick / 2, height / 2, 0)
    glScalef(thick, height, grid_boundary * 2)
    glutSolidCube(1)
    glPopMatrix()

def draw_hero():
    glPushMatrix()
    glTranslatef(hero_position[0], hero_position[1], hero_position[2])
    glRotatef(hero_rotation_angle, 0, 1, 0)

    if game_ended:
        glRotatef(-90, 1, 0, 0)

    glPushMatrix()
    glColor3f(0.33, 0.42, 0.18)
    glScalef(40, 50, 30)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(15, -50, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 10, 40, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(-15, -50, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 10, 40, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.75, 0.75, 0.75)
    glTranslatef(0, 20, 15)
    if game_ended:
             glRotatef(90, 0, 0, 1)
    else:
        glRotatef(hero_gun_rotation_angle, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 5, 3, 40, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.8, 0.7, 0.6)
    glTranslatef(-15, 20, 15)
    if game_ended:
        glRotatef(90, 0, 0, 1)
    else:
        glRotatef(hero_gun_rotation_angle, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 9, 5, 20, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.7, 0.6, 0.5)
    glTranslatef(15, 20, 15)
    if game_ended:
        glRotatef(90, 0, 0, 1)
    else:
        glRotatef(hero_gun_rotation_angle, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 9, 5, 20, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 0)
    glTranslatef(0, 50, 0)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    glPopMatrix()

def draw_active_enemies():
    if game_ended:
        return

    for index, enemy in enumerate(active_enemies):
        glPushMatrix()
        glTranslatef(enemy[0], enemy[1], enemy[2])

        if enemy_shrink_states[index]:
            enemy_scales[index] += 0.1
        else:
            enemy_scales[index] -= 0.1

        if enemy_scales[index] > 31 or enemy_scales[index] < 25:
            enemy_shrink_states[index] = not enemy_shrink_states[index]

        scale = enemy_scales[index]
        glColor3f(1, 0, 0)
        glutSolidSphere(scale, 20, 20)

        glPushMatrix()
        glTranslatef(0, scale + 10, 0)
        glColor3f(0, 0, 0)
        glutSolidSphere(scale * 0.5, 10, 10)
        glPopMatrix()

        glPopMatrix()

def draw_active_bullets():
    global active_bullets, missed_shots, current_score, active_enemies

    for bullet in active_bullets[:]:
        angle_rad = math.radians(bullet[1])
        sin_deg = math.sin(angle_rad)
        cos_deg = math.cos(angle_rad)

        bullet[0] += 20 * sin_deg
        bullet[2] += 20 * cos_deg

        glPushMatrix()
        glTranslatef(bullet[0], hero_position[1], bullet[2])
        glColor3f(1, 0, 0)
        glutSolidCube(10)
        glPopMatrix()

        hit = False
        for index, enemy in enumerate(active_enemies):
            distance = math.hypot(bullet[0] - enemy[0], bullet[2] - enemy[2])

            if distance < 35:
                current_score += 1
                active_bullets.remove(bullet)
                active_enemies[index] = [
                    random.randint(-grid_boundary + 1, grid_boundary - 1),
                    0,
                    random.randint(-grid_boundary + 1, grid_boundary - 1)
                ]
                hit = True
                break

        if not hit and (abs(bullet[0]) > grid_boundary or abs(bullet[2]) > grid_boundary):
            missed_shots += 1
            active_bullets.remove(bullet)

def initialize_enemies():
    global active_enemies, enemy_shrink_states, enemy_scales
    active_enemies = []
    enemy_shrink_states = [True] * enemy_count
    enemy_scales = [30] * enemy_count
    for _ in range(enemy_count):
        active_enemies.append([
            random.randint(-grid_boundary + 1, grid_boundary - 1),
            0,
            random.randint(-grid_boundary + 1, grid_boundary - 1)
        ])

def move_enemies():
    global active_enemies, hero_position, current_lives, game_ended

    for index, enemy in enumerate(active_enemies):
        if game_ended:
            break

        dx = hero_position[0] - enemy[0]
        dz = hero_position[2] - enemy[2]
        distance = math.hypot(dx, dz)

        if distance > 0:
            enemy[0] += dx / distance * enemy_movement_speed
            enemy[2] += dz / distance * enemy_movement_speed

        if distance < 30:
            current_lives -= 1
            if current_lives <= 0:
                game_ended = True

            active_enemies[index] = [
                random.randint(-grid_boundary + 1, grid_boundary - 1),
                0,
                random.randint(-grid_boundary + 1, grid_boundary - 1)
            ]
def setup_camera_view():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    field_of_view = 1.5 if camera_view_mode == "first_person" else 1.25
    gluPerspective(120, field_of_view, 1.0, 1500)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if camera_view_mode == "third_person":
        gluLookAt(
            camera_position[0], camera_position[1], camera_position[2],
            0, 30, 0,
            0, 1, 0
        )
    else:
        camera_y = hero_position[1] + 90
        camera_angle = camera_fixed if cheat_enabled and gun_aiming else hero_gun_rotation_angle
        gun_angle_rad = math.radians(camera_angle)
        sin_calc = math.sin(gun_angle_rad)
        cos_calc = math.cos(gun_angle_rad)

        camera_x = hero_position[0] - (-20 * sin_calc)
        camera_z = hero_position[2] - (-20 * cos_calc)
        look_x = hero_position[0] + 90 * sin_calc
        look_y = hero_position[1] + 20
        look_z = hero_position[2] + 90 * cos_calc

        gluLookAt(
            camera_x, camera_y, camera_z,
            look_x, look_y, look_z,
            0, 1, 0
        )

def cheat_mode_func():
    global hero_gun_rotation_angle, hero_rotation_angle, active_bullets, active_enemies, hero_position, cheat_enabled, slowdown_helper, bullet_slowdown

    if not cheat_enabled or game_ended:
        return

    hero_gun_rotation_angle = (hero_gun_rotation_angle + 0.5) % 360
    hero_rotation_angle = (hero_rotation_angle + 0.5) % 360

    slowdown_helper += 1
    if slowdown_helper < bullet_slowdown:
        return
    slowdown_helper = 0

    hero_x, hero_z = hero_position[0], hero_position[2]
    for enemy in active_enemies:
        angle_to_enemy = math.degrees(math.atan2(enemy[0] - hero_x, enemy[2] - hero_z)) % 360
        diff_1 = (angle_to_enemy - hero_gun_rotation_angle) % 360
        diff_2 = (hero_gun_rotation_angle - angle_to_enemy) % 360

        if min(diff_1, diff_2) < 3.5:
            active_bullets.append([hero_x, hero_gun_rotation_angle, hero_z])
            break

def keyboard_input_handler(key, x, y):
    global hero_position, hero_gun_rotation_angle, camera_view_mode, cheat_enabled, game_ended, current_lives, missed_shots, current_score, hero_rotation_angle, gun_aiming, camera_fixed
    normalized_key = key.lower()

    if game_ended:
        if normalized_key == b'r':
            reset_game_state()
        return

    if normalized_key in (b'w', b's'):
        rad_val = math.radians(hero_gun_rotation_angle)
        sin_val = math.sin(rad_val)
        cos_val = math.cos(rad_val)
        delta = 10 if normalized_key == b'w' else -10
        x_updated = delta * sin_val
        z_updated = delta * cos_val

        if -grid_boundary + 30 <= hero_position[0] + x_updated <= grid_boundary - 30:
            hero_position[0] += x_updated
        if -grid_boundary + 30 <= hero_position[2] + z_updated <= grid_boundary - 30:
            hero_position[2] += z_updated
        return

    if normalized_key == b'a':
        hero_rotation_angle += 5
        hero_gun_rotation_angle += 5
    elif normalized_key == b'd':
        hero_rotation_angle -= 5
        hero_gun_rotation_angle -= 5
    elif normalized_key == b'c':
        cheat_enabled = not cheat_enabled
        if cheat_enabled:
            gun_aiming = False
            camera_fixed = hero_rotation_angle
    elif normalized_key == b'v' and cheat_enabled:
        camera_view_mode = "first_person"
        gun_aiming = not gun_aiming
        if gun_aiming:
            camera_fixed = hero_gun_rotation_angle

def special_key_handler(key, x_unused, y_unused):
    global camera_rotation_angle, camera_position

    if camera_view_mode == "third_person" and not game_ended:
        rotation = 1
        height = 1
        radius = 500
        min_y = 50
        max_y = 800
        x, y, z = camera_position

        if key == GLUT_KEY_LEFT or key == GLUT_KEY_RIGHT:
            if key == GLUT_KEY_LEFT:
                camera_rotation_angle -= rotation
            elif key == GLUT_KEY_RIGHT:
                camera_rotation_angle += rotation

            camera_rotation_angle = camera_rotation_angle % 360
            rad = math.radians(camera_rotation_angle)
            sin_val = math.sin(rad)
            cos_val = math.cos(rad)
            x = radius * sin_val
            z = radius * cos_val

        elif key == GLUT_KEY_UP:
            y += height
            if y > max_y:
                y = max_y
        elif key == GLUT_KEY_DOWN:
            y -= height
            if y < min_y:
                y = min_y

        camera_position = [x, y, z]
        glutPostRedisplay()

def mouse_input_handler(button, state, x, y):
    global active_bullets, camera_view_mode
    if not game_ended:
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            active_bullets.append([hero_position[0], hero_gun_rotation_angle, hero_position[2]])

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if camera_view_mode == "third_person":
            camera_view_mode = "first_person"
            glutPostRedisplay()
        else:
            camera_view_mode = "third_person"
            glutPostRedisplay()

def reset_game_state():
    global current_lives, missed_shots, current_score, game_ended, active_bullets, cheat_enabled, hero_position, hero_gun_rotation_angle, hero_rotation_angle, camera_view_mode, gun_aiming, camera_fixed, enemy_movement_speed
    current_lives = hero_lives
    missed_shots = bullets_missed
    current_score = total_score
    game_ended = False
    active_bullets = []
    cheat_enabled = False
    gun_aiming = False
    camera_fixed = 0
    hero_position = [0, 30, 0]
    hero_rotation_angle = 180
    hero_gun_rotation_angle = 180
    camera_view_mode = "third_person"
    initialize_enemies()
    enemy_movement_speed = 0.02


def idle_function():
    move_enemies()
    glutPostRedisplay()

def show_game_screen():
    global current_lives, missed_shots, current_score, game_ended, gun_aiming
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_camera_view()
    glViewport(0, 0, 1000, 800)

    if current_lives <= 0 or missed_shots >= 10:
        game_ended = True

        draw_game_grid()
        draw_boundary()
        draw_active_enemies()
        draw_hero()

        display_text(10, 770, f"Game Over! Your score is: {current_score}")
        display_text(10, 740, "Press 'R' to RESTART the Game")
    else:
        display_text(10, 770, f"Player Life Remaining: {current_lives}")
        display_text(10, 740, f"Game Score: {current_score}")
        display_text(10, 710, f"Player Bullet Missed: {missed_shots}")
        draw_game_grid()
        draw_boundary()
        draw_hero()
        draw_active_bullets()
        draw_active_enemies()
        cheat_mode_func()
    glutSwapBuffers()

def main_function():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Bullet Frenzy")
    initialize_enemies()
    glutDisplayFunc(show_game_screen)
    glutKeyboardFunc(keyboard_input_handler)
    glutSpecialFunc(special_key_handler)
    glutMouseFunc(mouse_input_handler)
    glutIdleFunc(idle_function)
    glutMainLoop()

if __name__ == "__main__":
    main_function()