"""Available donor length under a constant-edge-strain carriage sweep, in mm."""
import json
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parents[1] / 'cad/outlet_shoe/accumulator.json'


def available(data, rise_mm):
    """Return released rest length and its local derivative per mm of rise."""
    if not 0 <= rise_mm <= data['upper_stop_mm'] - data['carriage_height_mm']:
        raise ValueError('Requested height is outside the available carriage travel')
    marks = np.asarray(data['material_mm'])
    rest = np.diff(marks)
    if np.any(rest <= 0):
        raise ValueError('Material marks must increase')
    edges = np.diff(data['centerline_mm'], axis=0)
    stretch = np.linalg.norm(edges, axis=1) / rest
    weights = np.interp(marks, marks[data['guide_nodes']], [0., 1., 1., 0.])
    slope = np.diff(weights)
    edges[:, 2] += rise_mm * slope
    size = np.linalg.norm(edges, axis=1)
    return float(np.sum(rest-size/stretch)), float(-np.sum(edges[:, 2]*slope/(size*stretch)))


if __name__ == '__main__':
    case = json.loads(DATA.read_bytes())
    travel = case['upper_stop_mm'] - case['carriage_height_mm']
    release, derivative = available(case, travel)
    print(f'{travel:.6f} mm of carriage rise releases {release:.6f} mm at constant edge strain.')
    print(f'Terminal release per mm of rise is {derivative:.6f}.')
