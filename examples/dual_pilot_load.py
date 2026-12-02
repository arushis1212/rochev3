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


def shaft_intersections(q, s, spec, rear, direction):
    """Locate the signed crossings of the triangulated bight by both finite shaft axes."""
    start, stop = spec['bight_marks_mm']
    labels = np.r_[start, s[(s > start) & (s < stop)], stop]
    rim = np.column_stack([np.interp(labels, s, col) for col in q.T])
    center = rim.mean(axis=0)
    result = []
    for pin, origin in enumerate(rear):
        extension = spec['pilot0_rear_extension_mm'] if pin == 0 else 0.
        base = origin - extension * direction
        hits = []
        for a, b in zip(rim, np.roll(rim, -1, axis=0)):
            system = np.column_stack([a-center, b-center, -direction])
            det = np.linalg.det(system)
            if abs(det) <= 1e-10:
                continue
            u, v, h = np.linalg.solve(system, base-center)
            if min(u,v) >= 0 and u+v <= 1 and 0 < h < spec['shaft_axis_length_mm'] + extension:
                hits.append((h, np.sign(det)))
        if len(hits) != 1 or hits[0][1] != 1:
            raise ValueError(f'Pin {pin} does not have one positive finite-shaft crossing')
        result.append(hits[0][0])
    return result


def replay_marked_slip(trace, s, rest, weights, spec, rear, basis, route):
    """Reconstruct the marked section and local shaft force balance for each saved pose."""
    angles, states = trace['angle_deg'], trace['centerline_mm']
    if (states.shape != (16, len(s), 3) or angles.shape != (16,) or
            not np.isfinite(states).all() or not np.all(np.diff(angles) > 0) or
            not np.allclose(angles[[0,-1]], [.1064,.15], rtol=0., atol=1e-12)):
        raise ValueError('The replay requires the starting pose and 15 ordered opening poses')
    force = trace['pilot_normal_N']
    if force.shape != (16,2) or not np.isfinite(force).all() or np.any(force <= 0):
        raise ValueError('Both shafts must have a positive finite bearing force at every pose')
    # The loaded pair was moved inward previously. This replay starts after the
    # right pilot retreats 0.0275 mm along the same final transverse direction.
    pin_centers = rear.copy()
    transverse = route[-1] - route[-2]
    retreat = float(trace['second_pilot_retreat_mm'])
    if not np.isclose(retreat, .0275, rtol=0, atol=1e-12):
        raise ValueError('Unexpected right-pilot starting pose')
    pin_centers[1] -= retreat * transverse/np.linalg.norm(transverse)
    direction = basis[:,2]
    radial = spec['yarn_radius_mm'] + spec['pilot_radius_mm']
    mark = spec['receiver_grip_mark_mm']
    material_xyz = np.array([[np.interp(mark, s, col) for col in q.T] for q in states])
    moved = np.linalg.norm(material_xyz - material_xyz[0], axis=1)
    if not np.allclose(moved, trace['mark_displacement_mm'], rtol=0., atol=1e-10) or not np.all(np.diff(moved)>0):
        raise ValueError('The material displacement does not match the section at 1073 mm')
    normal, shear, slip = (trace[k] for k in ('crown_normal_N', 'crown_shear_N', 'crown_slip_increment_mm'))
    if (any(a.shape != (15,4) or not np.isfinite(a).all() for a in (normal,shear,slip))
            or np.any(normal <= 0) or np.any(shear < 0) or np.any(slip < 0)
            or np.any(shear > .22*normal+1.e-12) or not np.any(slip > 0)):
        raise ValueError('The crown tractions or slip increments exceed their physical bounds')
    peak = 0.
    for i,q in enumerate(states):
        heights = shaft_intersections(q, s, spec, pin_centers, direction)
        _, gradient = energy_gradient(q, rest, spec['energy_axial_N'], spec['energy_bending_Nmm2'])
        gradient[:,2] += weights
        for pin,origin in enumerate(pin_centers):
            tail = spec['pilot0_rear_extension_mm'] if pin == 0 else 0.
            d, toward_pin, _, fraction = distances(origin-tail*direction,
                origin+spec['shaft_axis_length_mm']*direction, q)
            edge = int(np.argmin(d))
            if abs(d[edge]-radial)>spec['permitted_solid_overlap_mm']:
                raise ValueError(f'Pose {i}, pin {pin} has no surface contact')
            # These two elements have no additional tractions at their end nodes.
            f = fraction[edge]
            traction = -force[i,pin]*toward_pin[edge]/d[edge]
            nodal = np.array([1-f, f])[:,None]*traction
            error = abs(gradient[edge:edge+2]-nodal).max()
            if error>spec['permitted_force_residual_N']:
                raise ValueError(f'Pose {i}, pin {pin} exceeds the local force tolerance')
            peak = max(error,peak)
    print(f'{len(states)-1} marked-slip poses to {angles[-1]:.6f}°, mark travel {1000*moved[-1]:.6f} µm')
    print(f'Final pilot loads {1e6*force[-1,0]:.6f}, {1e6*force[-1,1]:.6f} µN; '
          f'shaft intersections {heights[0]:.6f}, {heights[1]:.6f} mm')
    print(f'Peak pin-contact node residual across marked poses {1e6*peak:.6f} µN')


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
    for name, state in [('Closed', q), ('Open', open_q)]:
        for pin, height in enumerate(shaft_intersections(state, s, spec, rear, B[:, 2])):
            print(f'{name} receiver, pin {pin} intersects the bight at {height:.6f} mm from its rear')
    with np.load(FIXTURE/'marked_slip.npz', allow_pickle=False) as trace:
        replay_marked_slip(trace, s, rest, w, spec, rear, B, route)


if __name__ == '__main__':
    main()
