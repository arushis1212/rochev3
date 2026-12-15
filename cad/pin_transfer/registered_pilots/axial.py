"""Independent capsule clearance for an axial pin stroke, using millimetres."""
import json
import math
from pathlib import Path


def difference(a, b):
    if len(a)!=3 or len(b)!=3:
        raise ValueError("Expected 3D coordinates")
    return tuple(x-y for x,y in zip(a,b))


def dot(a,b):
    return math.fsum(x*y for x,y in zip(a,b))


def segment_distance(a,b,c,d):
    """Minimize squared distance on the parameter square, including all four sides."""
    u,v,w=difference(b,a),difference(d,c),difference(a,c)
    uu,vv,uv,uw,vw=dot(u,u),dot(v,v),dot(u,v),dot(u,w),dot(v,w)
    if min(uu,vv) <= 0:
        raise ValueError("Both segments must have positive length")
    def clamp(t):
        return min(1.,max(0.,t))
    candidates=[(t,clamp((vw+t*uv)/vv)) for t in (0.,1.)]
    candidates.extend((clamp((s*uv-uw)/uu),s) for s in (0.,1.))
    det=uu*vv-uv*uv
    if det>0:
        t,s=(uv*vw-vv*uw)/det,(uu*vw-uv*uw)/det
        if 0<=t<=1 and 0<=s<=1:
            candidates.append((t,s))
    return min(math.hypot(*(p+t*x-s*y for p,x,y in zip(w,u,v))) for t,s in candidates)


def replay():
    data=json.loads(Path(__file__).with_name('axial.json').read_bytes())
    r=data['shaft_radius_mm']+data['yarn_radius_mm']
    cases=data['included_edges']
    if len({x['edge'] for x in cases})+data['other_edge_count']!=1146:
        raise ValueError("Incomplete edge accounting")
    gap,edge=min((segment_distance(*data['axis_segment_mm'],*row['ends_mm'])-r,row['edge'])
                 for row in cases)
    if not 0<gap<data['other_edges_box_bound_mm']:
        raise ValueError("The selected edges do not establish clearance")
    if abs(gap-data['independent_surface_gap_mm'])>1e-8:
        raise ArithmeticError("Centerline result disagrees with the solid sweep")
    return gap,edge


if __name__=='__main__':
    distance,index=replay()
    print(f"Minimum axial clearance {distance:.9f} mm at yarn edge {index}")
