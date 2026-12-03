"""Calculate yarn forces between the receiver jaw and guide tube in standard Python."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "accumulator_service" / "inlet_grip"))
from check_equilibrium import add, at, norm, rod_load, sub, times


def material_forces(nodes, model):
    labels = [row[0] for row in nodes]
    xyz = [row[1:] for row in nodes]
    if any(b <= a for a, b in zip(labels, labels[1:])):
        raise ValueError("Yarn marks must increase along the material.")
    weight = model["linear_density_g_per_m"] * model["gravity_m_per_s2"] / 1e6
    return rod_load(xyz, labels, model["axial_rigidity_N"], model["bending_rigidity_Nmm2"], weight)


def calculate(model):
    nodes = model["nodes"]
    forces = material_forces(nodes, model)
    held_strands = []
    for contact in model["contacts"]:
        i = contact["edge"]
        t = contact["edge_fraction"]
        load = contact["normal_load_N"]
        if not 0 <= t <= 1 or load < 0:
            raise ValueError("A contact needs a point on the edge and a compressive load.")
        point = at(nodes[i][1:], nodes[i + 1][1:], t)
        spacing = model["radius_mm"]
        if contact["part"] == "earlier yarn":
            first, last = contact["opposed_edge"]
            u = contact["opposed_fraction"]
            if not 0 <= u <= 1:
                raise ValueError("Invalid earlier-yarn contact position.")
            other = at(first[1:], last[1:], u)
            mark = first[0] + u * (last[0] - first[0])
            spacing *= 2
        else:
            other = contact["steel_surface_xyz_mm"]
        direction = sub(point, other)
        distance = norm(direction)
        if abs(distance - spacing) > model["contact_tolerance_mm"]:
            raise ValueError(f"Contact witness outside tolerance on {contact['part']}.")
        reaction = times(direction, load / distance)
        forces[i] = add(forces[i], times(reaction, 1 - t))
        forces[i + 1] = add(forces[i + 1], times(reaction, t))
        if contact["part"] == "earlier yarn":
            held_strands.append((mark, times(reaction, -1)))

    first, last = model["mobile_nodes_inclusive"]
    nfree = last - first + 1
    peak = max(abs(value) for f in forces[first:last + 1] for value in f)
    released = model["released_nodes"]
    original = model["initial_seam_nodes"]
    before = material_forces(original, model)
    marks = [r[0] for r in original]
    old_ids = [marks.index(nodes[i][0]) for i in released]
    seam_force_before = norm(add(*(before[i] for i in old_ids)))
    seam_force_after = norm(add(*(forces[i] for i in released)))
    movement = [norm(sub(nodes[i][1:], original[j][1:])) for i, j in zip(released, old_ids)]
    end_force = add(*(forces[i] for i in model["guide_end_nodes"]))
    if nfree != 124 or max(peak, seam_force_after) > model["force_tolerance_N"]:
        raise ValueError("The released material exceeds the force tolerance.")
    return nfree, peak, seam_force_before, seam_force_after, movement, end_force, held_strands


def main():
    model = json.loads((HERE / "operating_point.json").read_text())
    count, peak, before, after, motion, end, partners = calculate(model)
    print(f"The largest force component on {count} free nodes is {1e6 * peak:.6f} µN.")
    print(f"The material-cut resultant is {1000 * before:.6f} mN when held and {1e6 * after:.6f} µN after release.")
    print(f"The two marks move {motion[0]:.6f} and {motion[1]:.6f} mm.")
    print(f"The required guide-end support on the yarn is {[round(-1000 * x, 6) for x in end]} mN "
          f"(magnitude {1000 * norm(end):.6f} mN)")
    for mark, force in partners:
        print(f"The model loads held material at {mark:.6f} mm by {1000 * norm(force):.6f} mN")


if __name__ == "__main__":
    main()
