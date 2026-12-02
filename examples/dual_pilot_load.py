"""Check swept pin-to-cloth clearance and the two local elastic load balances."""
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from physics.roche_contact3d import closest_segments
from physics.roche_rod import energy_gradient

FIXTURE = ROOT / 'cad' / 'pin_transfer' / 'dual_pilot'


def distances(a, b, cloth):
    start = np.broadcast_to(a, (len(cloth)-1, 3))
    end = np.broadcast_to(b, start.shape)
    return closest_segments(start, end, cloth[:-1], cloth[1:])


def swept_distance(a, axis, motion, cloth):
    """Segment against the planar parallelogram swept by the shaft centerline."""
    corners = np.array([a, a + axis, a + axis + motion, a + motion])
    result = np.full(len(cloth)-1, np.inf)
    for u, v in zip(corners, np.roll(corners, -1, axis=0)):
        if np.linalg.norm(v-u) > 1e-12:
            result = np.minimum(result, distances(u, v, cloth)[0])
    normal = np.cross(axis, motion)
    if np.linalg.norm(normal) < 1e-12:
        return result
    normal /= np.linalg.norm(normal)
    basis = np.column_stack([axis, motion])
    # Interior closest points include edge-plane intersections and the projected
    # endpoint of a fabric segment whose closest point lies inside the sheet.
    inverse = np.linalg.pinv(basis)
    heights = (cloth-a) @ normal
    UV = (cloth-a) @ inverse.T
    inside = np.all((UV >= 0) & (UV <= 1), axis=1)
    ends = np.where(inside, abs(heights), np.inf)
    result = np.minimum(result, np.minimum(ends[:-1], ends[1:]))
    dh = np.diff(heights)
    crossing = np.zeros(len(dh))
    np.divide(-heights[:-1], dh, out=crossing, where=abs(dh)>1e-12)
    UV_hit = UV[:-1] + crossing[:, None] * np.diff(UV, axis=0)
    hit = ((abs(dh)>1e-12) & (crossing>=0) & (crossing<=1)
           & np.all((UV_hit>=0) & (UV_hit<=1), axis=1))
    result[hit] = 0.
    return result


def main():
    spec = json.loads((FIXTURE/'fixture.json').read_text())
    with np.load(FIXTURE/'yarn.npz', allow_pickle=False) as data:
        old, initial, q, s, rest, w, open_q = (data[k] for k in (
            'older_mm', 'start_mm', 'loaded_mm', 'marks_mm', 'rest_mm', 'weight_N','open_mm'))
    B = np.array(spec['columns_pilot_frame'])
    rear = np.array(spec['rear_centers_mm'])
    axis = B[:, 2] * spec['shaft_axis_length_mm']
    route = np.array(spec['pilot_1_path_local_mm']) @ B.T
    radial = spec['pilot_radius_mm'] + spec['yarn_radius_mm']
    gaps = [swept_distance(rear[1]+a, axis, b-a, old).min()-radial
            for a, b in zip(route, route[1:])]
    fresh = [swept_distance(rear[1]+a, axis, b-a, initial).min()-radial
             for a, b in zip(route[:2], route[1:3])]
    if min(gaps) <= 0 or min(fresh) < 0:
        raise ValueError('The unloaded approach intersects yarn')
    print('Older yarn clearance per stroke (mm):', ', '.join(f'{x:.6f}' for x in gaps))
    print('Fresh yarn clearance before loading (mm):', ', '.join(f'{x:.6f}' for x in fresh))

    _, gradient = energy_gradient(q, rest, spec['energy_axial_N'], spec['energy_bending_Nmm2'])
    gradient[:, 2] += w
    rear[1] += route[-1]
    for i, origin in enumerate(rear):
        tail = spec['pilot0_rear_extension_mm'] if i == 0 else 0.
        d, toward_pin, _, t = distances(origin-tail*B[:,2], origin+axis, q)
        j = int(np.argmin(d))
        normal = -toward_pin[j]/d[j]
        fraction = t[j]
        mark = s[j]+fraction*(s[j+1]-s[j])
        force = spec['inward_load_N'][i]
        nodal = force * np.array([1-fraction, fraction])[:, None] * normal
        residual = np.max(abs(gradient[j:j+2]-nodal))
        if (abs(d[j]-radial) > spec['permitted_solid_overlap_mm'] or force <= 0
                or abs(mark-spec['material_at_contact_mm'][i])>2e-5
                or residual > spec['permitted_force_residual_N']):
            raise ValueError(f'Pilot {i} did not reproduce contact and load balance')
        print(f'Pilot {i} contacts material {mark:.6f} mm with {1000*force:.6f} mN; '
              f'two-node force residual {1e6*residual:.6f} µN')


    _, open_gradient = energy_gradient(open_q, rest, spec['energy_axial_N'], spec['energy_bending_Nmm2'])
    open_gradient[:, 2] += w
    marked = set()
    for load in spec['open_reactions']:
        pin, edge, force = load['pin'], load['segment'], load['normal_N']
        tail = spec['pilot0_rear_extension_mm'] if pin==0 else 0.
        d, toward_pin, _, local_t = distances(rear[pin]-tail*B[:,2], rear[pin]+axis, open_q[edge:edge+2])
        f = local_t[0]
        if force<=0 or abs(d[0]-radial)>1e-7 or abs(f-load['fraction'])>2e-6:
            raise ValueError('Unregistered pose contact failed')
        open_gradient[edge:edge+2] += force*np.array([1-f,f])[:,None]*toward_pin[0]/d[0]
        marked.update([edge,edge+1])
    for load in spec['open_old_contacts']:
        i, j = load['fresh_segment'], load['older_segment']
        d, normal, t, _ = closest_segments(open_q[i:i+1],open_q[i+1:i+2],old[j:j+1],old[j+1:j+2])
        if abs(d[0]-2*spec['yarn_radius_mm'])>1e-7 or load['force_N']<=0:
            raise ValueError('Fresh-to-older yarn contact failed')
        open_gradient[i:i+2] -= load['force_N'] * np.array([1-t[0],t[0]])[:,None]*normal[0]/d[0]
    residual = abs(open_gradient[sorted(marked)]).max()
    if residual>spec['permitted_force_residual_N']:
        raise ValueError('Load residual at the released pin contacts')
    print(f'Open receiver pin-contact node residual {1e6*residual:.6f} µN')
    start, stop = spec['bight_marks_mm']
    label = np.r_[start, s[(s>start)&(s<stop)],stop]
    for name, state in [('Closed',q),('Open',open_q)]:
        rim=np.column_stack([np.interp(label,s,c) for c in state.T])
        center=rim.mean(0)
        for pin, rear_point in enumerate(rear):
            extension=spec['pilot0_rear_extension_mm'] if pin==0 else 0.
            base=rear_point-extension*B[:,2]
            hits=[]
            for a,b in zip(rim,np.roll(rim,-1,axis=0)):
                mat=np.column_stack([a-center,b-center,-B[:,2]])
                if abs(np.linalg.det(mat))<=1e-10:
                    continue
                u,v,h=np.linalg.solve(mat,base-center)
                if min(u,v)>=0 and u+v<=1 and 0<h<spec['shaft_axis_length_mm']+extension:
                    hits.append((h,np.sign(np.linalg.det(mat))))
            if len(hits)!=1 or hits[0][1]!=1:
                raise ValueError('Finite shaft does not cross the bight once')
            print(f'{name} receiver, pin {pin} intersects the bight at {hits[0][0]:.6f} mm from its rear')


if __name__ == '__main__':
    main()
