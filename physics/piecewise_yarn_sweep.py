"""Certify the clearance of a moving finite-radius straight element from a CAD solid.

All lengths are in mm and times are in seconds. The caller supplies a bound
on each endpoint's Euclidean acceleration on each smooth interval. Separate
intervals may have different velocities at their shared impact position.
"""
import cadquery as cq
import numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape


def separation_at(shape, nodes):
    segment = cq.Edge.makeLine(*(cq.Vector(*p) for p in nodes))
    tool = BRepExtrema_DistShapeShape(segment.wrapped, shape.wrapped)
    tool.Perform()
    if not tool.IsDone() or not tool.NbSolution():
        raise ValueError("CAD minimum distance query failed")
    distance = tool.Value()
    if distance < 1e-14:
        return distance, None
    a = np.asarray(tool.PointOnShape1(1).Coord())
    b = np.asarray(tool.PointOnShape2(1).Coord())
    return distance, (a-b)/distance


def smooth_sweep(shape, at, start, finish, acceleration, radius=.3, tolerance=1e-7, max_depth=18):
    """Enclose the entire space-time surface, including the segment interior."""
    accel = np.broadcast_to(np.asarray(acceleration, dtype=float), (2,))
    if not (np.all(np.isfinite(accel)) and np.all(accel >= 0)
            and 0 <= start < finish and radius > tolerance >= 0):
        raise ValueError("Invalid interval, bounds or yarn dimensions")
    p, q = at(start), at(finish)
    # The linear interpolant of a twice differentiable curve has uniform
    # Euclidean error <= sup ||q''|| * h² / 8. Material interpolation is convex.
    def sag(a, b):
        return (accel*(b-a)**2/8 + 2e-11)[:, None]
    radius_pad = radius+.01
    lower = np.minimum(p,q)-sag(start,finish)
    upper = np.maximum(p,q)+sag(start,finish)
    lo, hi = lower.min(0)-radius_pad, upper.max(0)+radius_pad
    clipped = None
    minimum = sampled = np.inf
    cells = normal_cells = 0
    queue = [(start, finish, p, q, 0)]
    while queue:
        a, b, left, right, depth = queue.pop()
        t = (a+b)/2
        mid = at(t)
        dist, n = separation_at(shape, mid)
        cells += 1
        sampled = min(sampled, dist-radius)
        if dist-radius < -tolerance:
            return dict(passed=False, mode="native penetration", sample_s=t,
                        sampled_gap_mm=sampled, cells=cells)
        dev = sag(a,b).ravel()
        d = np.maximum(np.linalg.norm(left-mid,axis=1), np.linalg.norm(right-mid,axis=1))
        bound = dist-radius-max(d+dev)
        if bound < -tolerance and n is not None:
            if clipped is None:
                clipped = shape.intersect(cq.Solid.makeBox(*(hi-lo), cq.Vector(*lo)))
            if not clipped.Solids():
                bound = radius_pad-radius
            else:
                # The distant square contains the projections of the entire
                # clipped stock. Its CAD distance gives the stock support along n.
                center = (hi+lo)/2
                reach = 10+np.linalg.norm(hi-lo)
                plane = cq.Face.makePlane(4*reach,4*reach,cq.Vector(*(center+reach*n)),cq.Vector(*n))
                support = reach-plane.distance(clipped)
                yarn_min = min(np.minimum((left-center)@n,(right-center)@n)-dev)
                bound = max(bound, min(radius_pad-radius, yarn_min-support-radius-2e-10))
                normal_cells += 1
        if bound >= -tolerance:
            minimum = min(minimum, bound)
        elif depth == max_depth:
            return dict(passed=False, mode="clearance enclosure unresolved", interval_s=[a,b],
                        lower_bound_mm=bound, sampled_gap_mm=sampled, cells=cells)
        else:
            queue.extend([(t,b,mid,right,depth+1), (a,t,left,mid,depth+1)])
    return dict(passed=True, lower_bound_mm=minimum, sampled_gap_mm=sampled, cells=cells,
                support_plane_cells=normal_cells)
