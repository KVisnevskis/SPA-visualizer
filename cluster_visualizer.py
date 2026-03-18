from PyQt5.QtGui import QVector3D
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QFrame, QSlider, QLabel, QComboBox, QLineEdit, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt, QTimer
import numpy as np
from data_utils import quat_to_axes, roll_pitch_to_matrix, unscale_phi
from visual_items import ScenicGLViewWidget, add_environment, draw_axes, make_cube

class ClusterVisualizer(QWidget):
    def __init__(self, data):
        super().__init__()
        self.setWindowTitle("Cluster Orientation Visualizer")
        if not data:
            raise ValueError("No tabular runs were found in the selected HDF5 file.")
        self.data = data
        self.current_run = list(data.keys())[0]
        self.playing = False
        self.dynamic_items = []
        self.timer = QTimer()
        self.timer.timeout.connect(self.advance_frame)
        scene_center, scene_extent, floor_z = self._scene_environment()

        # === Main layout ===
        main_layout = QVBoxLayout(self)

        # === Slider (top, full width) ===
        self.slider = QSlider()
        self.slider.setOrientation(Qt.Horizontal)
        self.slider.valueChanged.connect(self.update_frame)
        main_layout.addWidget(self.slider)

        # === Bottom layout: 3D view (left) + controls (right) ===
        bottom_layout = QHBoxLayout()
        main_layout.addLayout(bottom_layout)

        # === 3D View ===
        self.gl_view = ScenicGLViewWidget()
        self.gl_view.setCameraPosition(
            pos=QVector3D(*scene_center),
            distance=max(scene_extent * 4.0, 1.4),
            elevation=18,
            azimuth=-55,
        )
        self.bending_label = QLabel(self.gl_view)
        self.bending_label.setText("Bending Angle: --")
        self.bending_label.setStyleSheet(
            "color: white;"
            "background-color: rgba(17, 31, 49, 180);"
            "border: 1px solid rgba(255, 255, 255, 35);"
            "border-radius: 10px;"
            "padding: 8px 12px;"
            "font-weight: 600;"
        )
        self.bending_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.bending_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.bending_label.move(16, 16)
        self.bending_label.adjustSize()
        bottom_layout.addWidget(self.gl_view, stretch=4)

        # === Right-side control panel ===
        control_panel = QFrame()
        control_layout = QVBoxLayout(control_panel)
        bottom_layout.addWidget(control_panel, stretch=1)

        # === Control Widgets ===
        self.dropdown = QComboBox()
        self.dropdown.addItems(data.keys())
        self.dropdown.currentTextChanged.connect(self.on_run_changed)

        self.time_label = QLabel("Time: 0.0 s")
        self.play_button = QPushButton("Play")
        self.play_button.clicked.connect(self.toggle_playback)

        rotation_sources = ["base quaternion", "tip quaternion", "no yaw quaternion"]

        self.box1_source = QComboBox()
        self.box1_source.addItems(rotation_sources)
        self.box1_source.currentTextChanged.connect(self.update_frame)
        self.box2_source = QComboBox()
        self.box2_source.addItems(rotation_sources)
        self.box2_source.currentTextChanged.connect(self.update_frame)
        self.pos1_source, self.static_pos1_inputs = self._make_pos_selector(default=(-0.1, 0, 0))
        self.pos2_source, self.static_pos2_inputs = self._make_pos_selector(default=( 0.1, 0, 0))
        self.box1_source.setCurrentText("base quaternion")
        self.box2_source.setCurrentText("tip quaternion")
        self.pos1_source.setCurrentText("base position")
        self.pos2_source.setCurrentText("tip position")

        # === Add Controls to Right Panel ===
        control_layout.addWidget(QLabel("Select Run:"))
        control_layout.addWidget(self.dropdown)

        control_layout.addWidget(QLabel("Box 1 Rotation Source:"))
        control_layout.addWidget(self.box1_source)
        control_layout.addLayout(self._static_input_layout("Box 1 Position Source", self.pos1_source, self.static_pos1_inputs))

        control_layout.addWidget(QLabel("Box 2 Rotation Source:"))
        control_layout.addWidget(self.box2_source)
        control_layout.addLayout(self._static_input_layout("Box 2 Position Source", self.pos2_source, self.static_pos2_inputs))

        control_layout.addWidget(self.play_button)
        control_layout.addWidget(self.time_label)

        # === Setup grid and slider ===
        add_environment(self.gl_view, center=scene_center[:2], size=max(scene_extent * 4.8, 1.8), floor_z=floor_z)
        self.slider.setMinimum(0)
        self.slider.setMaximum(len(self.data[self.current_run]) - 1)
        self.slider.setValue(0)

        self.update_frame()


    def _make_pos_selector(self, default=(0.0, 0.0, 0.0)):
        selector = QComboBox()
        selector.addItems(["base position", "tip position", "static"])
        selector.currentTextChanged.connect(self.update_frame)
        inputs = [QLineEdit(str(val)) for val in default]
        for inp in inputs:
            inp.textChanged.connect(self.update_frame)
        return selector, inputs

    def _static_input_layout(self, label, combo, inputs):
        layout = QVBoxLayout()
        layout.addWidget(QLabel(label))
        layout.addWidget(combo)
        row = QHBoxLayout()
        for inp in inputs:
            inp.setMaximumWidth(50)
            row.addWidget(inp)
        layout.addLayout(row)
        return layout

    def _scene_environment(self):
        points = []
        for df in self.data.values():
            for cols in (["BP_X", "BP_Y", "BP_Z"], ["TP_X", "TP_Y", "TP_Z"]):
                if set(cols).issubset(df.columns):
                    points.append(df[cols].to_numpy(dtype=float))

        if not points:
            return np.array([0.0, 0.0, 0.0]), 0.5, -0.05

        stacked = np.vstack(points)
        mins = stacked.min(axis=0)
        maxs = stacked.max(axis=0)
        span = np.maximum(maxs - mins, 0.18)
        center = (mins + maxs) / 2
        extent = max(span[0], span[1], span[2])
        floor_z = mins[2] - max(span[2] * 0.22, 0.05)
        return center, extent, floor_z

    def get_position(self, row, source, static_inputs):
        if source == "base position":
            columns = ['BP_X', 'BP_Y', 'BP_Z']
        elif source == "tip position":
            columns = ['TP_X', 'TP_Y', 'TP_Z']
        elif source == "static":
            try:
                return np.array([float(inp.text()) for inp in static_inputs])
            except ValueError:
                return np.array([0.0, 0.0, 0.0])
        else:
            return np.array([0.0, 0.0, 0.0])

        if set(columns).issubset(row.index):
            return row[columns].values
        return np.array([0.0, 0.0, 0.0])

    def get_rotation_matrix(self, row, source):
        if source == "base quaternion":
            columns = ['BR_X', 'BR_Y', 'BR_Z', 'BR_W']
            if set(columns).issubset(row.index):
                return quat_to_axes(row[columns].values)
        elif source == "tip quaternion":
            columns = ['TR_X', 'TR_Y', 'TR_Z', 'TR_W']
            if set(columns).issubset(row.index):
                return quat_to_axes(row[columns].values)
        elif source == "no yaw quaternion":
            columns = ['q_no_yaw_x', 'q_no_yaw_y', 'q_no_yaw_z', 'q_no_yaw_w']
            if set(columns).issubset(row.index):
                return quat_to_axes(row[columns].values)
        elif source == "base rotation matrix":
            if 'R_mat' in row.index:
                return row['R_mat']
        elif source == "roll and pitch":
            if {'roll', 'pitch'}.issubset(row.index):
                return roll_pitch_to_matrix(row['roll'], row['pitch'])
        elif source == "roll and pitch cf":
            if {'cf_roll', 'cf_pitch'}.issubset(row.index):
                return roll_pitch_to_matrix(row['cf_roll'], row['cf_pitch'])
        return np.eye(3)

    def get_phi_degrees(self, row):
        if "phi" not in row.index:
            return None
        return np.degrees(unscale_phi(row["phi"]))

    def update_frame(self):
        for item in self.dynamic_items:
            self.gl_view.removeItem(item)
        self.dynamic_items.clear()

        df = self.data[self.current_run]
        row = df.iloc[self.slider.value()]
        self.time_label.setText(f"Time: {row['Time']:.3f} s")
        phi_angle = self.get_phi_degrees(row)
        phi_text = "--" if phi_angle is None else f"{phi_angle:.1f} deg"
        self.bending_label.setText(f"Bending Angle: {phi_text}")
        self.bending_label.adjustSize()

        pos1 = self.get_position(row, self.pos1_source.currentText(), self.static_pos1_inputs)
        pos2 = self.get_position(row, self.pos2_source.currentText(), self.static_pos2_inputs)

        for pos, source, color, scale in [
            (pos1, self.box1_source.currentText(), (1, 1, 0, 0.8), (0.1, 0.07, 0.07)),
            (pos2, self.box2_source.currentText(), (0, 1, 1, 0.8), (0.07, 0.07, 0.1)),
        ]:
            R = self.get_rotation_matrix(row, source)
            cube = make_cube(size=0.02, color=color)
            cube.translate(*pos)
            self.gl_view.addItem(cube)
            self.dynamic_items.append(cube)
            draw_axes(self.gl_view, pos, R, scale=scale, dynamic_list=self.dynamic_items)

    def on_run_changed(self, run_name):
        self.current_run = run_name
        self.slider.setMaximum(len(self.data[run_name]) - 1)
        self.slider.setValue(0)
        self.stop_playback()
        self.update_frame()

    def toggle_playback(self):
        if self.playing:
            self.stop_playback()
        else:
            self.start_playback()

    def start_playback(self):
        self.playing = True
        self.play_button.setText("Pause")
        self.advance_frame()

    def stop_playback(self):
        self.playing = False
        self.play_button.setText("Play")
        self.timer.stop()

    def advance_frame(self):
        df = self.data[self.current_run]
        idx = self.slider.value()
        if idx >= len(df) - 1:
            self.stop_playback()
            return
        self.slider.setValue(idx + 1)
        delay_ms = int((df.iloc[idx + 1]['Time'] - df.iloc[idx]['Time']) * 1000)
        self.timer.start(max(delay_ms, 1))
