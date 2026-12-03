"""Reduced elastic shear transfer on a finite nip. Units are N and mm."""
import json
import math
from pathlib import Path


def bisect(f, lo, hi):
    if f(lo)*f(hi)>0:raise ValueError('Need a bracket')
    for _ in range(80):
        mid=(lo+hi)*.5
        if f(mid)*f(lo)>0:lo=mid
        else:hi=mid
    return (lo+hi)*.5


def design_bounds(case):
    Fx,Fy,Fz=case['load_N']
    pull=math.hypot(Fx,Fy);ea=case['EA_N'];length=case['registered_length_mm'];smax=case['allowed_slip_mm']
    # The yarn outside the pad edge carries constant tension. Its registered
    # length is d, and the exit mark moves by d times the stretched length ratio.
    d=smax/(1+pull/ea)
    wet=length-d
    beta=bisect(lambda b:pull/(ea*b*math.tanh(b*wet))-d,1e-7,1e4)
    k=ea*beta**2;peak=k*d
    gap=case['pad_gap_mm'];diam=case['yarn_diameter_mm']
    if not 0<gap<diam or wet<=0:raise ValueError('No finite compressed grip')
    return dict(planar_pull_N=pull,vertical_N=Fz,net_friction_preload_product_N=pull,
                maximum_open_rest_length_mm=d,minimum_contacted_rest_length_mm=wet,
                min_elastic_shear_stiffness_N_mm2=k,transfer_length_mm=1/beta,
                peak_face_pair_traction_N_mm=peak,minimum_mu_times_combined_preload_N=peak*wet,
                minimum_mu_times_per_face_compression_stiffness_N_mm2=peak/(diam-gap),
                minimum_effective_global_stiffness_N_mm=pull/smax)


if __name__=='__main__':
    src=Path(__file__).with_name('input.json')
    print(json.dumps(design_bounds(json.loads(src.read_text())),indent=2))
