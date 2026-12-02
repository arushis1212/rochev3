"""Check every moving yarn segment against the hook, open gate and hinge pin."""
import json
from pathlib import Path

import cadquery as cq
import numpy as np

from examples.receiver_wrist import bounds, components

DATA = Path(__file__).resolve().parents[1] / 'cad/receiver_wrist/open_eye'


def segment_gap(shape, ends):
    p, q = ends
    length = np.linalg.norm(q-p)
    if length < 1e-6:
        return cq.Vertex.makeVertex(*((p+q)/2)).distance(shape)-length/2
    return cq.Edge.makeLine(cq.Vector(*p), cq.Vector(*q)).distance(shape)


def swept_clearance(shape, controls, radius, tolerance):
    """Enclose the two quadratic endpoint trajectories on the entire interval."""
    queue = [(controls, 0)]
    minimum = float('inf')
    while queue:
        points, depth = queue.pop()
        halves = (points[:,:-1]+points[:,1:])/2
        mid = (halves[:,0]+halves[:,1])/2
        skin = segment_gap(shape, mid)-radius
        # Every endpoint remains in its Bézier control hull. Linear interpolation
        # between endpoints preserves this bound over the entire strand segment.
        travel = np.max(np.linalg.norm(points-mid[:,None,:], axis=2))
        if skin-travel >= -tolerance:
            minimum = min(minimum,skin-travel)
            continue
        if skin < -tolerance:
            raise ValueError('Yarn enters the solid')
        if depth >= 22:
            raise ValueError('Interval bound remains unresolved')
        queue.extend([(np.stack([points[:,0],halves[:,0],mid],axis=1),depth+1),
                      (np.stack([mid,halves[:,1],points[:,2]],axis=1),depth+1)])
    return minimum


def replay(folder=DATA):
    spec=json.loads((folder/'motion.json').read_text())
    parts=components(folder/'open_eye.step')
    if set(parts)!={'hook','gate','pin'}:
        raise ValueError('Incomplete open-eye assembly')
    radius,tol=spec['free_yarn_radius_mm'],spec['skin_tolerance_mm']
    last=None
    results=[]
    for row in spec['intervals']:
        if last is not None and last!=row['start_material_sha256']:
            raise ValueError('Discontinuous material history')
        with np.load(folder/row['file']) as data:
            tags,points,margin=(data[k] for k in ('marks_mm','control_points_mm','curvature_allowance_mm'))
        if (len(tags)<2 or points.shape!=(len(tags),3,3) or margin.shape!=tags.shape or
            not np.all(np.diff(tags)>0) or not np.isfinite(points).all() or not np.isfinite(margin).all() or np.min(margin)<0):
            raise ValueError('Invalid yarn geometry')
        low=np.minimum(points[:-1].min(axis=1),points[1:].min(axis=1))
        high=np.maximum(points[:-1].max(axis=1),points[1:].max(axis=1))
        guard=radius+np.maximum(margin[:-1],margin[1:])
        near=0
        minimum=float('inf')
        for shape in parts.values():
            floor,ceiling=bounds(shape)
            gap=np.linalg.norm(np.maximum(0,np.maximum(floor-high,low-ceiling)),axis=1)-guard
            separated=gap>tol
            minimum=min(minimum,float(np.min(gap[separated],initial=np.inf)))
            for j in np.flatnonzero(~separated):
                near+=1
                minimum=min(minimum,swept_clearance(shape,points[j:j+2],guard[j],tol))
        results.append(dict(material_edges=len(tags)-1,pairs=(len(tags)-1)*len(parts),refined=near,lower_gap_mm=minimum))
        last=row['end_material_sha256']
    return results


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
