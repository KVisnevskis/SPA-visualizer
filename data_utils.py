import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation as R

PHI_SCALE_LO = -3.7209747332331133
PHI_SCALE_HI = 0.8603594529295504


def quat_to_axes(quat):
    rot = R.from_quat(quat)
    return rot.as_matrix()


def unscale_signed_unit_range(value, lo, hi):
    return lo + ((value + 1.0) * 0.5) * (hi - lo)


def unscale_phi(phi_value):
    return unscale_signed_unit_range(phi_value, PHI_SCALE_LO, PHI_SCALE_HI)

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
