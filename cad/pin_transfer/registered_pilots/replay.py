"""Reconstruct yarn forces and bound both shaft reactions in the registered reload fixture."""
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/"physics/roche_rod.py").is_file())
sys.path.insert(0,str(ROOT))
from physics.roche_contact3d import closest_segments
from physics.roche_rod import energy_gradient


def intersections(q,s,marks,rear,u,length):
    labels=np.r_[marks[0],s[(s>marks[0])&(s<marks[1])],marks[1]]
    rim=np.stack([np.interp(labels,s,col) for col in q.T],axis=1)
    center=rim.mean(axis=0); hits=[]
    for a,b in zip(rim,np.roll(rim,-1,axis=0)):
        M=np.column_stack([a-center,b-center,-u])
        det=np.linalg.det(M)
        if abs(det)<1.e-10:
            continue
        x,y,t=np.linalg.solve(M,rear-center)
        if x>=0 and y>=0 and x+y<=1 and 0<t<length:
            hits.append((t,np.sign(det)))
    return hits


def main():
    with np.load(HERE/"contact_data.npz",allow_pickle=False) as saved:
        d={k:saved[k] for k in saved.files}
    q,s=d["q_mm"],d["s_mm"]
    np.testing.assert_allclose(np.diff(s),d["rest_mm"],atol=0,rtol=0)
    gripped=np.searchsorted(s,d["grip_s_mm"])
    np.testing.assert_allclose(q[gripped],d["initial_grip_mm"],atol=1e-12,rtol=0)
    complete=np.vstack([d["neck_mm"],q,d["guide_mm"]])
    rest=np.r_[d["neck_rest_mm"],d["rest_mm"],d["guide_rest_mm"]]
    _,force=energy_gradient(complete,rest,float(d["EA_N"]),float(d["EI_Nmm2"]))
    force=force[2:-2].copy();force[:,2]+=d["rod_weight_N"]
    demand=1000*(force@d["rod_basis"])[1:-1].ravel()
    F=d["body_map"]
    inequalities=sparse.csr_matrix(np.vstack([F,-F,d["capacity_map"]]))
    permitted_mN=.001
    rhs=np.r_[demand+permitted_mN,-demand+permitted_mN,d["capacity_mN"]]
    if not np.isclose(d["coupling_target"][-5],7.2,atol=1e-12):
        raise ValueError("The installed closure spring requires 0.0072 N mm")
    for k,(rearmm,length) in enumerate(zip(d["shaft_rear_mm"],d["shaft_lengths_mm"])):
        axis=d["shaft_axis"];a=np.broadcast_to(rearmm,q[:-1].shape)
        b=np.broadcast_to(rearmm+length*axis,q[:-1].shape)
        dist,_,_,_=closest_segments(a,b,q[:-1],q[1:])
        skin=dist.min()-d["shaft_radius_mm"]-d["yarn_radius_mm"]
        hits=intersections(q,s,d["bight_marks_mm"],rearmm,axis,length)
        if abs(skin)>1e-7 or len(hits)!=1 or hits[0][1]!=1:
            raise ValueError(f"Pin {k+1} lost contact or its finite-shaft crossing")
        obj=d["shaft_columns"][k].astype(float)
        limits=[]
        for sign in [1.,-1.]:
            sol=linprog(sign*obj,A_ub=inequalities,b_ub=rhs,A_eq=d["coupling"],b_eq=d["coupling_target"],
                bounds=(0,None),options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
            if not sol.success:
                raise ValueError(sol.message)
            limits.append(float(1000*obj@sol.x))
        if min(limits)<=0:
            raise ValueError(f"Pin {k+1} can unload within tolerance")
        print(f"Pin {k+1} carries {limits[0]:.6f} to {limits[1]:.6f} µN. The bight crosses {hits[0][0]:.6f} mm from its rear.")

if __name__=="__main__":main()
