# Cam-driven outlet shoes

Two 0.075 mm stainless foils fit flush into the outlet pads. Each shoe has an 11 × 3.1 mm working face. A reinforced yoke moves them together in the feed direction, leaving the original lips in place at both ends. A fixed frame attaches to perpendicular faces of the lower outlet body.

| One commissioning stroke | Nominal model |
| --- | ---: |
| Horizontal travel | 0.100 mm |
| Shaft speed | 45 rad/s |
| Surface speed | 0 to 60 mm/s in 50 µs |
| Deceleration time | 250 µs |
| Outward stroke including ramps | 1.817 ms |
| Force from both installed leaf springs, start to finish | 4.63–9.56 N |
| Roller radius | 1.00 mm |
| Lower bound on convex radius of roller-center path | 1.31 mm |

The shaft rotates a profiled cam against a spring-loaded roller. Cut each spring from straight 0.20 × 3.00 mm strip, with a 10 mm free span between clamps. Install with 0.25 mm transverse offset. The spring STEP files show this installed shape. An extensible clamped-beam calculation predicts 640 MPa combined peak stress and up to 78.4 N longitudinal reaction at each spring end. The small-deflection stiffness at zero offset is 8.88 N/mm for the pair. The clamp and adhesive must carry the installation loads.

The STEP files use the assembled machine coordinates in millimetres. Fit the two pocketed pads and use `pilot_drilled_lower_body.step` for the two Ø1.25 mm pilots. Tap them M1.6 × 0.35. The pilot depth shown is a modeled cylindrical depth. Allow for the drill point and tap lead when specifying usable thread engagement. `tapped_body_envelope.step` shows the major-diameter clearance representation used for assembly checks.

Run `python -m examples.outlet_shoe` to reconstruct the motion command and roller envelope. Run `python -m unittest benchmarks.test_outlet_shoe` to integrate a complete stroke and compare the finite cam profile to an independently reconstructed roller trajectory. Both commands require NumPy.

The shoe supplies one short horizontal pulse. Normal force comes from the opposed pads. For commissioning, measure platen force against gap on the selected yarn, shaft runout, loaded shoe travel and forward movement at each end of the nip. The journal and roller have 12 µm and 8 µm nominal radial clearance. Loaded spring vibration, bearing seating and pad response affect how closely the assembled mechanism follows the commanded motion. [Spring strip data](https://www.alleima.com/en/technical-center/material-datasheets/strip-steel/alleima-12r11/)

## Accumulator travel

The downstream draw can use yarn stored around a moving pulley. In the supplied 92-node geometry, raising the pulley from 162.900 to 190.000 mm releases 52.515 mm of donor material if each edge retains its initial strain. Run `python -m examples.accumulator_storage` to reproduce the finite-travel calculation. The unit test also checks the exact two-to-one ratio for ideal parallel spans. This example quantifies available storage. How much yarn reaches the hook depends on contact, grip and the timing of outlet release. [Registered centerline and material marks](accumulator.json) · [Storage benchmark](../../benchmarks/test_accumulator_storage.py)

## Following two material marks at the outlet

Run `python -m examples.marked_span` in the project root with Python 3.10+.
The [sample coordinates](marked_span.json) follow two material marks through
a 4 µs interval of a simulated closed-pad startup. Each computation starts
from the same moving state. The two marks are 0.693460582 mm apart in the
relaxed yarn. Their distance in space changes as the yarn moves under load.

For current separation ℓ and material spacing L, the discrete rod model uses
ε = (ℓ − L)/L, signed axial force F = EA ε and stored energy U = EA L ε²/2.
EA = 2 N is the assumed axial rigidity. Positive values of F denote tension.
The 512-step trajectory goes from +0.221839 N to −0.078115 N, crossing zero
between the 29.75 and 30.25 µs samples. Over the nine sample times, the
largest difference from the 256-step calculation is 0.52333 µN.

This is the internal axial force in one element. The shoes carry the resultant
of distributed contact loads. A negative value describes centerline shortening
in the elastic model. A physical yarn can also buckle or rearrange its fibers.
[Replay tests](../../benchmarks/test_marked_span.py) check coordinate invariance,
energy, sign and the effect of time refinement.
