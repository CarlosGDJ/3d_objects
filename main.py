from math import cos, radians, sin
from random import Random

from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT,
    GL_DEPTH_BUFFER_BIT,
    GL_DEPTH_TEST,
    GL_MODELVIEW,
    GL_POLYGON_OFFSET_FILL,
    GL_PROJECTION,
    GL_QUADS,
    glBegin,
    glClear,
    glClearColor,
    glColor3fv,
    glEnable,
    glEnd,
    glLoadIdentity,
    glMatrixMode,
    glMultMatrixf,
    glPolygonOffset,
    glPopMatrix,
    glPushMatrix,
    glRotatef,
    glScalef,
    glTranslatef,
    glVertex3f,
    glViewport,
)
from OpenGL.GLU import gluLookAt, gluPerspective
from OpenGL.GLUT import (
    GLUT_DEPTH,
    GLUT_DOUBLE,
    GLUT_RGB,
    glutCreateWindow,
    glutDisplayFunc,
    glutInit,
    glutInitDisplayMode,
    glutInitWindowPosition,
    glutInitWindowSize,
    glutMainLoop,
    glutPostRedisplay,
    glutReshapeFunc,
    glutSwapBuffers,
    glutTimerFunc,
)


WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800

GREEN_PALETTE = (
    (0.10, 0.45, 0.21),
    (0.14, 0.56, 0.27),
    (0.19, 0.75, 0.39),
    (0.23, 0.82, 0.43),
)
BLACK = (0.08, 0.08, 0.08)

CUBES = []

VIEWPORTS = (
    (0.0, 0.5, "soft_perspective"),
    (0.5, 0.5, "front"),
    (0.0, 0.0, "right"),
    (0.5, 0.0, "perspective"),
)


def stable_hash(x, y, z):
    return ((x + 17) * 73856093) ^ ((y + 31) * 19349663) ^ ((z + 47) * 83492791)


def cube_color(x, y, z):
    rng = Random(stable_hash(x, y, z))
    return GREEN_PALETTE[rng.randrange(len(GREEN_PALETTE))]


def add_cube(store, x, y, z, color):
    store[(x, y, z)] = color


def add_hollow_cuboid(store, x0, y0, z0, width, height, depth, color_fn):
    for x in range(x0, x0 + width):
        for y in range(y0, y0 + height):
            for z in range(z0, z0 + depth):
                on_surface = (
                    x in (x0, x0 + width - 1)
                    or y in (y0, y0 + height - 1)
                    or z in (z0, z0 + depth - 1)
                )
                if on_surface:
                    add_cube(store, x, y, z, color_fn(x, y, z))


def add_face_details(store, x0, y0, z_front):
    pattern = {
        (1, 5), (2, 5), (1, 4), (2, 4),
        (5, 5), (6, 5), (5, 4), (6, 4),
        (5, 1), (5, 2), (2, 1), (2, 2), (3, 3), (4, 3), (3, 2), (4, 2), (3, 1), (4, 1),
        (2, 0), (5, 0),
        
    }
    for px, py in pattern:
        add_cube(store, x0 + px, y0 + py, z_front, BLACK)


def build_creeper():
    cubes = {}

    # Pies: 8x6x4, separados 2 cubos en el eje Z.
    add_hollow_cuboid(cubes, 0, 0, 0, 8, 6, 4, cube_color)
    add_hollow_cuboid(cubes, 0, 0, 6, 8, 6, 4, cube_color)

    # Cuerpo: 8x12x4, solapa 1 cubo con cada pie.
    add_hollow_cuboid(cubes, 0, 5, 3, 8, 12, 4, cube_color)

    # Cabeza: 8x8x8 centrada con el cuerpo.
    add_hollow_cuboid(cubes, 0, 17, 1, 8, 8, 8, cube_color)

    # Cara sobre la cara frontal de la cabeza.
    add_face_details(cubes, 0, 17, 0)

    xs = [x for x, _, _ in cubes]
    ys = [y for _, y, _ in cubes]
    zs = [z for _, _, z in cubes]

    center_x = (min(xs) + max(xs) + 1) / 2.0
    center_y = (min(ys) + max(ys) + 1) / 2.0
    center_z = (min(zs) + max(zs) + 1) / 2.0

    centered = []
    for (x, y, z), color in cubes.items():
        centered.append((x - center_x + 0.5, y - center_y + 0.5, z - center_z + 0.5, color))
    return centered


def color_cube(color):
    half = 0.5
    vertices = (
        (-half, -half, half),
        (half, -half, half),
        (half, half, half),
        (-half, half, half),
        (-half, -half, -half),
        (half, -half, -half),
        (half, half, -half),
        (-half, half, -half),
    )
    faces = (
        (0, 1, 2, 3),
        (1, 5, 6, 2),
        (5, 4, 7, 6),
        (4, 0, 3, 7),
        (3, 2, 6, 7),
        (4, 5, 1, 0),
    )

    glColor3fv(color)
    glBegin(GL_QUADS)
    for face in faces:
        for index in face:
            glVertex3f(*vertices[index])
    glEnd()


def draw_creeper():
    for x, y, z, color in CUBES:
        glPushMatrix()
        glTranslatef(x, y, z)
        color_cube(color)
        glPopMatrix()


def apply_ortho(bounds, aspect):
    half_h = bounds / 2.0
    half_w = half_h * aspect
    left = -half_w
    right = half_w
    bottom = -half_h
    top = half_h
    from OpenGL.GL import glOrtho

    glOrtho(left, right, bottom, top, -80.0, 80.0)


def apply_cabinet_projection():
    angle = radians(45.0)
    shear = [
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.5 * cos(angle), 0.5 * sin(angle), 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]
    glMultMatrixf(shear)


def set_projection(kind, aspect):
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    if kind == "perspective":
        gluPerspective(28.0, aspect, 1.0, 200.0)
        return
    if kind == "soft_perspective":
        gluPerspective(34.0, aspect, 1.0, 220.0)
        return

    apply_ortho(52.0, aspect)
    if kind == "cabinet":
        apply_cabinet_projection()


def set_camera(kind):
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if kind == "front":
        gluLookAt(0.0, 0.0, -48.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    elif kind == "right":
        gluLookAt(48.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    elif kind == "soft_perspective":
        gluLookAt(8.0, 30.0, -82.0, 0.0, 2.0, 0.0, 0.0, 1.0, 0.0)
    elif kind == "cabinet":
        gluLookAt(0.0, 0.0, -48.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    elif kind == "perspective":
        gluLookAt(-52.0, 34.0, -62.0, 0.0, 2.0, 0.0, 0.0, 1.0, 0.0)


def apply_model_transform(kind):
    if kind == "perspective":
        glTranslatef(0.0, -2.0, 0.0)
        glScalef(1.0, 1.0, 1.0)
    elif kind == "soft_perspective":
        glTranslatef(0.0, 6.0, 0.0)
        glRotatef(330.0, 0.0, 1.0, 0.0)
        glScalef(1.0, 1.0, 1.0)
    elif kind == "cabinet":
        glTranslatef(0.0, 9.0, 0.0)
        glRotatef(300.0, 0.0, 1.0, 0.0)
        glScalef(1.0, 1.0, 1.0)
    elif kind == "right":
        glTranslatef(0.0, -1.5, 0.0)
        glRotatef(180.0, 0.0, 1.0, 0.0)
        glScalef(1.0, 1.0, 1.0)
    else:
        glTranslatef(0.0, -1.5, 0.0)
        glScalef(1.0, 1.0, 1.0)


def render_viewport(x, y, width, height, projection_kind, camera_kind):
    glViewport(x, y, width, height)
    aspect = width / float(height if height else 1)
    set_projection(projection_kind, aspect)
    set_camera(camera_kind)
    glPushMatrix()
    apply_model_transform(camera_kind)
    draw_creeper()
    glPopMatrix()


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    for origin_x, origin_y, kind in VIEWPORTS:
        viewport_x = int(origin_x * WINDOW_WIDTH)
        viewport_y = int(origin_y * WINDOW_HEIGHT)
        viewport_w = WINDOW_WIDTH // 2
        viewport_h = WINDOW_HEIGHT // 2
        render_viewport(viewport_x, viewport_y, viewport_w, viewport_h, kind, kind)

    glutSwapBuffers()


def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT
    WINDOW_WIDTH = max(1, width)
    WINDOW_HEIGHT = max(1, height)
    glutPostRedisplay()


def timer(_value):
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)


def init_gl():
    glClearColor(1.0, 1.0, 1.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_POLYGON_OFFSET_FILL)
    glPolygonOffset(1.0, 1.0)


def main():
    global CUBES
    CUBES = build_creeper()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Actividad 1 - Creeper 3D")

    init_gl()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutTimerFunc(16, timer, 0)
    glutMainLoop()


if __name__ == "__main__":
    main()
