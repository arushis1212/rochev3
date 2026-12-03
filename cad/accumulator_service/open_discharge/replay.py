"""Rebuild the G01 guide, open outlet and three-pulley equilibrium, in mm and N."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'inlet_grip'))
from check_equilibrium import at, evaluate, norm, sub, times


def run(d):
    q = d['yarn_xyz_mm']
    reactions = []
    for contact in d['steel_contacts']:
        i, t = contact['edge'], contact['t']
        load = contact['load_N']
        if not 0 <= t <= 1 or load <= 0:
            raise ValueError('Invalid compressive steel contact')
        center = at(q[i], q[i + 1], t)
        radial = sub(center, contact['nearest_steel_world_mm'])
        if abs(norm(radial) - d['radius_mm']) > 1e-7:
            raise ValueError('Loaded yarn surface has lost contact with ' + contact['part'])
        force = times(radial, load / norm(radial))
        reactions.extend(((i, times(force, 1-t)), (i+1, times(force, t))))
    balance = evaluate(d, steel_node_forces=reactions)
    cut = balance['outlet_required_external_force_N']
    outlet = d['material_mm'].index(d['outlet_material_mm'])
    if (norm(sub(cut, d['guide_end_required_force_N'])) > 1e-7
            or balance['maximum_free_yarn_component_N'] > 1e-6
            or abs(balance['carriage_vertical_residual_N']) > 1e-6
            or balance['maximum_loaded_groove_error_mm'] > 1e-7
            or balance['max_registered_material_motion_mm'] > d['registry_limit_mm']):
        raise ValueError(balance)
    return dict(guide_end_material_mm=d['material_mm'][0], required_guide_end_force_N=cut,
                required_guide_end_force_mN=1000 * norm(cut),
                open_outlet_mark_displacement_mm=norm(sub(q[outlet], d['previous_outlet_position_mm'])),
                maximum_free_yarn_residual_uN=1e6 * balance['maximum_free_yarn_component_N'],
                carriage_residual_uN=1e6 * balance['carriage_vertical_residual_N'],
                peak_inlet_motion_mm=balance['max_registered_material_motion_mm'])


if __name__ == '__main__':
    print(json.dumps(run(json.loads((HERE / 'operating_point.json').read_bytes())), indent=2))
