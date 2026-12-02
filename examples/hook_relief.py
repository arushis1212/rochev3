"""Replay clearances and the three-point load path of the receiving hook in mm and N."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / 'cad' / 'receiver_wrist' / 'hook_relief'


def cut_limits(dimensions):
    u, v = dimensions['center_uv_mm']
    eu, ev = dimensions['per_setup_uv_error_mm']
    radius = dimensions['nominal_cutter_diameter_mm'] / 2 + dimensions['effective_tool_radius_error_mm']
    return dict(
        cheek_clearance_mm=u - eu - radius - dimensions['primary_cheek_u_mm'],
        minimum_web_mm=v - ev - radius - dimensions['outer_floor_v_mm'],
        minimum_overlap_mm=2 * (dimensions['entry_depth_each_side_mm'] - dimensions['per_setup_depth_error_mm']
                                - dimensions['blank_half_thickness_mm']),
    )


def verify():
    dims = json.loads((HERE/'dimensions.json').read_text())
    with (HERE/'grip_loads.csv').open() as file:
        loads = list(csv.DictReader(file))
    offsets = dims['protected_pressure_offsets_w_mm'] + [0.]
    radius = dims['nominal_yarn_radius_mm']
    worst_force = worst_torque = 0.
    lowest_slack = math.inf
    for row in loads:
        total = [0., 0., 0.]
        moment = [0., 0., 0.]
        normals = []
        for j, (side, w) in enumerate(zip((1, 1, -1), offsets)):
            fx, fy, fz = [float(row[f's{j}_{axis}_N']) for axis in 'uvw']
            normal = side * fx
            normals.append(normal)
            lowest_slack = min(lowest_slack, .24 * normal - math.hypot(fy, fz))
            if normal < -1e-10:
                raise ValueError('A jaw face would have to pull the yarn')
            x = -side * radius
            for k, value in enumerate((fx, fy, fz)):
                total[k] += value
            for k, value in enumerate((-w * fy, w * fx - x * fz, x * fy)):
                moment[k] += value
        if max(sum(normals[:2]), normals[2]) > .08 + 1e-10:
            raise ValueError('Per-face pressure exceeds the modeled cap')
        if abs(sum(normals) - float(row['total_normal_N'])) > 2e-9:
            raise ValueError('Original preload changed')
        target = [float(row[f'required_{axis}_N']) for axis in 'uvw']
        worst_force = max(worst_force, math.dist(total, target))
        worst_torque = max(worst_torque, math.hypot(*moment))
    return dict(endpoints=len(loads), max_force_error_N=worst_force,
                max_torque_error_Nmm=worst_torque, minimum_friction_slack_N=lowest_slack,
                **cut_limits(dims))


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
