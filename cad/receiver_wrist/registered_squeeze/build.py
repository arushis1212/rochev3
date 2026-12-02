"""Build the matched surfaces, registration bores and keyed stepped spindle.
Requires CadQuery. Run this file to export three STEP solids next to it.
"""
from pathlib import Path
import json
import cadquery as cq
import numpy as np
V=cq.Vector
HERE=Path(__file__).resolve().parent
P=np.array([2.49,-.15,0.])
Y=np.array([1.34,-.01,0.])
C=np.array([1.8,-.01,0.])
R=.30
RN=.16
LEAD=.060;REAR=.090;ANGLE=65.;RELIEF=.005;BACK=.0006;KNEE=.179;SLOT=.181;HUB=.177
HALF=0.8128


def load(name):
    return cq.importers.importStep(str(HERE.parent/'spring_bias'/(name+'.step'))).val()
def body():
    return load('replacement_hook'),load('keyed_spindle'),load('spring_at_closed'),None,None,load('swinging_jaw')
def zc(x,y,z,z1,r):
    return cq.Solid.makeCylinder(r,z1-z,V(x,y,z),V(0,0,1))
def sphere(c,r):
    return cq.Solid.makeSphere(float(r),V(*c),angleDegrees1=-90,angleDegrees2=90)


def box(lo,hi):
    return cq.Solid.makeBox(*(np.array(hi)-lo),V(*lo))


def solids(off):
    hook,shaft,wire,_,_,jaw=body()
    rpad=.70;left=Y[0]-R;floor=Y[1]-R
    centers=np.array([Y-[R+rpad-off[0],0.,0.],Y-[0.,R+rpad-off[1],0.],C-[off[2],0.,0.]])
    # Trim the two fixed spheres to shallow crowns and a 0.005 mm root; the
    # union removes the root overlap with the existing steel face.
    pads=[sphere(centers[0],rpad).intersect(box([left-.005,-2.,-2.],[3.,2.,2.])),
          sphere(centers[1],rpad).intersect(box([0.,floor-.005,-2.],[3.,2.,2.])),sphere(centers[2],RN)]
    H=hook.fuse(pads[0],pads[1]).clean();J=jaw.fuse(pads[2]).clean()
    for name,part in [('hook',H),('jaw',J)]:
        if not part.isValid() or len(part.Solids())!=1:raise ValueError((name,len(part.Solids())))
    return H,J,hook,jaw,shaft,wire,pads,centers


def clipped_bore(radius,z0,z1):
    # The two planar faces touch a round journal simultaneously at the design
    # center. The round relief clears every other point of this seated shaft.
    hole=zc(*P[:2],z0,z1,radius+RELIEF)
    for sign in [-1.,1.]:
        mask=box([P[0]-.40,P[1]-.40,z0-.01],[P[0]+radius,P[1]+.40,z1+.01]).rotate(tuple(P),tuple(P+[0,0,1]),sign*ANGLE)
        hole=hole.intersect(mask)
    hole=hole.intersect(box([P[0]-radius-BACK,P[1]-.4,z0-.01],[P[0]+.4,P[1]+.4,z1+.01]))
    return hole


def registered(off):
    hook,jaw,h0,j0,rotor,wire,pads,centers=solids(off)
    u,v=P[:2]
    # Re-form just the two existing guide ears; trim the filling cylinders to
    # their original longitudinal positions and bore them with opposed V lands.
    for a,b,rad in [(-HALF,-SLOT,LEAD),(SLOT,HALF,REAR)]:
        plug=zc(u,v,a,b,.100);hook=hook.fuse(plug)
        hook=hook.cut(clipped_bore(rad,a-.001,b+.001))
    hook=hook.clean()
    # The leading circle passes the D-flat on the central arm and the larger
    # rear guide. The middle key is the existing D. Round running surfaces
    # prevent clearance changes as the shaft turns through the opening stroke.
    trim=zc(u,v,-HALF-.04,HALF-.002,.110)
    rotor=rotor.cut(trim)
    leading=zc(u,v,-HALF,-KNEE+.001,LEAD)
    middle=zc(u,v,-KNEE,KNEE,.09).cut(box([u+.060,v-.12,-.20],[u+.12,v+.12,.20]))
    rear=zc(u,v,KNEE-.001,HALF+.004,REAR)
    rotor=rotor.fuse(leading,middle,rear).clean()
    # The complete axial guide collar is built into the arm, which is
    # inserted radially first. The removable spindle passes its D socket.
    collar=zc(u,v,-HUB,HUB,.134)
    socket=zc(u,v,-HUB-.002,HUB+.002,.0925).cut(box([u+.063,v-.15,-HUB-.005],[u+.15,v+.15,HUB+.005]))
    ring=collar.cut(socket)
    jaw=jaw.cut(zc(u,v,-HUB-.01,HUB+.01,.131)).fuse(ring).clean()
    return hook,rotor,jaw,wire,pads

if __name__=='__main__':
    cfg=json.loads((HERE/'dimensions.json').read_text())
    H,S,J,wire,p=registered(cfg['radial_additions_mm'])
    for name,part in [('registered_hook',H),('stepped_spindle',S),('registered_jaw',J)]:
        if len(part.Solids())!=1 or not part.isValid():raise ValueError(name)
        cq.exporters.export(part,str(HERE/(name+'.step')))
