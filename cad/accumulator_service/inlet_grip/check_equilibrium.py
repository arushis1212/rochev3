"""Replay the brass inlet and three-pulley carriage in N and mm using standard Python."""
from pathlib import Path
import json
import math

def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def times(a,s):return [x*s for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def at(a,b,t):return add(a,times(sub(b,a),t))
def put(target,i,f):target[i]=add(target[i],f)

def rod_load(q,s,ea,bend,weight_per_mm):
    f=[[0.,0.,0.] for _ in q];rest=[];ell=[];tangent=[]
    for i,(a,b) in enumerate(zip(q,q[1:])):
        ds=s[i+1]-s[i];v=sub(b,a);length=norm(v);u=times(v,1/length)
        force=times(u,ea*(length/ds-1))
        put(f,i,force);put(f,i+1,times(force,-1))
        for j in (i,i+1):f[j][2]-=.5*ds*weight_per_mm
        rest.append(ds);ell.append(length);tangent.append(u)
    for i,(u,v) in enumerate(zip(tangent,tangent[1:])):
        c=dot(u,v);dual=.5*(rest[i]+rest[i+1]);alpha=-4*bend/(dual*(1+c)**2)
        A=times(sub(v,times(u,c)),alpha/ell[i]);B=times(sub(u,times(v,c)),alpha/ell[i+1])
        put(f,i,A);put(f,i+1,sub(B,A));put(f,i+2,times(B,-1))
    return f

def integrate(a,b,n=4):
    # Three-point Gauss rule repeated on smooth subintervals.
    h=(b-a)/n
    for i in range(n):
        for u,w in ((-math.sqrt(.6),5/9),(0.,8/9),(math.sqrt(.6),5/9)):
            yield a+h*(i+.5+.5*u),.5*h*w

def evaluate(d, *, steel_node_forces=()):
    q=d['yarn_xyz_mm'];s=d['material_mm']
    f=rod_load(d['upstream_two_xyz_mm']+q,d['upstream_two_material_mm']+s,d['EA_N'],d['B_Nmm2'],d['density_g_per_m']*.00000980665)[2:]
    for node, force in steel_node_forces:
        if not 0 <= node < len(f) or len(force) != 3:
            raise ValueError('Expected a force vector at a material node')
        put(f, node, force)
    # Finite three-pulley contacts are closest points of the actual yarn segments.
    z=d['carriage_z_mm'];balance_z=-d['carriage_weight_N'];groove_gap=0.
    for k,i,load in d['pulley_contacts']:
        cx,cz=((32.,230.),(64.,230.),(48.,z))[k]
        a=[q[i][0]-cx,q[i][2]-cz];b=[q[i+1][0]-cx,q[i+1][2]-cz];edge=sub(b,a)
        t=min(1.,max(0.,-dot(a,edge)/dot(edge,edge)));p=at(a,b,t);rho=norm(p)
        if load<0:raise ValueError('Tensile pulley force')
        groove_gap=max(groove_gap,abs(rho-d['pulley_radius_mm']-d['radius_mm']))
        vec=[load*p[0]/rho,0.,load*p[1]/rho];put(f,i,times(vec,1-t));put(f,i+1,times(vec,t))
        if k==2:balance_z-=vec[2]
    enter=d['registered_entry_material_mm'];idx=min(range(len(s)),key=lambda i:abs(s[i]-enter))
    if abs(s[idx]-enter)>1e-8:raise ValueError('Missing registered entry material')
    kt=d['pair_shear_stiffness_N_mm2'];kn=d['single_face_compression_stiffness_N_mm2'];r=d['radius_mm']
    xl=d['pad_end_x_mm'];yc=d['pad_center_y_mm'];zw=(d['lower_face_z_mm'],d['upper_face_z_mm'])
    mid=sum(zw)*.5;face=[0.,0.,0.];rim=[0.,0.,0.];loads=[0.,0.];mu=0.;slip=0.
    for i in range(idx,len(s)):
        ref=[xl+enter-s[i],yc,mid];slip=max(slip,norm(sub(q[i],ref)))
    for i in range(idx-1,len(s)-1):
        a,b=q[i],q[i+1];ds=s[i+1]-s[i];dx=b[0]-a[0]
        if dx>=0:raise ValueError('Backwards nip edge')
        plane=min(1.,max(0.,(xl-a[0])/dx))
        if i>=idx and plane<1.:
            for t,w in list(integrate(plane,1.,1))+[(plane,0.),(1.,0.)]:
                p=at(a,b,t);ref=xl+enter-(s[i]+ds*t)
                n0=kn*max(0.,r-(p[2]-zw[0]));n1=kn*max(0.,r-(zw[1]-p[2]))
                load=[-kt*(p[0]-ref),-kt*(p[1]-yc),n0-n1];mu=max(mu,math.hypot(*load[:2])/(n0+n1))
                for j,val in enumerate((n0,n1)):loads[j]+=ds*w*val
                lf=times(load,ds*w);face=add(face,lf)
                put(f,i,times(lf,1-t));put(f,i+1,times(lf,t))
        if plane==0.:continue
        for zwall in zw:
            start=[a[0]-xl,a[2]-zwall];v=[dx,b[2]-a[2]];vv=dot(v,v);dot0=dot(start,v)
            disc=dot0**2-vv*(dot(start,start)-r*r)
            if disc<=0:continue
            ta=max(0.,(-dot0-math.sqrt(disc))/vv);tb=min(plane,(-dot0+math.sqrt(disc))/vv)
            if ta>=tb:continue
            for t,w in integrate(ta,tb,12):
                p=add(start,times(v,t));dist=norm(p);mag=kn*(r-dist)*ds*w/dist
                lf=[p[0]*mag,0.,p[1]*mag];rim=add(rim,lf)
                put(f,i,times(lf,1-t));put(f,i+1,times(lf,t))
    return dict(maximum_free_yarn_component_N=max(abs(v) for fi in f[1:] for v in fi),
                carriage_vertical_residual_N=balance_z,maximum_loaded_groove_error_mm=groove_gap,
                outlet_required_external_force_N=times(f[0],-1),max_registered_material_motion_mm=slip,
                total_flat_face_force_N=face,square_lip_force_N=rim,flat_face_preloads_N=loads,
                minimum_flat_face_friction_coefficient=mu)

if __name__=='__main__':
    d=json.loads(Path(__file__).with_name('operating_point.json').read_text());result=evaluate(d)
    if (result['maximum_free_yarn_component_N']>1e-6 or abs(result['carriage_vertical_residual_N'])>1e-6
            or result['maximum_loaded_groove_error_mm']>1e-7 or result['max_registered_material_motion_mm']>d['registry_limit_mm']):
        raise ValueError(result)
    print(json.dumps(result,indent=2))
