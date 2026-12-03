import copy
import json
from pathlib import Path
import unittest

from cad.accumulator_service.open_discharge.replay import run


class OpenDischargeTests(unittest.TestCase):
    data = json.loads((Path(__file__).resolve().parents[1] / 'cad' / 'accumulator_service'
                       / 'open_discharge' / 'operating_point.json').read_text())

    def test_guide_and_inlet_balance(self):
        result = run(self.data)
        self.assertAlmostEqual(result['required_guide_end_force_mN'], 33.26822, places=5)
        self.assertGreater(result['open_outlet_mark_displacement_mm'], 1.37)

    def test_omitting_a_loaded_surface_breaks_equilibrium(self):
        sample = copy.deepcopy(self.data)
        sample['steel_contacts'] = [c for c in sample['steel_contacts'] if c['part'] != 'sliding_yoke']
        with self.assertRaises(ValueError):
            run(sample)
