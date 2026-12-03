"""Local Coulomb requirements under three explicit allocations of tangential load."""
import json
import math
from pathlib import Path
from check_equilibrium import at

def bounds(data):
    q=data['yarn_xyz_mm'];s=data['material_mm'];entry=data['registered_entry_material_mm'];mid=(data['upper_face_z_mm']+data['lower_face_z_mm'])*.5
    j=min(range(len(s)),key=lambda k:abs(s[k]-entry));kt=data['pair_shear_stiffness_N_mm2'];kn=data['single_face_compression_stiffness_N_mm2']
    xedge=data['pad_end_x_mm'];rad=data['radius_mm'];pooled=0.;equal=[0.,0.];either=0.
    for i in range(j,len(s)-1):
        a,b=q[i:i+2];lo=max(0.,min(1.,(xedge-a[0])/(b[0]-a[0])))
        if lo>=1:continue
        # For positive pressures the norm of affine traction divided by affine
        # pressure is quasiconvex on each interval, so an endpoint achieves its maximum.
        for t in (lo,1.):
            p=at(a,b,t);rest=s[i]-s[j]+t*(s[i+1]-s[i])
            tang=kt*math.hypot(p[0]-(xedge-rest),p[1]-data['pad_center_y_mm'])
            pressure=[kn*max(0.,rad-(p[2]-data['lower_face_z_mm'])),kn*max(0.,rad-(data['upper_face_z_mm']-p[2]))]
            if min(pressure)<=0:raise ValueError('Both faces must be engaged for this test')
            pooled=max(pooled,tang/sum(pressure));either=max(either,tang/min(pressure))
            equal=[max(old,.5*tang/N) for old,N in zip(equal,pressure)]
    return dict(proportional_to_face_pressure=pooled,half_on_each_face=equal,
                upper_bound_for_any_nonnegative_split=either)
if __name__=='__main__':
    print(json.dumps(bounds(json.loads(Path(__file__).with_name('operating_point.json').read_text())),indent=2))
