"""Replay the force and moment from four compliant receiver contacts."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def verify(path=ROOT / 'cad/receiver_wrist/four_crown/calibration.json'):
    case = json.loads(path.read_bytes())
    normals = np.array(case['face_normal_directions'])
    advance = np.array(case['crown_advance_mm'])
    forces = np.array(case['contact_tractions_N'])
    np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1., atol=1e-12, rtol=0)
    normal_load = np.sum(forces * normals, axis=1)
    expected = advance * np.array(case['normal_stiffness_N_per_mm'])
    np.testing.assert_allclose(normal_load, expected, atol=1e-11, rtol=0)
    shear = np.linalg.norm(forces - normal_load[:, None] * normals, axis=1)
    if np.any(normal_load <= 0) or np.any(shear > normal_load * case['friction'] + 1e-11):
        raise ValueError('Unilateral contact or static friction limit exceeded')
    contact_points = -(case['yarn_radius_mm'] - advance[:, None]) * normals
    contact_points[:, 2] += case['axial_pressure_centers_mm']
    np.testing.assert_allclose(forces.sum(axis=0), case['required_force_N'], atol=1e-11, rtol=0)
    moment = np.cross(contact_points, forces).sum(axis=0)
    np.testing.assert_allclose(moment, case['required_moment_Nmm'], atol=1e-11, rtol=0)
    pivot_arms = case['force_center_from_pivot_mm'] + contact_points[2:]
    torque = np.cross(pivot_arms, forces[2:]).sum(axis=0)[2]
    np.testing.assert_allclose(torque, case['required_jaw_torque_Nmm'], atol=1e-11, rtol=0)
    return normal_load, torque


if __name__ == '__main__':
    loads, torque = verify()
    print('Normal face loads in mN:', np.round(1e3 * loads, 4))
    print(f'Jaw torque: {torque:.9f} N mm')
