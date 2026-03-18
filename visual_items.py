import numpy as np
from pyqtgraph.opengl import GLLinePlotItem, MeshData, GLMeshItem, GLGridItem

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

def add_floor_grid(gl_view):
    grid = GLGridItem()
    grid.setSize(1.0, 1.0)
    grid.setSpacing(0.1, 0.1)
    grid.rotate(90, 1, 0, 0)
    grid.translate(0, 0, 0)
    gl_view.addItem(grid)
