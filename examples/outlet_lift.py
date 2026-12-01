"""Generate the matched roller envelope for an overhead independently indexed cam."""
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
C=json.loads((HERE.parent/'cad/outlet_lift/dimensions.json').read_bytes())
K=C['control']

def smooth(u):
    return (u**3*(10+u*(-15+6*u)),30*u**2*(u-1)**2,60*u*(2*u**2-3*u+1))

def lift(t, shaft_rate_rad_s=None):
    """Return height, speed and acceleration from the same cam at constant shaft rate."""
    rate = K['omega_rad_s'] if shaft_rate_rad_s is None else shaft_rate_rad_s
    if not np.isfinite(rate) or rate <= 0.:
        raise ValueError('Shaft rate must be finite and positive')
    ratio = rate / K['omega_rad_s']
    t = t * ratio
    out=np.zeros(3)
    start=0.
    for height, duration in ((K['lift1'],K['rise1']),(K['lift2'],K['rise2']),(0.,K['hold']),(-K['lift1']-K['lift2'],K['fall'])):
        if t<start+duration:
            h,v,a=smooth(max(0.,(t-start)/duration))
            return out+height*np.array([h,v*ratio/duration,a*(ratio/duration)**2])
        out[0]+=height
        start+=duration
    return out

def profile(samples=1):
    w=K['omega_rad_s']
    # The initial radius decreases during lift and increases during closure.
    phase=np.r_[0.,np.cumsum([K['rise1'],K['rise2'],K['hold'],K['fall']])*w,2*np.pi]
    angles=np.concatenate([np.linspace(a,b,max(15,int(np.ceil((b-a)/size))*samples),endpoint=False)
                   for a,b,size in zip(phase,phase[1:],[.001,.0025,.012,.0025,.012])])
    h,v,a=np.array([lift(t/w) for t in angles]).T
    radius=C['base_pitch_radius']-h
    dr=-v/w
    ca,sa=np.cos(angles),np.sin(angles)
    center=np.column_stack([radius*ca,-radius*sa])
    tangent=np.column_stack([dr*ca-radius*sa,-dr*sa-radius*ca])
    normal=np.column_stack([-tangent[:,1],tangent[:,0]])/np.hypot(radius,dr)[:,None]
    face=center-C['roller_radius']*normal
    return angles,center,face

def cam_proof():
    angle,center,xy=profile()
    w=K['omega_rad_s']; edges=np.roll(xy,-1,axis=0)-xy
    edge_sq=(edges*edges).sum(axis=1)
    phase=np.r_[0.,np.cumsum([K['rise1'],K['rise2'],K['hold'],K['fall']])*w,2*np.pi]
    maximum=0.
    for a,b in zip(phase,phase[1:]):
        for t in np.linspace(a,b,301):
            ctr=(C['base_pitch_radius']-lift(t/w)[0])*np.array([np.cos(t),-np.sin(t)])
            u=np.clip(((ctr-xy)*edges).sum(axis=1)/edge_sq,0.,1.)
            maximum=max(maximum,abs(np.linalg.norm(xy+u[:,None]*edges-ctr,axis=1).min()-C['roller_radius']))
    rates=[(K['lift1'],K['rise1']),(K['lift2'],K['rise2']),(K['lift1']+K['lift2'],K['fall'])]
    v=max(1.875*h/t for h,t in rates);a=max(10/np.sqrt(3)*h/t**2 for h,t in rates)
    high=C['base_pitch_radius'];low=high-K['lift1']-K['lift2']
    kmax=(high**2+2*(v/w)**2+high*a/w**2)/low**3
    return dict(peak_roller_distance_error_mm=maximum,max_abs_face_speed_mm_s=v,max_abs_acceleration_mm_s2=a,
                convex_pitch_radius_lower_mm=1/kmax,roller_radius_mm=C['roller_radius'],
                maximum_pressure_angle_deg=np.degrees(np.arctan(v/w/low)),cam_polylines=len(angle))


if __name__ == "__main__":
    print(json.dumps(cam_proof(), indent=2))
