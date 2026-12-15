import unittest
from cad.pin_transfer.registered_pilots.axial import segment_distance, replay


class AxialPilotTest(unittest.TestCase):
    def test_skew_interior(self):
        self.assertAlmostEqual(segment_distance((-1,0,0),(1,0,0),(0,-2,3),(0,2,3)),3.)

    def test_parallel_and_endpoint(self):
        self.assertAlmostEqual(segment_distance((0,0,0),(1,0,0),(2,1,0),(1,1,0)),1.)
        self.assertAlmostEqual(segment_distance((0,0,0),(1,0,0),(4,4,0),(4,5,0)),5.)

    def test_installation(self):
        gap,_=replay()
        self.assertAlmostEqual(gap,.068844127,places=8)
