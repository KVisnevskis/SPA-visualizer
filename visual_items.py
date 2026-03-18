import numpy as np
from OpenGL import GL
from PyQt5 import QtCore, QtGui
from pyqtgraph.opengl import GLGridItem, GLLinePlotItem, GLMeshItem, GLViewWidget, MeshData


class ScenicGLViewWidget(GLViewWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Fallback solid color used by pyqtgraph during non-visual render paths.
        self.setBackgroundColor(168, 201, 226)

    def paint(self, *, region, viewport, useItemNames=False):
        self.setProjection(region, viewport)
        self.setModelview()

        if useItemNames:
            bgcolor = self.opts["bgcolor"]
            GL.glClearColor(*bgcolor)
            GL.glClear(GL.GL_DEPTH_BUFFER_BIT | GL.GL_COLOR_BUFFER_BIT)
            self.drawItemTree(useItemNames=useItemNames)
            return

        self._paint_sky()
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
        self.drawItemTree(useItemNames=False)

    def _paint_sky(self):
        painter = QtGui.QPainter(self)
        rect = painter.viewport()

        sky = QtGui.QLinearGradient(0, 0, 0, rect.height())
        sky.setColorAt(0.0, QtGui.QColor(46, 88, 138))
        sky.setColorAt(0.52, QtGui.QColor(137, 184, 222))
        sky.setColorAt(1.0, QtGui.QColor(241, 226, 204))
        painter.fillRect(rect, sky)

        glow = QtGui.QRadialGradient(
            QtCore.QPointF(rect.width() * 0.82, rect.height() * 0.18),
            rect.height() * 0.55,
        )
        glow.setColorAt(0.0, QtGui.QColor(255, 249, 220, 115))
        glow.setColorAt(0.45, QtGui.QColor(255, 239, 205, 48))
        glow.setColorAt(1.0, QtGui.QColor(255, 239, 205, 0))
        painter.fillRect(rect, glow)

        haze_rect = QtCore.QRectF(0, rect.height() * 0.54, rect.width(), rect.height() * 0.32)
        haze = QtGui.QLinearGradient(0, haze_rect.top(), 0, haze_rect.bottom())
        haze.setColorAt(0.0, QtGui.QColor(255, 255, 255, 44))
        haze.setColorAt(1.0, QtGui.QColor(255, 255, 255, 0))
        painter.fillRect(haze_rect, haze)
        painter.end()

def make_cube(size=0.02, color=(1, 1, 1, 1)):
    verts = np.array([
        [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
        [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
    ]) * (size / 2)
    faces = np.array([
        [0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7],
        [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6],
        [1, 2, 6], [1, 6, 5], [3, 0, 4], [3, 4, 7]
    ])
    meshdata = MeshData(vertexes=verts, faces=faces)
    return GLMeshItem(meshdata=meshdata, smooth=False, drawEdges=True, color=color, shader='shaded')

def draw_axes(gl_view, origin, rotation_matrix, scale=(0.1, 0.1, 0.1), dynamic_list=None):
    colors = [(1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1)]
    for i in range(3):
        axis = rotation_matrix[:, i] * scale[i]
        line = GLLinePlotItem(pos=np.array([origin, origin + axis]), color=colors[i], width=3)
        gl_view.addItem(line)
        if dynamic_list is not None:
            dynamic_list.append(line)

def make_ground_plane(size=2.0, center=(0.0, 0.0), z=0.0):
    half = size / 2
    cx, cy = center
    verts = np.array(
        [
            [cx - half, cy - half, z],
            [cx + half, cy - half, z],
            [cx + half, cy + half, z],
            [cx - half, cy + half, z],
        ],
        dtype=float,
    )
    faces = np.array([[0, 1, 2], [0, 2, 3]])
    face_colors = np.array(
        [
            [0.80, 0.74, 0.63, 1.0],
            [0.73, 0.68, 0.59, 1.0],
        ],
        dtype=float,
    )
    meshdata = MeshData(vertexes=verts, faces=faces, faceColors=face_colors)
    plane = GLMeshItem(
        meshdata=meshdata,
        smooth=False,
        shader="shaded",
        drawFaces=True,
        drawEdges=False,
    )
    plane.setGLOptions("opaque")
    return plane


def add_environment(gl_view, center=(0.0, 0.0), size=2.0, floor_z=0.0):
    ground = make_ground_plane(size=size, center=center, z=floor_z)
    gl_view.addItem(ground)

    coarse_grid = GLGridItem(color=(118, 98, 76, 115))
    coarse_grid.setSize(size, size)
    coarse_grid.setSpacing(size / 10, size / 10)
    coarse_grid.translate(center[0], center[1], floor_z + 0.002)
    gl_view.addItem(coarse_grid)

    fine_grid = GLGridItem(color=(255, 255, 255, 26))
    fine_grid.setSize(size, size)
    fine_grid.setSpacing(size / 25, size / 25)
    fine_grid.translate(center[0], center[1], floor_z + 0.003)
    gl_view.addItem(fine_grid)
