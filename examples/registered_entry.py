"""Replay contact pressure and wrench on the entry receiver at 14 material states."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parents[1] / "cad/receiver_wrist/registered_entry"


def close(label, actual, expected, tolerance):
    error = float(np.max(np.abs(np.asarray(actual) - expected)))
    if not np.isfinite(error) or error > tolerance:
        raise ValueError(f"{label} residual {error:.9g} exceeds {tolerance:.9g}")
    return error


def positive_margin(label, margin, tolerance):
    if not np.all(np.isfinite(margin)) or np.min(margin) < -tolerance:
        raise ValueError(f"{label} margin {np.min(margin):.9g}")


def verify_cad(folder, data, tolerance):
    import cadquery as cq

    faces = {}
    for body_number, body_name in enumerate(("hook", "jaw")):
        solid = cq.importers.importStep(str(folder / f"landing_{body_name}.step")).val()
        if not solid.isValid() or len(solid.Solids()) != 1:
            raise ValueError(f"Invalid {body_name} solid")
        for crown, surface in ((True, "SPHERE"), (False, "PLANE")):
            faces[body_number, crown] = [f for f in solid.Faces() if f.geomType() == surface]
    largest = 0.0
    for point, normal, body, crown in zip(data["point_mm"], data["normal"],
                                         data["body"], data["is_crown"], strict=True):
        vertex = cq.Vertex.makeVertex(*point)
        eligible = faces[body, crown]
        candidates = [(vertex.distance(face), face) for face in eligible]
        hits = [face for distance, face in candidates if distance <= tolerance]
        if not hits:
            raise ValueError(f"Contact site {point} is outside its trimmed STEP face")
        error = min(np.linalg.norm(np.asarray(face.normalAt(cq.Vector(*point)).toTuple()) - normal)
                    for face in hits)
        close("STEP surface normal", error, 0.0, 1e-6)
        largest = max(largest, min(distance for distance, _ in candidates))
    return largest


def station_result(data, cfg, k):
    ft = cfg["force_tolerance_N"]
    mt = cfg["moment_tolerance_Nmm"]
    gt = cfg["geometry_tolerance_mm"]
    begin, end = data["site_offsets"][k:k + 2]
    sl = slice(begin, end)
    p, n, f = (data[key][sl] for key in ("point_mm", "normal", "site_force_N"))
    edge = data["edge"][sl]
    u = data["edge_parameter"][sl]
    body = data["body"][sl]
    crown = data["is_crown"][sl]
    length = data["flat_length_mm"][sl]
    q = data["vertices_mm"][k]
    s = data["s_mm"][k]
    if np.any(np.diff(s) <= 0) or np.any((u < 0) | (u > 1)) or len(q) != len(s):
        raise ValueError("Invalid yarn edge or material coordinate")
    if np.count_nonzero(crown) != 4 or np.any((body != 0) & (body != 1)):
        raise ValueError("Expected four spherical crowns on the hook and jaw")
    span = q[edge + 1] - q[edge]
    center = q[edge] + u[:, None] * span
    arm = p - center

    # Resolve traction into normal compression and shear at each native surface.
    close("unit normals", np.linalg.norm(n, axis=1), 1.0, 1e-10)
    load = np.sum(f * n, axis=1)
    shear = np.linalg.norm(f - load[:, None] * n, axis=1)
    close("recorded contact load (N)", load, data["normal_load_N"][sl], 1e-10)
    positive_margin("unilateral contact (N)", load, 1e-10)
    reserve = cfg["friction_coefficient"] * load - shear
    positive_margin("static friction (N)", reserve, 1e-10)
    depth = cfg["yarn_radius_mm"] + np.sum(arm * n, axis=1)
    expected_crown = cfg["crown_stiffness_N_per_mm"] * np.maximum(0, depth[crown])
    close("spring crown force (N)", load[crown], expected_crown, 1e-10)
    close("flat contact skin (mm)", depth[~crown], 0.0, gt)
    positive_margin("finite land load (N)", cfg["flat_line_load_limit_N_per_mm"] * length[~crown] - load[~crown], 1e-10)
    for i in (0, 1):
        positive_margin("part load (N)", cfg["per_body_normal_limit_N"] - load[body == i].sum(), 1e-10)
    positive_margin("combined load (N)", cfg["assembly_normal_limit_N"] - load.sum(), 1e-10)

    # Both basis matrices map column vectors from their named frame into world XYZ.
    source = data["section_to_world"][k]
    receiver = data["receiver_to_world"][k]
    for basis in (source, receiver):
        close("orthonormal basis", basis.T @ basis, np.eye(3), 1e-9)
        close("right-handed basis", np.linalg.det(basis), 1.0, 1e-9)
    section_to_receiver = receiver.T @ source
    expected_f = section_to_receiver @ data["source_force_N"][k]
    expected_m = section_to_receiver @ data["source_moment_Nmm"][k]
    mark = np.asarray(cfg["mark_receiver_mm"])
    actual_m = np.cross(p - mark, f).sum(axis=0)
    force_error = close("resultant force (N)", f.sum(axis=0), expected_f, ft)
    moment_error = close("moment about marked yarn (N mm)", actual_m, expected_m, mt)
    jaw = body == 1
    pivot_torque = np.cross(p[jaw] - cfg["pivot_receiver_mm"], f[jaw]).sum(axis=0)[2]
    close("jaw pivot torque (N mm)", pivot_torque, cfg["pivot_torque_target_Nmm"], mt)

    # A force applied at the yarn surface loads both endpoints of its centerline edge.
    surface_m = np.cross(arm, f)
    couple_force = np.cross(surface_m, span) / np.sum(span * span, axis=1)[:, None]
    nodal = np.zeros_like(q)
    np.add.at(nodal, edge, (1 - u[:, None]) * f - couple_force)
    np.add.at(nodal, edge + 1, u[:, None] * f + couple_force)
    twist = np.zeros(len(s) - 1)
    np.add.at(twist, edge, np.sum(surface_m * span, axis=1) / np.linalg.norm(span, axis=1))
    close("free edge-axis torque (N mm)", twist, 0.0, mt)

    tag = cfg["mark_material_mm"]
    j = np.searchsorted(s, tag) - 1
    if j < 0 or j >= len(s) - 1:
        raise ValueError("Missing marked material")
    b = (tag - s[j]) / (s[j + 1] - s[j])
    close("marked point in receiver frame (mm)", (1 - b) * q[j] + b * q[j + 1], mark, gt)
    expected_nodes = np.zeros_like(q)
    section_couple = section_to_receiver @ np.r_[data["source_couple_N"][k], 0.0]
    expected_nodes[j] = (1 - b) * expected_f - section_couple
    expected_nodes[j + 1] = b * expected_f + section_couple
    nodal_error = close("material nodal forces (N)", nodal, expected_nodes, ft)
    return int(data["station"][k]), np.linalg.norm(expected_f), force_error, moment_error, nodal_error, pivot_torque


def verify(folder=DATA, check_cad=False):
    cfg = json.loads((folder / "fixture.json").read_bytes())
    for name, expected in cfg["sha256"].items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Changed benchmark file {name}")
    with np.load(folder / "contacts.npz", allow_pickle=False) as data:
        if not np.array_equal(data["station"], np.arange(50, 64)):
            raise ValueError("Expected the 14 registered snapshots")
        rows = [station_result(data, cfg, k) for k in range(len(data["station"]))]
        geometry = verify_cad(folder, data, cfg["geometry_tolerance_mm"]) if check_cad else None
    return rows, geometry


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cad", action="store_true", help="Check each point and normal against the STEP faces using CadQuery")
    rows, geometry = verify(check_cad=parser.parse_args().cad)
    print("State  |F| (mN)   force error (µN)   moment error (µN mm)   nodal error (µN)   pivot (mN mm)")
    for state, force, fe, me, ne, pivot in rows:
        print(f"{state:5d}  {force * 1e3:8.4f}   {fe * 1e6:16.4g}   {me * 1e6:20.4g}   {ne * 1e6:16.4g}   {pivot * 1e3:12.6f}")
    if geometry is not None:
        print(f"Largest native face distance: {geometry:.4g} mm")
