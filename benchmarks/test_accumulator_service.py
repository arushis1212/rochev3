import unittest
from examples.accumulator_service import verify


class AccumulatorService(unittest.TestCase):
    def test_overlapping_support(self):
        poses={v['state']:v for v in verify()}
        self.assertAlmostEqual(poses['source']['nose_to_carrier_mm'], .200)
        self.assertAlmostEqual(poses['lift']['z_mm']-poses['apex']['z_mm'], .640)
        self.assertAlmostEqual(poses['pin_handoff']['nose_to_carrier_mm'], 0.)
        self.assertAlmostEqual(poses['pin_handoff']['pin_to_carrier_mm'], 0.)
        self.assertAlmostEqual(poses['pin_only']['nose_to_carrier_mm'], 5.5)
