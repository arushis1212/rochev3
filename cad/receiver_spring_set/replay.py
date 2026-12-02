"""Reconstruct the contact torque range and re-solve the full-node terminal equilibrium."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.optimize import linprog


HERE = Path(__file__).resolve().parent
OPTIONS = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}


def contact_columns(site, vertices, config):
    """Each column is the response to a unit outward normal with admissible shear."""
    i, t = site["edge"], site["t"]
    point = np.asarray(site["point_mm"])
    n = np.asarray(site["normal"])
    span = vertices[i + 1] - vertices[i]
    u = span / np.linalg.norm(span)
    tangent = u - n * (n @ u)
    tangent /= np.linalg.norm(tangent)
    phase = 2 * np.pi * np.arange(config["ray_count"]) / config["ray_count"]
    force = n + config["static_friction"] * (
        np.cos(phase[:, None]) * tangent + np.sin(phase[:, None]) * np.cross(n, tangent)
    )
    surface_moment = np.cross(point - vertices[i] - t * span, force)
    couple = np.cross(surface_moment, span) / (span @ span)
    load = np.zeros((len(force), len(vertices), 3))
    load[:, i] = (1 - t) * force - couple
    load[:, i + 1] = t * force + couple
    twist = np.zeros((len(force), len(vertices) - 1))
    twist[:, i] = surface_moment @ u
    moment = np.cross(point - config["mark_receiver_mm"], force)
    pivot = np.cross(point - config["pivot_receiver_mm"], force)[:, 2]
    if site["body"] != "jaw":
        pivot[:] = 0
    return np.column_stack((load.reshape(len(force), -1), twist, moment, pivot)).T


def entry_window(station, config):
    sites = station["contacts"]
    vertices = np.asarray(station["vertices_mm"])
    fields = np.hstack([contact_columns(site, vertices, config) for site in sites])
    ray_count = config["ray_count"]
    site_incidence = np.repeat(np.eye(len(sites)), ray_count, axis=1)
    crown = np.array([s["crown_load_N"] is not None for s in sites])
    if sum(crown) != 4:
        raise ValueError("Expected four calibrated crown contacts")
    crown_forces = [s["crown_load_N"] for s in sites if s["crown_load_N"] is not None]
    cap = [*site_incidence[~crown]]
    bounds = [config["line_pressure_N_per_mm"] * s["land_length_mm"] for s in sites if s["land_length_mm"] is not None]
    for body in ("hook", "jaw"):
        cap.append(np.repeat([s["body"] == body for s in sites], ray_count))
        bounds.append(config["per_body_normal_N"])
    load = fields[:-1]
    pivot = fields[-1]
    matrix = sparse.csr_matrix(np.vstack((cap, load, -load)))
    windows = []
    for target in station["demand"].values():
        b = np.asarray(target)
        eps = config["entry_numeric_tolerance"]
        upper = np.r_[bounds, b + eps, -b + eps]
        solutions = []
        for sign in (1, -1):
            sol = linprog(sign * pivot, A_ub=matrix, b_ub=upper, A_eq=site_incidence[crown],
                          b_eq=crown_forces, bounds=(0, None), options=OPTIONS)
            if not sol.success:
                raise ValueError(f"Unresolved incoming force at station {station['station']}")
            solutions.append(float(sign * sol.fun))
        windows.append(solutions)
    return max(w[0] for w in windows), min(w[1] for w in windows)


def terminal_residual(config):
    with np.load(HERE / "terminal.npz", allow_pickle=False) as z:
        def matrix(name):
            return sparse.csr_matrix((z[name + "_data"], z[name + "_indices"], z[name + "_indptr"]),
                                     shape=tuple(z[name + "_shape"]))
        eq = matrix("A_eq")
        ub = matrix("A_ub")
        rhs = z["b_eq"]
        if not np.isclose(rhs[-5] / 1000, config["spring"]["spring_torque_Nmm"], rtol=0, atol=1e-12):
            raise ValueError("Incorrect terminal spring setting")
        if not np.array_equal(z["rest"], np.diff(z["s"])):
            raise ValueError("Terminal yarn material inventory changed")
        n = 3 * (len(z["s"]) - 2)
        solution = linprog(z["objective"], A_eq=eq, b_eq=rhs, A_ub=ub, b_ub=z["b_ub"],
                           bounds=(0, None), options=OPTIONS)
        if not solution.success:
            raise ValueError(solution.message)
        # Upper inequalities 0..n-1 are +F-e <= demand, followed by their opposites.
        force_error = (ub[:n, :-1] @ solution.x[:-1] - z["b_ub"][:n]) / 1000
        if np.max(np.abs(eq @ solution.x - rhs)) > 1e-7 or np.max(ub @ solution.x - z["b_ub"]) > 1e-7:
            raise ValueError("Contact load or torque constraint exceeded")
        return float(np.max(np.abs(force_error)))


def verify_faces(states):
    import cadquery as cq
    surfaces = {}
    for body in ("hook", "jaw"):
        shape = cq.importers.importStep(str(HERE / (body + ".step"))).val()
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise ValueError(f"Invalid solid {body}")
        for kind in ("SPHERE", "PLANE"):
            surfaces[body, kind] = [face for face in shape.Faces() if face.geomType() == kind]
    peak = 0.0
    for state in states:
        for site in state["contacts"]:
            p = cq.Vector(*site["point_mm"])
            vertex = cq.Vertex.makeVertex(*p.toTuple())
            kind = "SPHERE" if site["crown_load_N"] is not None else "PLANE"
            candidates = [(vertex.distance(face), face) for face in surfaces[site["body"], kind]]
            valid = [(gap, face) for gap, face in candidates if gap < 1e-7]
            if not valid or min(np.linalg.norm(np.asarray(f.normalAt(p).toTuple()) - site["normal"])
                                for _, f in valid) > 1e-6:
                raise ValueError("Contact point or normal differs from its native STEP face")
            peak = max(peak, min(g for g, _ in valid))
    return peak


def verify(cad=False):
    cfg = json.loads((HERE / "design.json").read_text())
    for name, digest in cfg["sha256"].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input {name}")
    states = json.loads((HERE / "entry.json").read_text())
    if [s["station"] for s in states] != list(range(50, 71)):
        raise ValueError("Missing entry state")
    windows = [entry_window(s, cfg) for s in states]
    common = [max(w[0] for w in windows), min(w[1] for w in windows)]
    if not np.allclose(common, cfg["common_torque_Nmm"], atol=5e-9, rtol=0):
        raise ValueError("Entry torque interval differs")
    if not common[0] < cfg["spring"]["spring_torque_Nmm"] < common[1]:
        raise ValueError("Installed torque outside common interval")
    peak = terminal_residual(cfg)
    if not peak < cfg["force_limit_N"] or abs(peak - cfg["terminal_residual_N"]) > 1e-9:
        raise ValueError("Terminal force result differs")
    face_distance = verify_faces(states) if cad else None
    return common, peak, face_distance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cad", action="store_true", help="Inspect contact surfaces in both STEP solids with CadQuery")
    interval, residual, distance = verify(cad=parser.parse_args().cad)
    print(f"Common torque across 21 incoming states: {interval[0]:.9f}–{interval[1]:.9f} N mm")
    print(f"Peak terminal nodal force residual: {residual * 1e6:.6f} µN")
    if distance is not None:
        print(f"Largest entry contact distance to its trimmed native face: {distance:.6g} mm")
