import unittest
from examples.hook_relief import verify


class ReceivingHook(unittest.TestCase):
    def test_saved_reactions_and_tool_allowances(self):
        result = verify()
        self.assertEqual(result['endpoints'], 372)
        self.assertLess(result['max_force_error_N'], 2e-9)
        self.assertLess(result['max_torque_error_Nmm'], 2e-9)
        self.assertGreaterEqual(result['minimum_friction_slack_N'], -1e-10)
        self.assertAlmostEqual(result['minimum_web_mm'], .245)
        self.assertAlmostEqual(result['minimum_overlap_mm'], .1344)
        self.assertAlmostEqual(result['cheek_clearance_mm'], .035)
