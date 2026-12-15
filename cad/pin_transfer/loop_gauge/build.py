"""Build the F2-A isolated two-slide loop gauge and check its printed parts."""
import json
import math
import signal
import struct
from collections import Counter
from pathlib import Path
import cadquery as cq

HERE=Path(__file__).resolve().parent
D=json.loads((HERE/'dimensions.json').read_bytes())
W,H=D['base_xy']
T=D['base_thickness']
L=D['runner_length']
R=D['runner_width']/2
Z=D['runner_thickness']
C=D['side_allowance']
P=D['nose_half_width']


def box(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,(x,y,z))


def place(part,k,delta=0):
    station=D['stations'][k]
    x,y=station['bearing_xy_mm']
    a,b=D['origin_xy']
    return part.translate((-delta,0,0)).rotate((0,0,0),(0,0,1),station['angle_deg']).translate((a+x,b+y,T))


def runner():
    a=D['nose_length']
    b=D['taper_end']
    seq=[(-P,-P),(a,-P),(b,-R),(L,-R),(L,R),(b,R),(a,P),(-P,P)]
    part=cq.Workplane('XY').polyline(seq).close().extrude(Z).val()
    length=D['thumb_length']
    pad=box(D['thumb_center']-length/2,-R,Z,length,2*R,D['thumb_height'])
    drill=cq.Solid.makeCylinder(D['pilot_diameter']/2,Z+2,(0,0,-1))
    return part.fuse(pad).cut(drill).clean()


def deck():
    deck=box(0,0,0,W,H,T)
    a=D['guide_start']
    h=D['guide_height']
    w=D['guide_width']
    for k in (0,1):
        for y in (R+C,-R-C-w):
            deck=deck.fuse(place(box(a,y,0,L-a,w,h),k))
        deck=deck.fuse(place(box(L,-R-C-w,0,D['end_stop'],2*(R+C+w),h),k))
    return deck.clean()


def pin(pt):
    r=D['pin_diameter']/2
    h=Z+pt['top_above_slide_mm']-r
    return cq.Solid.makeCylinder(r,h).fuse(cq.Solid.makeSphere(r,(0,0,h))).clean()


def valid(obj):
    if len(obj.Solids())!=1 or not obj.isValid() or obj.Volume()<=0:
        raise ValueError('Invalid part')
    return obj.Solids()[0]


def mesh_check(file):
    buf=file.read_bytes()
    count,=struct.unpack_from('<I',buf,80)
    if len(buf)!=84+50*count:raise ValueError('Expected binary STL')
    uses=Counter()
    volume=0.
    for k in range(count):
        vs=[struct.unpack_from('<fff',buf,96+50*k+12*j) for j in range(3)]
        a,b,c=map(cq.Vector,vs)
        if (b-a).cross(c-a).Length<1.e-10:raise ValueError('Degenerate facet')
        volume+=a.dot(b.cross(c))/6
        for j in range(3):uses[vs[j-1],vs[j]]+=1
    if volume<=0 or any(n!=1 or uses[b,a]!=1 for (a,b),n in uses.items()):
        raise ValueError('Mesh is open or has inconsistent edge incidence')
    return dict(facets=count,volume_mm3=volume)


def export(part,name):
    solid=valid(part)
    file=HERE/(name+'.stl')
    solid.exportStl(str(file),tolerance=.005,angularTolerance=.08)
    mesh=mesh_check(file)
    if abs(mesh['volume_mm3']/solid.Volume()-1)>.001:raise ValueError('Mesh volume')
    bb=solid.BoundingBox()
    return dict(name=name,box_mm=[bb.xlen,bb.ylen,bb.zlen],volume_mm3=solid.Volume(),mesh=mesh)


def run():
    base=valid(deck())
    slide=valid(runner())
    pieces=[export(base,'base'),export(slide,'slide')]
    bb=base.BoundingBox()
    if bb.xmin<-.0001 or bb.ymin<-.0001 or bb.xmax>W+.0001 or bb.ymax>H+.0001:
        raise ValueError('Rails exceed platform')
    finished=valid(slide.cut(cq.Solid.makeCylinder(D['pin_diameter']/2,Z+2,(0,0,-1))))
    half=D['pin_diameter']/2
    if P-half<1:raise ValueError('Insufficient nose wall')
    # Over both sliders' entire travel, all noses lie in separate open half-spaces.
    # Translation makes X affine, so either endpoint gives the limiting X extent.
    shims=[st['start_shim_mm'] for st in D['stations']]
    poses=[[place(finished,k,u) for u in (0,shims[k])] for k in range(2)]
    clearance=min(p.BoundingBox().xmin for p in poses[0])-max(p.BoundingBox().xmax for p in poses[1])
    if clearance<=0:raise ValueError('Slider envelopes overlap')
    # At both stops, guides are outside the slide by C on each side. The smaller
    # slide X at retraction only increases distance to the rear stop.
    contacts=[]
    for k,row in enumerate(poses):
        for p in row:
            v=base.intersect(p).Volume()
            if v>1.e-8:raise ValueError('Slide crosses deck')
            contacts.append(v)
    stations=[]
    for label,ds in [('entry',shims),('first_spread',[0.,shims[1]]),('both_spread',[0.,0.])]:
        axes=[place(cq.Vertex.makeVertex(0,0,0),k,ds[k]).Center() for k in range(2)]
        pitch=(axes[1]-axes[0]).Length
        stations.append(dict(pose=label,centers_mm=pitch,inside_mm=pitch-2*half,outside_mm=pitch+2*half))
        parts=[base]
        for k in range(2):
            parts.extend([place(finished,k,ds[k]),place(valid(pin(D['stations'][k])),k,ds[k])])
        step=HERE/(label+'.step')
        cq.Compound.makeCompound(parts).exportStep(str(step))
        restored=cq.importers.importStep(str(step)).val()
        if len(restored.Solids())!=5 or not restored.isValid():raise ValueError('STEP readback')
        for i,part in enumerate(parts):
            for other in parts[:i]:
                if part.intersect(other).Volume()>1.e-7:raise ValueError('Interpenetrating parts')
    out=dict(revision=D['revision'],parts=pieces,print_quantities=[1,2],assembly_stations=stations,
             slide_separation_bound_mm=clearance,max_stop_intersection_mm3=max(contacts),
             nominal_side_allowance_mm=C,minimum_pin_wall_mm=P-half,
             full_density_volume_cm3=(base.Volume()+2*slide.Volume())/1000,
             scope='Nominal isolated gauge. Sliding fit, pin retention, loop response and print accuracy require physical measurement.')
    (HERE/'checks.json').write_text(json.dumps(out,indent=2)+'\n')
    print(stations,clearance,out['full_density_volume_cm3'])


if __name__=='__main__':
    signal.alarm(180)
    run()
