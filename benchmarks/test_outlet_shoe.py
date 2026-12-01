import unittest
import numpy as np
from examples.outlet_shoe import CFG, durations, motion_angles, polar_bound, profile, sample


class OutletCam(unittest.TestCase):
    def test_material_face_command(self):
        forward,back=durations()
        times=np.linspace(0.,forward+CFG['hold_s']+back,12001)
        motion=np.array([sample(t) for t in times])
        mid=sample(forward+CFG['hold_s']/2)
        self.assertEqual(mid,(CFG['stroke_mm'],0.,0.))
        self.assertEqual(sample(times[-1]+1e-6),(0.,-0.,-0.))
        self.assertGreaterEqual(motion[:,0].min(),-1e-12)
        self.assertLessEqual(motion[:,0].max(),CFG['stroke_mm']+1e-12)
        net=np.sum((motion[:-1,1]+motion[1:,1])*.5*np.diff(times))
        outward=np.sum((np.maximum(motion[:-1,1],0)+np.maximum(motion[1:,1],0))*.5*np.diff(times))
        self.assertLess(abs(net),1e-8)
        self.assertAlmostEqual(outward,CFG['stroke_mm'],places=8)

    def test_cam_roller_envelope(self):
        edges=profile()
        diff=np.roll(edges,-1,axis=0)-edges
        squared=np.einsum('ij,ij->i',diff,diff)
        spans=motion_angles()
        for lo,hi in zip(spans,spans[1:]):
            for angle in np.linspace(lo,hi,47):
                r=CFG['cam_pitch_radius_mm']+sample(angle/CFG['shaft_rate_rad_s'])[0]
                ctr=r*np.array([np.cos(angle),-np.sin(angle)])
                u=np.clip(((ctr-edges)*diff).sum(axis=1)/squared,0,1)
                nearest=np.linalg.norm(edges+u[:,None]*diff-ctr,axis=1).min()
                self.assertLess(abs(nearest-CFG['roller_radius_mm']),.0002)
        self.assertGreater(1/polar_bound(),CFG['roller_radius_mm'])

if __name__=='__main__':
    unittest.main()
