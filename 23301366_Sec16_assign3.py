from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math

camera_pos = (0,200,200)

fovY = 130  
GRID_LENGTH = 300
rand_var = 423

camera_angle = 0
camera_radius = 200
camera_height = 200
camera_pos = (0,200,200)
bodyturn = 0

playerX = 0
playerY = 0
playerFacing = 0
moveStep = 5
turnStep = 5

shots = []
shot_speed = 0.5
edge_limit = 295.0
firstPersonFlag = False


enemies = []          
enemyCount = 5

enemyScale = 1.0
enemyScaleDir = 1    
enemyFrame = 0


score = 0
missed = 0
life = 5
gameOver = False

cheatMode = False
cheatFireDelay = 0
CHEAT_FIRE_RATE = 20
lastCheatTarget = None

rotFlagV = False

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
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
    
    
def getClosestEnemy():
    if not enemies:
        return None

    closest = None
    minDist = float('inf')

    for e in enemies:
        d = dist2D(playerX, playerY, e[0], e[1])
        if d < minDist:
            minDist = d
            closest = e

    return closest


def angleDiff(a, b):
    d = abs(a - b) % 360
    return d if d <= 180 else 360 - d

def enemyInFront(enemy, cone=8):
    ex, ey, _ = enemy
    dx = ex - playerX
    dy = ey - playerY

    enemyAngle = math.degrees(math.atan2(dy, dx)) + 90
    diff = angleDiff(playerFacing, enemyAngle)

    if diff <= cone:
        return True
    else:
        return False


def aimGunAtEnemy(enemy):
    global playerFacing

    ex, ey, _ = enemy
    dx = ex - playerX
    dy = ey - playerY

    angle = math.degrees(math.atan2(dy, dx))
    playerFacing = angle + 90
    
    
def cheatFire():
    shotAngle = playerFacing - 90
    bx, by = gunOffsetCalc(playerX, playerY, shotAngle, 25)
    shots.append([bx, by, shotAngle])
    
def handleCheatMode():
    global cheatFireDelay, lastCheatTarget

    enemy = getClosestEnemy()
    if enemy is None:
        lastCheatTarget = None
        return

  
    if enemy is not lastCheatTarget:
        cheatFireDelay = 0
        lastCheatTarget = enemy

   
    if not enemyInFront(enemy):
        return

    aimGunAtEnemy(enemy)

    
    if cheatFireDelay == 0:
        cheatFire()
        cheatFireDelay = -1   

    
def dist2D(x1, y1, x2, y2):
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def bulletEnemyCollision():
    global shots, enemies, score

    newShots = []
    newEnemies = enemies[:]

    for s in shots:
        hit = False
        sx, sy, _ = s

        for e in enemies:
            ex, ey, _ = e
            if dist2D(sx, sy, ex, ey) < 18:   
                score += 1
                print(f"Game Score: {score}")
                newEnemies.remove(e)
                newEnemies.append(enemyCreate())
                hit = True
                break

        if not hit:
            newShots.append(s)

    shots = newShots
    enemies[:] = newEnemies
    
    
def enemyPlayerCollision():
    global enemies, life, gameOver

    for e in enemies:
        ex, ey, _ = e
        if dist2D(ex, ey, playerX, playerY) < 20:
            life -= 1
            print(f"Remaining Player Life: {life}")

            enemies.remove(e)
            enemies.append(enemyCreate())

            if life <= 0:
                gameOver = True
                print(f"Game Over | Final Score: {score}")
            break



def draw_shapes():
    pass

def playerStepCalc(px, py, ang, dist):
    r = math.radians(ang)
    nx = px + dist * math.sin(r)
    ny = py + dist * math.cos(r)
    return nx, ny


def keyboardListener(key, x, y):
    global playerX, playerY, playerFacing ,cheatMode
    global life, score, missed, enemies, shots, gameOver,rotFlagV

    nextX = playerX
    nextY = playerY

    if key == b's':
        nextX, nextY = playerStepCalc(playerX, playerY, playerFacing, moveStep)

    if key == b'w':
        nextX, nextY = playerStepCalc(playerX, playerY, playerFacing, -moveStep)

    if key == b'a':
        playerFacing += turnStep
        return

    if key == b'd':
        playerFacing -= turnStep
        return

    
    if (-edge_limit < nextX < edge_limit) and (-edge_limit < nextY < edge_limit):
        playerX = nextX
        playerY = nextY

  
    if key == b'r' :
        gameOver = True      
        life = 5
        score = 0
        missed = 0
        enemies.clear()
        shots.clear()
        gameOver = False
        cheatMode = False
        print("Game Restarted")

    if key == b'c':
        cheatMode = not cheatMode
        print("Cheat Mode:", cheatMode)
    if key == b'v' and cheatMode and firstPersonFlag:
         rotFlagV = not rotFlagV
    print("V Camera Follow:", rotFlagV)



def fixedHeadCamera():
    global playerX,playerY
    camX = playerX
    camY = playerY
    camZ = 65   

    lookX = camX
    lookY = camY + 1
    lookZ = camZ

    gluLookAt(
        camX, camY, camZ,
        lookX, lookY, lookZ,
        0, 0, 1
    )

def orbitShift(px, py, ang):
    c = math.cos(ang)
    s = math.sin(ang)
    xr = px * c - py * s
    yr = py * c + px * s
    new_x = (px + xr) * 0.5
    new_y = (py + yr) * 0.5
    return new_x, new_y


def specialKeyListener(key, xx, yy):
    global camera_pos, camera_height

    cx, cy, cz = camera_pos
    turn = 0.05

    if key == GLUT_KEY_RIGHT:
        cx, cy = orbitShift(cx, cy, turn)

    if key == GLUT_KEY_LEFT:
        cx, cy = orbitShift(cx, cy, -turn)

    if key == GLUT_KEY_UP:
        cz += 5
    if key == GLUT_KEY_DOWN:
        cz -= 5

    if cz < 5:
        cz = 5

    camera_pos = (cx, cy, cz)



def stepVector(angle_deg, distance):
    r = math.radians(angle_deg)
    dx = -distance * math.sin(r)
    dy = -distance * math.cos(r)
    return dx, dy



def gunOffsetCalc(px, py, ang, dist):
    r = math.radians(ang)
    ox = px + dist * math.cos(r)
    oy = py + dist * math.sin(r)
    return ox, oy


def camCalc(px, py, ang, dist):
    r = math.radians(ang)
    cx = px - dist * math.cos(r)
    cy = py - dist * math.sin(r)
    return cx, cy


def cameraLookPoint(px, py, ang, dist):
    r = math.radians(ang)
    lx = px + dist * math.cos(r)
    ly = py + dist * math.sin(r)
    return lx, ly


def mouseListener(button, state, x, y):
    global shots, playerX, playerY, playerFacing, firstPersonFlag

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        shotAngle = playerFacing - 90
        bx, by = gunOffsetCalc(playerX, playerY, shotAngle, 25)
        shots.append([bx, by, shotAngle])

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        firstPersonFlag = not firstPersonFlag


def setupCamera():
    global camera_pos, fovY, firstPersonFlag
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if firstPersonFlag:
             
        gunAngle = playerFacing - 90
        camX, camY = camCalc(playerX, playerY, gunAngle, -20)
        camZ = 60
        lookX, lookY = cameraLookPoint(camX, camY, gunAngle, 100)

        gluLookAt(camX, camY, camZ,
                  lookX, lookY, camZ,
                  0, 0, 1)
        return

    x, y, z = camera_pos
    gluLookAt(x, y, z,
              0, 0, 0,
              0, 0, 1)


def enemyCreate():
    x = randomRange(-edge_limit + 40, edge_limit - 40)
    y = randomRange(-edge_limit + 40, edge_limit - 40)
    baseScale = randomRange(8, 12) / 10.0
    return [x, y, baseScale]

def randomRange(a, b):
    global rand_var
    rand_var = (rand_var * 73 + 19) % 1000
    t = rand_var / 1000.0
    return a + (b - a) * t

    x, y, z = camera_pos
    gluLookAt(x, y, z,
              0, 0, 0,
              0, 0, 1)


def calc(angle, speed):
    r = math.radians(angle)
    vx = speed * math.cos(r)
    vy = speed * math.sin(r)
    return vx, vy

def drawBulletCube(x, y, size=4):
    glPushMatrix()
    glTranslatef(x, y, 48.0)   
    glScalef(size, size, size)
    glColor3f(1, 0, 0)
    glutSolidCube(1)
    glPopMatrix()

def drawShots():
    for s in shots:
        drawBulletCube(s[0], s[1])

def cheatRotate():
    global playerFacing
    playerFacing = (playerFacing + 0.3) % 360
    
def idle():
    global shots, enemyScale, enemyScaleDir,cheatMode, enemyFrame, missed,gameOver
    if cheatMode and not gameOver:
        cheatRotate()
        handleCheatMode()
    enemyFrame += 1
    if enemyFrame % 18 == 0:
        enemyScale += enemyScaleDir * 0.02
        if enemyScale > 1.2:
            enemyScaleDir = -1
        if enemyScale < 0.8:
            enemyScaleDir = 1

    updated = []
    for s in shots:
        ang = s[2]
        vx, vy = calc(ang, shot_speed)
        s[0] += vx
        s[1] += vy

        if (-edge_limit < s[0] < edge_limit) and (-edge_limit < s[1] < edge_limit):
            updated.append(s)
        else:

            missed += 1
            print(f"Player Bullet Missed: {missed}")

    shots = updated

    enemyMove()
    bulletEnemyCollision()
    enemyPlayerCollision()

    if missed >= 10:
        print(f"Game Over | Final Score: {score}")
        gameOver = True 

    glutPostRedisplay()



def tilesCalc(x,i,y,j,size):
    x1 = x + j * size
    x2 = x1 + size
    y1 = y - i * size
    y2 = y1 - size
    return x1, x2, y1, y2


def grid():
    global GRID_LENGTH
    size = (2*GRID_LENGTH)/14
    x = -GRID_LENGTH
    y = GRID_LENGTH
    flag = True

    for i in range(14):
        for j in range(14):
            x1,x2,y1,y2 = tilesCalc(x,i,y,j,size)
            if flag:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.5, 0.95)

            glBegin(GL_QUADS)
            glVertex3f(x1, y1, 0)
            glVertex3f(x2, y1, 0)
            glVertex3f(x2, y2, 0)
            glVertex3f(x1, y2, 0)
            glEnd()

            flag = not flag

        flag = not flag


def boundary():
    x = 300
    height = 100

    glColor3f(1, 1, 0.5)
    glBegin(GL_QUADS)
    glVertex3f(-x, -x, 0)
    glVertex3f(-x,  x, 0)
    glVertex3f(-x,  x, height)
    glVertex3f(-x, -x, height)
    glEnd()

    glColor3f(1, 1, 0)
    glBegin(GL_QUADS)
    glVertex3f(x, -x, 0)
    glVertex3f(x,  x, 0)
    glVertex3f(x,  x, height)
    glVertex3f(x, -x, height)
    glEnd()

    glColor3f(0, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-x,  x, 0)
    glVertex3f( x,  x, 0)
    glVertex3f( x,  x, height)
    glVertex3f(-x,  x, height)
    glEnd()  

    glColor3f(1, 0, 1)
    glBegin(GL_QUADS)
    glVertex3f(-x, -x, 0)
    glVertex3f( x, -x, 0)
    glVertex3f( x, -x, height)
    glVertex3f(-x, -x, height)
    glEnd()
    
def enemyStatus():
    global enemies

    while len(enemies) < enemyCount:
        enemies.append(enemyCreate())

    for e in enemies:
        drawEnemy(e)
    
def drawEnemy(e):
    x, y, baseScale = e

    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(enemyScale * baseScale,
             enemyScale * baseScale,
             enemyScale * baseScale)

    glColor3f(1, 0, 0)
    glPushMatrix()
    glTranslatef(0, 0, 14)
    gluSphere(gluNewQuadric(), 15, 20, 20)
    glPopMatrix()

    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, 0, 32)
    gluSphere(gluNewQuadric(), 8, 16, 16)
    glPopMatrix()

    glPopMatrix()



def player():
    global playerX, playerY, playerFacing

    glPushMatrix()
    glTranslatef(playerX, playerY, 0)
    glRotatef(playerFacing, 0, 0, 1)

    glColor3f(0.05, 0.75, 0.05)
    glPushMatrix()
    glTranslatef(0, 0, 35)
    glScalef(28, 28, 28)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(0, 0, 60)
    gluSphere(gluNewQuadric(), 12, 20, 20)
    glPopMatrix()

    limbZ = 48
    limbX = 14
    limbLen = 35

    glColor3f(0.82, 0.72, 0.52)
    glPushMatrix()
    glTranslatef(-limbX, 0, limbZ)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 3, limbLen, 12, 12)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(limbX, 0, limbZ)
    glRotatef(90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 3, limbLen, 12, 12)
    glPopMatrix()

    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, -15, limbZ)
    glRotatef(90, 1, 0, 0)
    glRotatef(180, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 3, 2, 40, 12, 12)
    glPopMatrix()

    glColor3f(0, 0, 1)
    glPushMatrix()
    glTranslatef(-6, 0, 0)
    glRotatef(12, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 3, 6, 25, 12, 12)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(6, 0, 0)
    glRotatef(-12, 0, 0, 1)
    gluCylinder(gluNewQuadric(), 3, 6, 25, 12, 12)
    glPopMatrix()

    glPopMatrix()
    
def drawDeadPlayer():
    global  playerX   , playerY
    glPushMatrix()
    glTranslatef(playerX, playerY, 0)
    
    glRotatef(90, 1, 0, 0)
    
    player()

    glPopMatrix()
    
def handleGameOverScene():
    global enemies

    enemies.clear()

    drawDeadPlayer()


    draw_text(300, 760, f"Game is Over. Your Score is {score}.")
    draw_text(300, 730, 'Press "R" to RESTART the Game.')

def enemyMove():
    global enemies, playerX, playerY

    speed = 0.0015  

    for e in enemies:
        ex, ey, baseScale = e

        dx = playerX - ex
        dy = playerY - ey
        dist = math.sqrt(dx*dx + dy*dy)

        if dist > 0.1:
            dx /= dist
            dy /= dist

            ex += dx * speed
            ey += dy * speed

            if (-edge_limit < ex < edge_limit) and (-edge_limit < ey < edge_limit):
                e[0] = ex
                e[1] = ey

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setupCamera()
    grid()
    boundary()
    if gameOver:
         handleGameOverScene()
    else:
        player()
        drawShots()
        enemyStatus()

    draw_shapes()
    if gameOver == False:
         draw_text(10, 710, f"Player Life Remaining: {life}")
         draw_text(10, 680, f"Game Score: {score}")
         draw_text(10, 650, f"Player Bullet Missed: {missed}")

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D OpenGL Intro")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()


