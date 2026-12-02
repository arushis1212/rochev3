"""Replay the hardware dimensions, pressure and signed stick/slip case."""
import json
from pathlib import Path
import unittest
import numpy as np
from examples.sprung_receiver import Material,replay,size_curves

ROOT=Path(__file__).resolve().parents[1]
class ReceiverSqueeze(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture=json.loads((ROOT/'examples/sprung_receiver_loads.json').read_text())
        cls.report=replay(incoming=cls.fixture)

    def test_nominal_custody_at_all_three_contacts(self):
        r=self.report
        self.assertTrue(r['hold_through_last'])
        self.assertGreater(r['minimum_margin_N'],.00015)
        self.assertLess(r['maximum_normal_N'],.080)
        self.assertLess(r['maximum_section_center_offset_mm'],.005)
        self.assertGreaterEqual(len(r['bearing_phases']),2)
        self.assertEqual(r['bearing_phases'][0]['mode'],'stick')
        self.assertTrue(any('slide' in x['mode'] for x in r['bearing_phases']))

    def test_slick_finish_and_unregistered_shaft_controls(self):
        for material in [Material(mu=.20),Material(seated_axis_shift_u_mm=.006)]:
            r=replay(material,incoming=self.fixture)
            self.assertFalse(r['hold_through_last'])
            self.assertLess(r['minimum_margin_N'],0.)

    def test_dimensions_and_resizing_from_synthetic_curves(self):
        spec=json.loads((ROOT/'cad/receiver_wrist/registered_squeeze/dimensions.json').read_text())
        expected=np.array(spec['radial_additions_mm'])
        np.testing.assert_allclose(expected,self.fixture['installation']['offsets_mm'],rtol=1e-8)
        self.assertLessEqual(spec['nominal_journal_max_du_mm'],.0006)
        self.assertLess(spec['nominal_journal_max_abs_dv_mm'],.00028)
        test_curve=dict(indentation_mm=[0.,.010,.025,.050],force_N=[0.,.010,.025,.050])
        resized=size_curves(self.fixture,[test_curve]*3,.22)
        np.testing.assert_allclose(resized['offsets_mm'],expected,atol=1e-10)
        self.assertAlmostEqual(resized['spring_at_zero_Nmm'],spec['torque_at_registered_pose_Nmm'],places=10)
        with self.assertRaises(ValueError):
            size_curves(self.fixture,[dict(indentation_mm=[0.,.01,.02],force_N=[0.,.001,.002])]*3,.22)
