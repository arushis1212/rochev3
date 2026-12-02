"""Size the P18 brass insert from a weighed tare and check nominal STEP fit."""
import argparse
from math import pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIAMETER_MM = 9.525
DENSITY_G_MM3 = 0.0085
TARGET_G = 11.852563174743251
NOMINAL_TARE_G = 1.187219683470168


def cut_length(tare_g):
    grams_per_mm = pi * (DIAMETER_MM / 2) ** 2 * DENSITY_G_MM3
    length = (TARGET_G - tare_g) / grams_per_mm
    if not (tare_g >= 0 and 0 < length < 19.5):
        raise ValueError("The required length must fit below the cross-hole envelope")
    return length


def verify_nominal():
    import cadquery as cq

    cup = cq.importers.importStep(str(ROOT / "cad/r5m2/generated/P18_weight_cup.step")).val()
    slug = cq.importers.importStep(str(ROOT / "cad/accumulator_service/p18_nominal_trim.step")).val()
    pin = cq.Solid.makeCylinder(1, 20, cq.Vector(0, -10, 10), cq.Vector(0, 1, 0))
    bore, = [f for f in cup.Faces() if f.geomType() == "CYLINDER"
             and abs(f.BoundingBox().xlen - 10) < 1e-6 and f.BoundingBox().zlen > 20]
    if abs(slug.BoundingBox().zlen - cut_length(NOMINAL_TARE_G)) > 1e-6:
        raise ValueError("Nominal STEP length disagrees with the trim calculation")
    if abs(slug.Volume() * DENSITY_G_MM3 + NOMINAL_TARE_G - TARGET_G) > 1e-6:
        raise ValueError("Nominal STEP volume disagrees with the specified mass")
    if cup.intersect(slug).Volume() > 1e-8 or abs(bore.distance(slug) - 0.2375) > 1e-6 or pin.distance(slug) < 1.89:
        raise ValueError("Nominal STEP fit does not satisfy the cup and pin clearances")
    return bore.distance(slug), pin.distance(slug)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tare-g", type=float, default=NOMINAL_TARE_G)
    args = parser.parse_args()
    print(f"Cut length for supplied tare: {cut_length(args.tare_g):.4f} mm")
    radial, pin = verify_nominal()
    print(f"Nominal STEP sidewall / cord-hole clearance: {radial:.4f} / {pin:.4f} mm")
