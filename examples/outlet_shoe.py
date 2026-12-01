"""Cam law, enveloped tool profile and inertia check for the short OUT drive."""
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parents[1]/'cad'/'outlet_shoe'
CFG=json.loads((HERE/'drive.json').read_bytes())

def advance(t,velocity,rise,stroke,fall=None):
    if fall is None:
        fall=rise
    flat=stroke/velocity-.5*(rise+fall)
    if flat<0 or rise<=0 or fall<=0:
        raise ValueError('Peak velocity cannot fit the chosen ramps and stroke')
    if t<=0:
        return 0.,0.,0.
    def ramp(u,h):
        return (velocity*h*u**3*(1.-.5*u),velocity*u*u*(3.-2*u),
                6.*velocity*u*(1.-u)/h)
    if t<rise:
        return ramp(t/rise,rise)
    if t<rise+flat:
        return velocity*(t-.5*rise),velocity,0.
    end=rise+flat+fall
    if t>=end:
        return stroke,0.,0.
    pos,speed,acc=ramp((end-t)/fall,fall)
    return stroke-pos,speed,-acc

def durations(c=CFG):
    return (c['stroke_mm']/c['traverse_mm_s']+.5*(c['feed_ramp_s']+c['feed_stop_ramp_s']),
            c['stroke_mm']/c['return_mm_s']+c['return_ramp_s'])

def sample(t,c=CFG):
    outward,home=durations(c)
    if t<=outward:
        return advance(t,c['traverse_mm_s'],c['feed_ramp_s'],c['stroke_mm'],c['feed_stop_ramp_s'])
    t-=outward+c['hold_s']
    x,v,a=advance(t,c['return_mm_s'],c['return_ramp_s'],c['stroke_mm'])
    return c['stroke_mm']-x,-v,-a

def motion_angles(c=CFG):
    out,back=durations(c)
    w=c['shaft_rate_rad_s']
    phases=np.array([0,c['feed_ramp_s'],out-c['feed_stop_ramp_s'],out,out+c['hold_s'],
                     out+c['hold_s']+c['return_ramp_s'],out+c['hold_s']+back-c['return_ramp_s'],
                     out+c['hold_s']+back])*w
    return np.r_[phases,2*math.pi]

def trace(angles,c=CFG):
    w=c['shaft_rate_rad_s']
    x,v,a=np.array([sample(t/w,c) for t in angles]).T
    r=c['cam_pitch_radius_mm']+x
    pr=v/w
    ppr=a/w**2
    cs=np.cos(angles)
    sn=np.sin(angles)
    pitch=np.column_stack([r*cs,-r*sn])
    tangent=np.column_stack([pr*cs-r*sn,-pr*sn-r*cs])
    outward=np.column_stack([-tangent[:,1],tangent[:,0]])/np.hypot(r,pr)[:,None]
    curvature=(r*r+2*pr*pr-r*ppr)/(r*r+pr*pr)**1.5
    return pitch-c['roller_radius_mm']*outward,curvature,np.arctan2(pr,r)

def profile(c=CFG):
    phases=motion_angles(c)
    # Include every joining angle exactly. The dwell arc is concentric.
    slices=[np.linspace(a,b,max(4,int(np.ceil((b-a)/(.008 if i==7 else .00035)))),endpoint=False)
            for i,(a,b) in enumerate(zip(phases,phases[1:]))]
    return trace(np.concatenate(slices),c)[0]

def polar_bound(c=CFG):
    # Bounds the positive pitch curvature without sampling the high-acceleration ramp.
    v=max(c['traverse_mm_s'],c['return_mm_s'])
    # Only negative acceleration increases the positive curvature of this cam.
    a=1.5*max(c['traverse_mm_s']/c['feed_stop_ramp_s'],c['return_mm_s']/c['return_ramp_s'])
    w=c['shaft_rate_rad_s']
    low=c['cam_pitch_radius_mm']
    high=low+c['stroke_mm']
    return (high**2+2*(v/w)**2+high*a/w**2)/low**3

if __name__=='__main__':
    out,back=durations()
    print(f'Outward stroke {CFG["stroke_mm"]:.3f} mm in {1000*out:.3f} ms')
    print(f'Return stroke {CFG["stroke_mm"]:.3f} mm in {1000*back:.3f} ms')
    print(f'Roller radius {CFG["roller_radius_mm"]:.3f} mm, pitch convex radius ≥{1/polar_bound():.3f} mm')
