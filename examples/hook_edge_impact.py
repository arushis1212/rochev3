"""Reproduce the normal impulse and the subsequent yarn sweep on the S1 steel hook."""
import json
from pathlib import Path

import cadquery as cq
import numpy as np
from scipy.optimize import brentq

from physics.piecewise_yarn_sweep import smooth_sweep

ROOT=Path(__file__).resolve().parents[1]


def replay():
    history=json.loads((ROOT/'examples/hook_edge_impact.json').read_text())
    p,v,a=(np.array(history[n]) for n in
           ('initial_position_mm','initial_velocity_mm_s','initial_acceleration_mm_s2'))
    origin,end=np.array(history['edge_mm'])
    axis=(end-origin)/np.linalg.norm(end-origin)
    sign=history['orientation']
    radius=history['radius_mm']
    clock=history['seconds']

    def flight(t):
        return p+t*v+.5*t*t*a

    def contact(t):
        q=flight(t)
        delta=q[1]-q[0]
        n=sign*np.cross(axis,delta)
        n/=np.linalg.norm(n)
        crosswise=delta-axis*(delta@axis)
        u=-((q[0]-origin)@crosswise)/(crosswise@crosswise)
        foot=(q[0]+u*delta-origin)@axis
        if not (0<u<1 and 0<foot<np.linalg.norm(end-origin)):
            raise ValueError("The closest points left the two physical segments")
        w=np.array([1-u,u])
        speed=(w@(v+t*a))@n
        return (q[0]-origin)@n-radius,speed,n,w

    # The element starts at the edge and initially travels outward. Bracket
    # the next impact after the outbound maximum, excluding the starting root.
    bracket=1e-9
    while bracket<clock and (contact(bracket)[0]>=0 or contact(bracket)[1]>=0):
        bracket=min(2*bracket,clock)
    peak=brentq(lambda t:contact(t)[1],0.,bracket,xtol=1e-17)
    hit=brentq(lambda t:contact(t)[0],peak,bracket,xtol=1e-17)
    _,speed,n,w=contact(hit)
    mass=np.array(history['nodal_mass_N_s2_per_mm'])
    effective_inverse_mass=np.sum(w*w/mass)
    impulse=-speed/effective_inverse_mass
    outgoing=v+hit*a+w[:,None]*n*impulse/mass[:,None]
    after_speed=(w@outgoing)@n
    loss=-(impulse*speed+.5*effective_inverse_mass*impulse**2)

    H=history['hit_seconds']
    c,l,q=np.array(history['sustained_coefficients'])
    def sustained(t):
        u=(t-H)/(clock-H)
        x=c+u*(l+u*q)
        d,z,b,r=x[:3],*x[3:]
        n=sign*np.cross(axis,d)
        n/=np.linalg.norm(n)
        mid=origin+z*axis+b*np.cross(n,axis)+r*n
        return np.stack([mid-d/2,mid+d/2])

    if abs(hit-H)>2e-12 or np.max(abs(flight(H)-sustained(H)))>1e-9:
        raise ValueError("Impact solve and recorded contact path disagree")
    # Normalize the direction of axis × d. If ||axis × d|| >= floor,
    # the first two derivatives of that unit vector have these norm bounds.
    aa,bb,cc=[np.linalg.norm(np.cross(axis,k[:3])) for k in (c,l,q)]
    floor=aa-bb-cc
    if floor<=0:
        raise ValueError("Contact orientation becomes singular")
    first=(bb+2*cc)/floor
    second=2*cc/floor+3*first**2
    bound=2*abs(q[3])+np.linalg.norm(q[:3])
    for j in (4,5):
        bound+=2*abs(q[j])+2*(abs(l[j])+2*abs(q[j]))*first+(abs(c[j])+abs(l[j])+abs(q[j]))*second
    sh=cq.importers.importStep(str(ROOT/'cad/side_entry/S1-aux-hook.step')).val()
    dimensions=dict(radius=radius,tolerance=history['clearance_tolerance_mm'])
    prior=smooth_sweep(sh,flight,0.,H,np.linalg.norm(a,axis=1),**dimensions)
    next_=smooth_sweep(sh,sustained,H,clock,np.full(2,bound/(clock-H)**2),**dimensions)
    return dict(impact_ns=hit*1e9,impulse_pN_s=impulse*1e12,energy_lost_N_mm=loss,
                outgoing_normal_speed_mm_s=after_speed,flight=prior,contact=next_)


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
