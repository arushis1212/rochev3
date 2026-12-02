import unittest

import cadquery as cq
import numpy as np

from examples.open_eye_sweep import replay, swept_clearance


class OpenEyeTests(unittest.TestCase):
    def test_registered_trajectory(self):
        rows=replay()
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r['material_edges']>=1200 and r['pairs']==3*r['material_edges'] for r in rows))
        self.assertTrue(all(0<r['refined']<r['pairs'] for r in rows))
        self.assertGreaterEqual(min(r['lower_gap_mm'] for r in rows),-1e-7)

    def test_interior_collision_with_clear_endpoints(self):
        steel=cq.Solid.makeBox(1,1,1)
        points=np.array([[[-.5,.3,.5],[1.,.3,.5],[-.5,.3,.5]],
                         [[-.5,.7,.5],[1.,.7,.5],[-.5,.7,.5]]])
        with self.assertRaisesRegex(ValueError,'enters'):
            swept_clearance(steel,points,.3,1e-7)
