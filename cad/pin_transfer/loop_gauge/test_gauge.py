"""Analytical and synthetic input tests only."""
import csv
import json
import math
from pathlib import Path
import unittest
if __package__:
    from .analyze import summarize
else:
    from analyze import summarize

HERE=Path(__file__).resolve().parent

class GaugeTests(unittest.TestCase):
    def test_pitch(self):
        d=json.loads((HERE/'dimensions.json').read_bytes())
        c=json.loads((HERE/'checks.json').read_bytes())
        for i,case in enumerate(c['assembly_stations']):
            pos=[]
            for j,r in enumerate(d['stations']):
                theta=math.radians(r['angle_deg'])
                a=r['start_shim_mm'] if j>=i else 0.
                x,y=r['bearing_xy_mm']
                pos.append((x-a*math.cos(theta),y-a*math.sin(theta)))
            pitch=math.dist(pos[0],pos[1])
            self.assertAlmostEqual(case['centers_mm'],pitch,places=9)
            self.assertAlmostEqual(case['outside_mm'],pitch+d['pin_diameter'],places=9)
        self.assertGreater(c['slide_separation_bound_mm'],0)
        self.assertEqual(c['print_quantities'],[1,2])

    def sample(self):
        cols=next(csv.reader((HERE/'trials.csv').read_text().splitlines()))
        return dict(zip(cols,'A,1,test,test,loop,.7,.7,4.7,5.0,5.7,.1,0,0,yes,no,no,yes,test'.split(',')))

    def test_measurements(self):
        d=summarize([self.sample()])[0]
        self.assertEqual(d['held_both'],1)
        self.assertEqual(d['trials'][0]['spread_change_interval_mm'],[.8,1.2])
        self.assertFalse(summarize([dict(self.sample(),span_uncertainty_mm='.6')])[0]['trials'][0]['increase_resolved'])

    def test_missing_repeated_and_nonfinite(self):
        for trial in ([],[self.sample()]*2,[dict(self.sample(),pin1_d_mm='nan')],[dict(self.sample(),snag='')]):
            with self.assertRaises(ValueError):summarize(trial)


if __name__=='__main__':unittest.main()
