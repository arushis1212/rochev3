import json
import unittest

from examples.accumulator_storage import DATA, available


class AccumulatorStorage(unittest.TestCase):
    def test_ideal_parallel_spans(self):
        # Two vertical spans meet a horizontal moving segment. Each releases h.
        data = dict(material_mm=[0., 10., 11., 21.], guide_nodes=[0, 1, 2, 3],
                    centerline_mm=[[0., 0., 10.], [0., 0., 0.], [1., 0., 0.], [1., 0., 10.]],
                    carriage_height_mm=0., upper_stop_mm=8.)
        self.assertEqual(available(data, 3.), (6., 2.))
        with self.assertRaises(ValueError):
            available(data, 9.)

    def test_registered_geometry(self):
        data = json.loads(DATA.read_bytes())
        travel = data['upper_stop_mm']-data['carriage_height_mm']
        self.assertAlmostEqual(available(data, 0.)[0], 0., places=8)
        length, slope = available(data, travel)
        self.assertAlmostEqual(length, 52.515441161, places=8)
        difference = (length-available(data, travel-.001)[0])/.001
        self.assertAlmostEqual(slope, difference, places=6)
