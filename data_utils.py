import pandas as pd
import h5py
import numpy as np
from scipy.spatial.transform import Rotation as R

def quat_to_axes(quat):
    rot = R.from_quat(quat)
    return rot.as_matrix()

def load_h5_data(filepath):
    runs = {}
    with h5py.File(filepath, 'r') as f:
        keys = list(f.keys())
    for key in keys:
        try:
            df = pd.read_hdf(filepath, key=key)
            runs[key] = df
        except Exception as e:
            print(f"Skipping {key}: {e}")
    return runs

def roll_pitch_to_matrix(roll, pitch):
    # Rotation about X (roll)
    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(roll), -np.sin(roll)],
        [0, np.sin(roll),  np.cos(roll)]
    ])

    # Rotation about Y (pitch)
    Ry = np.array([
        [ np.cos(pitch), 0, np.sin(pitch)],
        [0, 1, 0],
        [-np.sin(pitch), 0, np.cos(pitch)]
    ])

    # No yaw => Rz = identity
    return Ry @ Rx  # Apply roll after pitch