"""Integrate a linear compressive line load on two yarn elements against a flat plate."""
import json
import math
from pathlib import Path


def nodal_reactions(g0, g1, rest_mm, stiffness):
    """Positive gaps denote clearance. Return the two positive force magnitudes in N."""
    if not all(math.isfinite(x) for x in (g0,g1,rest_mm,stiffness)) or rest_mm<=0 or stiffness<=0:
        raise ValueError('Finite gaps and positive rest length and stiffness are required.')
    if min(g0,g1)>=0:
        return 0.,0.
    lo,hi=0.,1.
    if max(g0,g1)>0:
        crossing=g0/(g0-g1)
        if g0>0: lo=crossing
        else: hi=crossing
    # On the compressed interval, pressure and the two nodal weights are linear.
    # The two-point Gauss rule integrates their quadratic product exactly.
    mid=(lo+hi)/2
    half=(hi-lo)/2
    forces=[0.,0.]
    for u in (mid-half/math.sqrt(3),mid+half/math.sqrt(3)):
        pressure=stiffness*(-(1-u)*g0-u*g1)
        load=pressure*rest_mm*half
        forces[0]+=load*(1-u)
        forces[1]+=load*u
    return tuple(forces)


def replay():
    data=json.loads(Path(__file__).with_name('operating_points.json').read_text())
    rows=[]
    for case in data['poses']:
        gaps=case['signed_gaps_mm']
        left,right=[nodal_reactions(gaps[i],gaps[i+1],rest,data['line_stiffness_N_per_mm2'])
                    for i,rest in enumerate(data['rest_lengths_mm'])]
        fy=-(left[1]+right[0])
        if abs(fy-case['native_y_force_N'])>1e-10:
            raise ValueError('Native plate force and integrated nodal force disagree.')
        rows.append((case['time_us'],fy))
    return rows


if __name__=='__main__':
    for time,force in replay():
        print(f'{time:.2f} µs   {1e3*force:.9f} mN')
