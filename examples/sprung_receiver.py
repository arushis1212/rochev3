"""Simulate a marked yarn cross section in a three-surface, sprung receiver.

Run from the repository root with python -m examples.sprung_receiver.
Lengths are mm, time s, force N and torque N mm. The fixture trace describes
one loaded motion and uses a hypothesized 1 N/mm contact secant. The pressure
and shear histories need qualification on the yarn and contact finish in use.
"""
import json
from pathlib import Path
from dataclasses import dataclass, replace
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import linprog

Y=np.array([1.34,-.01,0.])
P=np.array([2.49,-.15,0.])
C=np.array([1.8,-.01,0.])
U=C-P
R=.30
RN=.16
N0=np.array([[1.,0.,0.],[0.,1.,0.],[-1.,0.,0.]])
KSPR=0.015733606396217358

def zrot(a):
    c=np.cos(a);s=np.sin(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])


def tangents(N):
    z=np.array([0.,0.,1.])
    b=np.cross(N,z)
    b/=np.linalg.norm(b,axis=1)[:,None]
    return np.stack((b,np.cross(b,N)),axis=1)


def initial_allocation(F,M,mu,mean,arms,lever,max_face,rays=96):
    """One admissible identified shear memory. Maximize worst absolute cone reserve."""
    tan=tangents(N0);angles=2*np.pi*np.arange(rays)/rays
    directions=(N0[:,None,:]+mu*(np.cos(angles)[None,:,None]*tan[:,0,None,:]+np.sin(angles)[None,:,None]*tan[:,1,None,:])).reshape(-1,3)
    idx=np.repeat(np.arange(3),rays)
    groups=(idx==np.arange(3)[:,None]).astype(float)
    # Per-site seed normal reserve t times n; remaining normal is split among rays.
    A=np.vstack([directions.T,np.cross(arms[idx],directions).T,.5*(groups[0]+groups[2])])
    A=np.column_stack([A,np.r_[N0.sum(0),np.cross(arms,N0).sum(0),1.]])
    ub=np.column_stack((groups,np.ones(3)))
    res=linprog(np.r_[np.zeros(3*rays),-1.],A_eq=A,b_eq=np.r_[F,M,mean],A_ub=ub,b_ub=np.full(3,max_face),
      bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-10,'dual_feasibility_tolerance':1e-10})
    if not res.success:raise ValueError('No force closure at saved starting mean')
    fs=np.zeros((3,3));np.add.at(fs,idx,res.x[:-1,None]*directions)
    fs+=res.x[-1]*N0
    return fs,res.x[-1]


def size_curves(data,curves,mu):
    """Specify effective load/indentation for each of the three actual polished crowns."""
    if len(curves)!=3 or not 0<mu<=1:raise ValueError('Supply three site curves and a positive coefficient')
    for curve in curves:
        xx=np.asarray(curve['indentation_mm']);yy=np.asarray(curve['force_N'])
        if xx.size<3 or yy.shape!=xx.shape or not np.isfinite(xx).all() or not np.isfinite(yy).all() or xx[0]!=0 or yy[0]!=0 or min(np.diff(xx))<=0 or min(np.diff(yy))<=0:
            raise ValueError('Each loading branch must be finite, monotone, and begin at the zero-load reference')
    F,M=np.split(np.array(data['loads'][0][:6]),2)
    mean=data['entering_opposed_mean_N'];off=np.array(data['installation']['offsets_mm'])
    for _ in range(24):
        arms=-(R-off[:,None])*N0;lever=Y+arms[2]-P
        forces,res=initial_allocation(F,M,mu,mean,arms,lever,.08)
        normal=np.einsum('ij,ij->i',forces,N0)
        if any(n>c['force_N'][-1] for n,c in zip(normal,curves)):raise ValueError('Measured force range ends before the entering load')
        new=np.array([np.interp(n,c['force_N'],c['indentation_mm']) for n,c in zip(normal,curves)])
        if max(abs(new-off))<1e-12:break
        off=new
    else:raise ValueError('Contact geometry and initial wrench did not converge')
    load=np.array(data['loads'][0]);rot=data['rotor'];I=np.array(rot['inertia_about_pivot_Nmm_s2']);om=load[6:9]
    inert=(I@load[9:12]+np.cross(om,I@om)+rot['rotor_effective_mass_Ns2_per_mm']*np.cross(rot['com_about_pivot_mm'],load[12:15]))[2]
    angles=-(R-new[:,None])*N0;lever=Y+angles[2]-P
    cfg=dict(offsets_mm=new.tolist(),reference_overlap_mm=new.tolist(),design_secant_N_mm=(normal/new).tolist(),
             spring_at_zero_Nmm=float(np.cross(lever,forces[2])[2]+inert),seed_forces_N=forces.tolist(),seed_mean_N=mean,
             initial_allocation_normal_cone_reserve_N=float(mu*res),normal_loading_curves=curves)
    return cfg


class Trace:
    def __init__(self,data):
        self.t=np.array(data['time_s']);self.T=self.t[-1];self.table=np.array(data['loads']);self.K=np.array(data['neighbor_tangent'])
        self.rows=[dict(patch_length=data['patch_material_length_mm'],nominal_mean=data['entering_opposed_mean_N'])]
    def segment(self,t):
        j=int(np.clip(np.searchsorted(self.t,t,side='right')-1,0,len(self.t)-2))
        return j,np.clip((t-self.t[j])/(self.t[j+1]-self.t[j]),0.,1.)
    def sample(self,t):
        j,w=self.segment(t);return self.table[j]*(1.-w)+self.table[j+1]*w


@dataclass
class Material:
    kn:float=1.
    floor_ratio:float=1.
    jaw_ratio:float=1.
    kt_ratio:float=.5
    law_exponent:float=1.
    damping_ratio:float=.12
    bearing_coulomb_Nmm:float=.00008
    bearing_speed_rad_s:float=.3
    mu:float=.22
    installed_spring_error_Nmm:float=0.
    incremental_normal_cross_coupling:float=0.
    neighbor_stiffness_fraction:float=1.
    bearing_locked:bool=False
    sliding_sign:int=0
    seated_axis_shift_u_mm:float=0.
    seated_axis_shift_v_mm:float=0.
    seated_axis_shift_w_mm:float=0.
    final_seat_u_mm:float=0.
    final_seat_v_mm:float=0.
    seat_traverse_s:float=0.


class Model:
    def __init__(self,hist,phys,material,config):
        self.h=hist;self.pr=phys;self.mat=material;self.cfg=config
        self.m=0.1786e-9*hist.rows[0]['patch_length']
        L=hist.rows[0]['patch_length'];self.Iy=self.m*np.array([(3*R*R+L*L)/12,(3*R*R+L*L)/12,R*R/2])
        self.mr=phys['rotor_effective_mass_Ns2_per_mm'];self.r=np.array(phys['com_about_pivot_mm']);self.I=np.array(phys['inertia_about_pivot_Nmm_s2'])
        self.cap=.08;self.kn=np.array([material.kn,material.kn*material.floor_ratio,material.kn*material.jaw_ratio])
        self.Kt=material.kt_ratio*self.kn
        self.offset=np.array(config['offsets_mm'])
        F,M=np.split(hist.table[0,:6],2)
        arms=-(R-self.offset[:,None])*N0;lever=Y+arms[2]-P
        self.seed=np.array(config['seed_forces_N'])
        self.reference_overlap=np.array(config.get('reference_overlap_mm',config['offsets_mm']))
        self.normal_curves=config.get('normal_loading_curves')
        normals=(N0*self.seed).sum(1)
        self.seed_shear=self.seed-normals[:,None]*N0
        self.Kn_mat=np.diag(self.kn)
        if material.incremental_normal_cross_coupling:
            # A symmetric trial coupling matrix for transverse bulging; SPD is
            # required. The coupon must identify these cross coefficients.
            c=material.incremental_normal_cross_coupling
            self.Kn_mat[0,1]=self.Kn_mat[1,0]=self.Kn_mat[1,2]=self.Kn_mat[2,1]=c*np.sqrt(self.kn[0]*self.kn[1])
        if min(np.linalg.eigvalsh(self.Kn_mat))<=0:raise ValueError('Unstable transverse contact stiffness')
        self.ax_ref=arms
        k_trans=self.kn*.5;self.eta_n=2*material.damping_ratio*np.sqrt(self.m*k_trans)
        self.eta_t=2*material.damping_ratio*np.sqrt(self.m*self.Kt*.5)
        self.rest_y=np.zeros(14)
        self.tau0=config['spring_at_zero_Nmm']+material.installed_spring_error_Nmm
    def eval(self,t,x,get=False):
        q=x[:7];v=x[7:];d,phi,th=q[:3],q[3:6],q[6];dv,wp,omega=v[:3],v[3:6],v[6]
        load=self.h.sample(t);Fext,Mext,om,alpha,ap=np.split(load,5)
        A=zrot(th);marker=Y+d
        shift=np.array([self.mat.seated_axis_shift_u_mm,self.mat.seated_axis_shift_v_mm,self.mat.seated_axis_shift_w_mm])
        rate=np.zeros(3);accel=np.zeros(3)
        if self.mat.seat_traverse_s:
            span=self.mat.seat_traverse_s;u=np.clip(t/span,0.,1.)
            Delta=np.array([self.mat.final_seat_u_mm,self.mat.final_seat_v_mm,shift[2]])-shift
            shift+=Delta*(10*u**3-15*u**4+6*u**5)
            rate=Delta*(30*u**2*(1-u)**2)/span
            accel=Delta*(60*u*(1-u)*(1-2*u))/span**2
        pivot=P+shift
        center=pivot+A@(U+np.array([-self.offset[2],0.,0.]))
        # The reduced section is locally straight along w at entry. Slender
        # section rotations tilt the centerline. Use the nearest point on this
        # material line to the actual spherical nose, including axial offset.
        axis=np.array([phi[1],-phi[0],1.]);axis/=np.linalg.norm(axis)
        pad_radius=.70
        centers=np.vstack((Y-(pad_radius+R-self.offset[0])*N0[0],
                          Y-(pad_radius+R-self.offset[1])*N0[1],center))
        radii=np.array([pad_radius,pad_radius,RN])
        linepoints=marker+np.outer((centers-marker)@axis,axis)
        radial=linepoints-centers;dist=np.linalg.norm(radial,axis=1)
        N=radial/dist[:,None];dl=R+radii-dist
        contacts=centers+radii[:,None]*N-marker
        jaw_arm=marker+contacts[2]-pivot
        # First-order rotation-induced motion of the same surface material.
        # Retain finite jaw angle in the nose center and surface displacement.
        jaw_move=(A-np.eye(3))@(Y+self.ax_ref[2]-P)
        jaw_move+=shift-np.array([self.mat.seated_axis_shift_u_mm,self.mat.seated_axis_shift_v_mm,self.mat.seated_axis_shift_w_mm])
        rel=d+np.cross(phi,self.ax_ref);rel[2]-=jaw_move
        vel=dv+np.cross(wp,contacts)
        jawvel=rate+np.cross(np.array([0.,0.,omega]),jaw_arm);vel[2]-=jawvel
        normal_speed=np.sum(vel*N,axis=1)
        delta=np.maximum(dl,0.)
        powr=self.mat.law_exponent
        # Incremental pressure coupling is referenced to measured pre-compression.
        law=delta*(delta/self.reference_overlap+1e-20)**(powr-1.)
        norm=self.kn*law+(self.Kn_mat-np.diag(self.kn))@(law-self.reference_overlap)-self.eta_n*normal_speed
        sampled_outside=False
        if self.normal_curves:
            elastic=[]
            for j,curve in enumerate(self.normal_curves):
                xx,yy=curve['indentation_mm'],curve['force_N']
                sampled_outside|=delta[j]>xx[-1]
                elastic.append(np.interp(delta[j],xx,yy))
            norm=np.array(elastic)+(self.Kn_mat-np.diag(self.kn))@(delta-self.reference_overlap)-self.eta_n*normal_speed
        norm=np.where(dl>0.,np.maximum(norm,0.),0.)
        rt=rel-np.sum(rel*N,axis=1)[:,None]*N;vt=vel-normal_speed[:,None]*N
        tangent=self.seed_shear-self.Kt[:,None]*rt-self.eta_t[:,None]*vt
        tangent-=np.sum(tangent*N,axis=1)[:,None]*N
        force=norm[:,None]*N+tangent
        torque=np.cross(contacts,force).sum(0)
        j,w=self.h.segment(t);K=self.h.K[j]*(1.-w)+self.h.K[j+1]*w
        neighbor=self.mat.neighbor_stiffness_fraction*K@q[:6]
        residual_f=force.sum(0)-Fext-neighbor[:3];residual_m=torque-Mext-neighbor[3:]
        # Perturbation dynamics in a rotating head. The original signed
        # wrench already includes the inertia of the registered mark/rod.
        fcor=2*np.cross(om,dv)+np.cross(alpha,d)+np.cross(om,np.cross(om,d))
        jI=A@self.I@A.T;W=om+np.array([0.,0.,omega]);rho=A@self.r
        ap=ap+accel+2*np.cross(om,rate)+np.cross(alpha,shift)+np.cross(om,np.cross(om,shift))
        motion=(jI@(alpha+np.cross(om,[0.,0.,omega]))+np.cross(W,jI@W)+self.mr*np.cross(rho,ap))[2]
        traction=np.cross(jaw_arm,force[2])[2]
        bearing=self.mat.bearing_coulomb_Nmm*np.tanh(omega/self.mat.bearing_speed_rad_s)
        spring=self.tau0-KSPR*th
        if self.mat.sliding_sign:bearing=self.mat.bearing_coulomb_Nmm*self.mat.sliding_sign
        if self.mat.bearing_locked:bearing=spring-traction-motion
        acc=np.r_[residual_f/self.m-fcor,residual_m/self.Iy,(spring-traction-bearing-motion)/self.I[2,2]]
        if not get:return np.r_[v,acc]
        return dict(norm=norm,ft=tangent,forces=force,cones=self.mat.mu*norm-np.linalg.norm(tangent,axis=1),
            displacement=d,rotation=phi,angle=th,spring=spring,shaft=traction,bearing=bearing,
            frame_torque=motion,force_difference=residual_f,moment_difference=residual_m,
            neighbor=neighbor,core_outside_coupon=sampled_outside,overlap=dl,acc=acc,vel=v)


class Piecewise:
    def __init__(self,parts):
        self.parts=parts
        self.t=np.unique(np.concatenate([ode.t for _,ode in parts]))
    def sol(self,t):
        if np.ndim(t):return np.stack([self.sol(q) for q in t],axis=1)
        for m,s in self.parts:
            if t<=s.t[-1]+1e-15:return s.sol(t)
        raise ValueError('Outside trace')
    def sample(self,t):
        for m,s in self.parts:
            if t<=s.t[-1]+1e-15:return m.eval(t,s.sol(t),True)
        raise ValueError('Outside trace')


def dry_solve(model,step=2e-6,rtol=2e-7,atol=2e-11):
    # Freeze the sign of kinetic friction between exact zero-velocity events.
    # In a sticking phase, a release event occurs when either signed limit is exceeded.
    from copy import copy
    t=0.;last=model.h.T;parts=[];x=model.rest_y.copy();mu=model.mat.bearing_coulomb_Nmm;sign=0
    for switch in range(101):
        if t>=last-1e-14:break
        m=copy(model);m.mat=replace(model.mat,bearing_locked=not bool(sign),sliding_sign=sign)
        if sign==0:
            x[13]=0.
            def limit_left(time,state):
                return mu+m.eval(time,state,True)['bearing']
            def limit_right(time,state):
                return mu-m.eval(time,state,True)['bearing']
            events=[limit_left,limit_right]
            for event in events:event.direction=-1;event.terminal=True
            initial=m.eval(t,x,True)['bearing']
            if abs(initial)>mu+1e-11:
                sign=int(np.sign(initial));continue
        else:
            def velocity(time,state):
                if time<=t+1e-14:return sign*1e-10
                return state[13]
            velocity.direction=-sign;velocity.terminal=True;events=[velocity]
        res=solve_ivp(m.eval,[t,last],x,events=events,method='DOP853',dense_output=True,rtol=rtol,atol=atol,max_step=step)
        if not res.success:raise ValueError(res.message)
        parts.append((m,res));t=res.t[-1];x=res.y[:,-1].copy()
        if res.status==0:break
        if sign==0:sign=-1 if len(res.t_events[0]) else 1
        else:
            x[13]=0.
            probe=copy(model);probe.mat=replace(model.mat,bearing_locked=True,sliding_sign=0)
            demand=probe.eval(t,x,True)['bearing']
            sign=int(np.sign(demand)) if abs(demand)>mu+1e-11 else 0
    else:raise ValueError('100 bearing events before end of trace')
    ode=Piecewise(parts);ts=np.unique(np.r_[model.h.t,ode.t,np.linspace(0,last,451)])
    return ts,ode,[ode.sample(t) for t in ts]


def solve(model,step=2e-6,tight=0):
    ode=solve_ivp(model.eval,[0,model.h.T],model.rest_y,method='DOP853',rtol=1e-7 if tight else 1e-6,atol=1e-11 if tight else 1e-10,
                  max_step=step,dense_output=True)
    if not ode.success:raise ValueError(ode.message)
    ts=np.unique(np.r_[model.h.t,ode.t,np.linspace(0,model.h.T,401)])
    samples=[model.eval(t,y,True) for t,y in zip(ts,ode.sol(ts).T)]
    return ts,ode,samples


def summary(m,ts,sol,rows):
    x=lambda k:np.asarray([r[k] for r in rows])
    cones=x('cones');N=x('norm');q=x('displacement');angle=x('angle');r=x('rotation')
    bearing_bad=(np.abs(x('bearing'))>m.mat.bearing_coulomb_Nmm+1e-10) if m.mat.bearing_locked else np.zeros(len(ts),bool)
    bad=np.flatnonzero(np.any(cones< -1e-9,axis=1)|np.any(N>m.cap,axis=1)|np.any(x('overlap')<=0,axis=1)|bearing_bad|x('core_outside_coupon'))
    pct=np.linalg.norm(x('ft'),axis=2)/np.maximum(N,1e-30)
    return dict(observations=len(ts),steps=len(sol.t)-1,duration_s=m.h.T,
        normal_min_max_N=np.array([N.min(0),N.max(0)]).T.tolist(),maximum_normal_N=N.max(),
        peak_required_mu_by_site=pct.max(0).tolist(),minimum_reserve_by_site_N=cones.min(0).tolist(),
        minimum_margin_N=cones.min(),maximum_section_center_offset_mm=np.linalg.norm(q,axis=1).max(),peak_section_rotation_rad=np.linalg.norm(r,axis=1).max(),
        relative_angle_range_deg=np.rad2deg([angle.min(),angle.max()]).tolist(),
        torque_ranges_Nmm={k:[x(k).min(),x(k).max()] for k in ['spring','shaft','bearing','frame_torque']},
        minimum_component_overlaps_mm=x('overlap').min(0).tolist(),tau_max_rod_difference_Nmm=np.linalg.norm(x('moment_difference'),axis=1).max(),
        peak_incremental_neighbor_force_N=np.linalg.norm(x('neighbor')[:,:3],axis=1).max(),peak_incremental_neighbor_moment_Nmm=np.linalg.norm(x('neighbor')[:,3:],axis=1).max(),
        first_failure_s=None if not len(bad) else ts[bad[0]],failed_site=None if not len(bad) else int(np.argmin(cones[bad[0]])),
        hold_through_last=not bool(len(bad)),time_of_largest_offset_s=ts[np.argmax(np.linalg.norm(q,axis=1))])

def replay(material=None, exact_bearing=True, incoming=None, refined=False, installation_error=None):
    if incoming is None:
        incoming=json.loads(Path(__file__).with_name('sprung_receiver_loads.json').read_text())
    load=Trace(incoming)
    setup=incoming['installation'].copy()
    if installation_error is not None:
        setup['offsets_mm']=(np.asarray(setup['offsets_mm'])+installation_error).tolist()
    model=Model(load,incoming['rotor'],material or Material(),setup)
    if exact_bearing:
        ts,sol,rows=dry_solve(model,step=.7e-6 if refined else 2e-6)
        modes=[dict(until_s=float(ode.t[-1]),mode=('stick' if m.mat.bearing_locked else ('positive slide' if m.mat.sliding_sign>0 else 'negative slide'))) for m,ode in sol.parts]
    else:
        ts,sol,rows=solve(model,.7e-6 if refined else 2e-6,refined)
        modes=[]
    result=summary(model,ts,sol,rows)
    result['bearing_phases']=modes
    return result

if __name__=='__main__':
    record=replay()
    print(json.dumps(record,indent=2))
