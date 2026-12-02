import unittest

import cadquery as cq
import numpy as np

from examples.hook_edge_impact import replay
from physics.piecewise_yarn_sweep import smooth_sweep


class HookEdgeImpactTests(unittest.TestCase):
    def test_hook_impact_and_sustained_contact(self):
        data=replay()
        self.assertAlmostEqual(data['impact_ns'],5.5324,places=2)
        self.assertAlmostEqual(data['impulse_pN_s'],3.8407,places=2)
        self.assertLess(abs(data['outgoing_normal_speed_mm_s']),1e-9)
        self.assertGreater(data['energy_lost_N_mm'],0)
        self.assertTrue(data['flight']['passed'])
        self.assertTrue(data['contact']['passed'])

    def test_interior_collision_with_clear_endpoints(self):
        part=cq.Solid.makeBox(1,1,1)
        def path(t):
            x=-.5+2*t*(1-t)
            return np.array([[x,.3,.5],[x,.7,.5]])
        data=smooth_sweep(part,path,0.,1.,[4,4])
        self.assertFalse(data['passed'])
        self.assertEqual(data['mode'],'native penetration')
