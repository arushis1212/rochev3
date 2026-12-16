"""Reconstruct axial strain, signed internal force and elastic energy at two yarn marks."""
from math import dist, isfinite
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'cad/outlet_shoe/marked_span.json'


def axial(ends, rest, rigidity):
    if len(ends) != 2 or any(len(x) != 3 for x in ends):
        raise ValueError("Expected two points in 3-D")
    length = dist(*ends)
    if any(not isfinite(x) or x <= 0 for x in (rest, rigidity, length)):
        raise ValueError("Lengths and axial rigidity must be positive and finite")
    strain = (length - rest) / rest
    return strain, rigidity * strain, 0.5 * rigidity * rest * strain**2


def replay():
    data = json.loads(DATA.read_text())
    a, b = data['material_mm']
    fine, coarse = data['runs']
    if fine['steps'] != 2 * coarse['steps']:
        raise ValueError("Expected a two-to-one time refinement")
    rows = []
    for f, c in zip(fine['frames'], coarse['frames'], strict=True):
        t = f['t_us']
        if not isfinite(t) or c['t_us'] != t or (rows and t <= rows[-1][0]):
            raise ValueError("Sample clocks differ or repeat")
        strain, force, energy = axial(f['ends_mm'], b-a, data['axial_rigidity_N'])
        other = axial(c['ends_mm'], b-a, data['axial_rigidity_N'])[1]
        rows.append((t, strain, force, energy, abs(force-other)*1e6))
    return rows


if __name__ == '__main__':
    print('time_us   strain     force_N   energy_Nmm   difference_uN')
    for row in replay():
        print('%7.2f  %+9.6f  %+9.6f   %.8f    %.6f' % row)
