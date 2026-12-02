import unittest

from examples.receiver_torque import feasible_torque


class ClosingTorque(unittest.TestCase):
    def test_passive_bias_fits_every_contact_case(self):
        low, high = feasible_torque()
        self.assertAlmostEqual(low, .005255221158, places=11)
        self.assertAlmostEqual(high, .005371286382, places=11)
        self.assertLess(low,.00530)
        self.assertLess(.00530,high)
