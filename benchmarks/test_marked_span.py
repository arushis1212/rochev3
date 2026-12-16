from unittest import TestCase
from examples.marked_span import axial, replay


class MarkedSpan(TestCase):
    def test_rigid_motion_and_energy(self):
        for ends in [((1, 2, 0), (4, 6, 0)), ((0, 0, 0), (0, 0, 5))]:
            self.assertEqual(axial(ends, 4, 2), (.25, .5, .25))
        self.assertEqual(axial(((0, 0, 0), (0, 3, 0)), 4, 2), (-.25, -.5, .25))

    def test_reject_bad_rest(self):
        for rest in (0, -1, float('nan')):
            with self.assertRaises(ValueError):
                axial(((0, 0, 0), (0, 0, 1)), rest, 2)

    def test_fixed_marks(self):
        rows = replay()
        self.assertEqual([r[0] for r in rows], [26.75+.5*i for i in range(9)])
        self.assertGreater(rows[6][2], 0)
        self.assertLess(rows[7][2], 0)
        self.assertLess(max(r[4] for r in rows), 1.)
