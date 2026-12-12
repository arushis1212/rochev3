import unittest
from cad.guide_transfer.knockover_contact.replay import nodal_reactions, replay


class PlaneContactTest(unittest.TestCase):
    def test_lift_and_uniform_compression(self):
        self.assertEqual(nodal_reactions(0.,1.,2.,3.),(0.,0.))
        for force in nodal_reactions(-.25,-.25,2.,4.):
            self.assertAlmostEqual(force,1.)

    def test_triangular_load_on_half_an_element(self):
        left,right=nodal_reactions(-1.,1.,1.,1.)
        self.assertAlmostEqual(left,5/24)
        self.assertAlmostEqual(right,1/24)
        mirrored=nodal_reactions(1.,-1.,1.,1.)
        self.assertAlmostEqual(mirrored[0],right)
        self.assertAlmostEqual(mirrored[1],left)

    def test_native_operating_points(self):
        self.assertEqual(len(replay()),2)
