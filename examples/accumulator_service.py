"""Replay five poses of the eccentric support on the accumulator's existing transverse axis."""
import json
import math
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1]/'cad'/'accumulator_service'


def gaps(spec, height_mm, angle_deg):
    bottom = height_mm - spec['carrier_to_underside_mm']
    shaft = spec['pivot_xyz_mm'][2]
    nose = shaft - spec['cam_eccentricity_mm'] * math.cos(math.radians(angle_deg))
    return bottom - nose - spec['cam_outer_radius_mm'], bottom - shaft - spec['support_pin_diameter_mm']/2


def verify():
    spec = json.loads((FOLDER/'dimensions.json').read_text())
    poses = json.loads((FOLDER/'poses.json').read_text())
    for state in poses:
        actual = gaps(spec, state['z_mm'], state['angle_deg'])
        expected = state['nose_to_carrier_mm'], state['pin_to_carrier_mm']
        if max(abs(a-b) for a,b in zip(actual, expected)) > 1e-7:
            raise ValueError('Pose differs from the solid geometry')
    return poses


if __name__ == '__main__':
    for pose in verify():
        print(f"{pose['state']:12s} carrier {pose['z_mm']:9.5f} mm   crank {pose['angle_deg']:9.5f} deg"
              f"   dowel gap {pose['nose_to_carrier_mm']:7.4f} mm   pin gap {pose['pin_to_carrier_mm']:7.4f} mm")
