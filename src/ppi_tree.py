import sys
import math
from OpenGL.GL import *
from OpenGL.GLUT import *
import random

angle = 0.0                 
ANGLE_STEP = 4.0           
RPM = 20                    
RADIUS = 0.8   
number_of_rings = 4             

BEAMWIDTH_DEG = 20.0
half = BEAMWIDTH_DEG / 2.0  

DECAY = 0.98  
SNOW_DECAY = 0.97             
THRESH = 0.01               
star_cy = 0.53
d1 = 0.025
d2 = 0.015
snow_points = []
snow_intensities = []
SNOW_COUNT = 200
FALL_SPEED = 0.002

static_star_points = [
    (0.0, star_cy),                  
    (0.0, star_cy + d1*1.4),         
    (0.0, star_cy - d1),             
    (-d1*1.1, star_cy),                  
    (d1*1.1, star_cy),                   
    (-d2, star_cy + d2), (d2, star_cy + d2), 
    (-d2, star_cy - d2), (d2, star_cy - d2)  
]
points = []
intensities = [] 
bearings = []

def add_triangle_layer(points, y_top, y_bottom, w_top, w_bottom, dy):
    y = y_top
    den = (y_top-y_bottom)
    while y>= y_bottom:
        t = (y_top-y)/ den
        w = w_top +(w_bottom-w_top)*t

        points.append((-w,y))
        points.append((+w,y))

        y -= dy

def add_trunk(points, x_half,  y_top, y_bottom, dy):
    y = y_top
    while y>= y_bottom:
        points.append((-x_half,y))
        points.append((x_half,y))



        y-=dy

    
def build_tree_points():
    global points, bearings, intensities

    points.clear()

    dy = 0.02

   
    add_triangle_layer(points, y_top=0.50, y_bottom=0.10, w_top=0.02, w_bottom=0.20, dy=dy)

   
    add_triangle_layer(points, y_top=0.30, y_bottom=-0.10, w_top=0.04, w_bottom=0.30, dy=dy)

  
    add_triangle_layer(points, y_top=0.10, y_bottom=-0.40, w_top=0.06, w_bottom=0.45, dy=dy)

    
    add_trunk(points, x_half=0.07, y_top=-0.25, y_bottom=-0.45, dy=dy)
    bearings = [point_bearing_deg(x,y) for (x,y) in points]
    intensities = [0.0]*len(points)    
    

def point_bearing_deg(x, y):
    theta_std = math.degrees(math.atan2(y, x))      
    return (90.0 - theta_std) % 360.0               



def wrap_deg(d):
    
    return (d + 180.0) % 360.0 - 180.0


def ms_for_rpm(rpm, angle_step):
    
    return int(1000.0 * angle_step / (6.0 * rpm))


def reshape(w, h):
    side = min(w, h)
    x = (w - side) // 2
    y = (h - side) // 2
    glViewport(x, y, side, side)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_LINE_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_POINT_SMOOTH)
    glHint(GL_POINT_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

def init_snow():
    global snow_points, snow_intensities
    snow_points.clear()
    snow_intensities.clear()
    for _ in range(SNOW_COUNT):
        rx = (random.random()*2.0-1.0) * RADIUS
        ry = (random.random()*2.0-1.0) * RADIUS
        if(rx*rx+ry*ry)< (RADIUS*RADIUS):
            snow_points.append([rx,ry])
            snow_intensities.append(0.0)



    
def display():
    global points, intensities
    glClear(GL_COLOR_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    
    
    
    glColor3f(0.0, 0.21, 0.0)   
    glLineWidth(1.0)            
    
    
    for r in range(1, number_of_rings + 1): 
        ring_radius = (RADIUS / number_of_rings) * r
        
        glBegin(GL_LINE_LOOP)   
        for i in range(100):   
            theta = 2.0 * math.pi * i / 100
            glVertex2f(ring_radius * math.cos(theta), ring_radius * math.sin(theta))
        glEnd()                 

    glPointSize(2.0)
    glBegin(GL_POINTS)
    for i, (sx, sy) in enumerate(snow_points):
        if snow_intensities[i]> THRESH:
            glColor3f(snow_intensities[i], snow_intensities[i], snow_intensities[i])
            glVertex2f(sx,sy)
   
    glEnd()
    
    
    glColor3f(0.3, 1.0, 0.6)    
    glLineWidth(2.0)
    theta_sweep = math.radians(90.0 - angle)
    x_tip = RADIUS * math.cos(theta_sweep)
    y_tip = RADIUS * math.sin(theta_sweep)

    glBegin(GL_LINES)
    glVertex2f(0.0, 0.0)
    glVertex2f(x_tip, y_tip)
    glEnd()

    
    glPointSize(5.0)
    glBegin(GL_POINTS)
    for i, (x, y) in enumerate(points):
        if intensities[i] > THRESH:
            glColor3f(0.0, intensities[i], 0.0) 
            glVertex2f(x, y)
    glEnd()

    
    glPointSize(3.0)            
    glBegin(GL_POINTS)
    glColor3f(1.0, 1.0, 1.0)    
    for (sx,sy) in static_star_points:
        glVertex2f(sx,sy)
    glEnd()

    glutSwapBuffers()


def timer(value):
    global angle, intensities,bearings,points
    global snow_points, snow_intensities


   
    angle = (angle + ANGLE_STEP) % 360.0

    
    for i in range(len(points)):
        intensities[i] *= DECAY

        d = wrap_deg(bearings[i] - angle)
        if abs(d) <= half:
           
            beam_shape = 1.0 - (abs(d) / half)  # 0..1
            intensities[i] = max(intensities[i], beam_shape)

    for i in range(len(snow_points)):
        snow_intensities[i] *= SNOW_DECAY
        snow_points[i][1] -= FALL_SPEED
        if snow_points[i][1] < -RADIUS:
            snow_points[i][1] = RADIUS*0.9
            snow_points[i][0] = (random.random()*2.0-1.0)*RADIUS

        sx,sy = snow_points[i]



        if (sx*sx + sy*sy)< (RADIUS*RADIUS):
            sbearing = point_bearing_deg(sx,sy)
            sd = wrap_deg(sbearing-angle)

            if abs(sd)<= half:
                s_beam = (1.0-(abs(sd)/half))*0.9
                snow_intensities[i] = max(snow_intensities[i], s_beam)
   
    glutPostRedisplay()

    
    glutTimerFunc(ms_for_rpm(RPM, ANGLE_STEP), timer, 0)


def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(600, 600)
    glutInitWindowPosition(200, 100)
    glutCreateWindow(b"PPI")

    init()
    build_tree_points()
    init_snow()

    glutReshapeFunc(reshape)
    glutDisplayFunc(display)

    
    glutTimerFunc(ms_for_rpm(RPM, ANGLE_STEP), timer, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()
