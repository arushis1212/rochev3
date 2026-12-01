import unittest
import numpy as np

from examples.outlet_lift import C, K, cam_proof, lift, profile


class UpperOutlet(unittest.TestCase):
    def test_rises_and_returns_at_rest(self):
        events=np.cumsum([0.,K['rise1'],K['rise2'],K['hold'],K['fall']])
        heights=[0.,K['lift1'],K['lift1']+K['lift2'],K['lift1']+K['lift2'],0.]
        for t,height in zip(events,heights):
            np.testing.assert_allclose(lift(t),[height,0.,0.],atol=1e-8)
        for left,right,initial,final in zip(events,events[1:],heights,heights[1:]):
            t=np.linspace(left,right,1001)
            v=np.array([lift(q)[1] for q in t])
            integral=np.sum((v[:-1]+v[1:])*.5*np.diff(t))
            self.assertAlmostEqual(integral,final-initial,places=9)

    def test_contact_radius_and_acceleration(self):
        ph,centers,face=profile()
        self.assertGreater(len(ph),100)
        np.testing.assert_allclose(np.linalg.norm(face-centers,axis=1),C['roller_radius'],atol=1e-10)
        proof=cam_proof()
        self.assertLess(proof['peak_roller_distance_error_mm'],.00031)
        self.assertGreater(proof['convex_pitch_radius_lower_mm'],C['roller_radius'])
        peak=max(abs(lift(t)[2]) for t in np.linspace(0.,K['rise1'],100001))
        self.assertAlmostEqual(peak/proof['max_abs_acceleration_mm_s2'],1.,places=8)

    def test_half_speed_on_identical_cam(self):
        rate = K['omega_rad_s'] / 2
        for time in np.linspace(0., K['rise1'] * 4, 21):
            reference = lift(time / 2)
            np.testing.assert_allclose(lift(time, rate), reference * [1., .5, .25])
        np.testing.assert_allclose(lift(2*K['rise1'], rate), [K['lift1'],0.,0.], atol=1e-9)
        with self.assertRaises(ValueError):
            lift(.001, 0.)
