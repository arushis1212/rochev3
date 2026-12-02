"""Replay the four crown loads and integrate the finite cheek bearing strips."""
import json
from pathlib import Path

import numpy as np

from .receiver_crown_load import verify

CASE = Path(__file__).resolve().parents[1] / 'cad/receiver_wrist/four_crown/withdrawal/calibration.json'


def replay():
    loads, torque = verify(CASE)
    case = json.loads(CASE.read_bytes())
    rows = case['cheek_bearing']
    intervals = sorted(row['material_interval_mm'] for row in rows)
    if any(a >= b for a,b in intervals) or any(b > c + 1e-10 for (_,b),(c,_) in zip(intervals,intervals[1:])):
        raise ValueError('Invalid cheek pressure intervals')
    length = np.array([r['world_contact_length_mm'] for r in rows])
    covered = np.array([r['on_single_trimmed_face_mm'] for r in rows])
    pressure = np.array([r['normal_line_pressure_N_per_mm'] for r in rows])
    np.testing.assert_allclose(covered, length, atol=1e-7, rtol=0.)
    if np.any(length <= 0) or np.any(pressure < 0):
        raise ValueError('Invalid compressive bearing')
    forces = length * pressure
    np.testing.assert_allclose(forces, [r['normal_force_N'] for r in rows], atol=1e-11, rtol=0.)
    return dict(withdrawal_mm=case['keeper_travel_mm'], crown_normal_mN=(1000*loads).tolist(),
                shaft_torque_Nmm=torque, cheek_force_mN=1000*forces.sum(),
                peak_cheek_line_load_N_per_mm=pressure.max())


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
