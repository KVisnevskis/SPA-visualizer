import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation as R

def quat_to_axes(quat):
    rot = R.from_quat(quat)
    return rot.as_matrix()

def load_h5_data(filepath):
    runs = {}
    with pd.HDFStore(filepath, mode="r") as store:
        for key in store.keys():
            if not key.startswith("/runs/"):
                continue
            try:
                df = store.get(key)
            except Exception as e:
                print(f"Skipping {key}: {e}")
                continue

            if isinstance(df, pd.DataFrame):
                runs[key.rsplit("/", 1)[-1]] = df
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
