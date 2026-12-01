# Two-axis yarn outlet

The lower foil advances the yarn horizontally. A separate overhead cam raises the upper foil and its pad while the lower foil stays at its original height. A vertical key couples the horizontal motion of both foils. This lets the outlet vary its grip as a downstream jaw takes the yarn. A spring-loaded bridge carries the upper pad and keeps its roller seated against the lift cam.

| Nominal input or dimension | Value |
| --- | ---: |
| Horizontally driven stroke | 0.100 mm |
| Closed gap | 0.500 mm |
| First vertical rise | 0.250 mm in 2.00 ms |
| Second vertical rise | 0.750 mm in 15.0 ms |
| Fully open gap | 1.500 mm |
| Cam angular speed | 45 rad/s |
| Cam follower roller radius | 1.25 mm |
| Lift guide diameter / bore | 2.48 / 2.50 mm |

The upper pad, posts, follower, and floating carriage translate vertically. Replace the two removable outlet shims with this guided assembly. Keep the existing horizontal drive cam and use the relieved outlet pads supplied here. The working land extends between machine X112.1 and X123.9 mm. A machined window at each edge gives exiting yarn room to recover its section. The spring envelope STEP files define the occupied space for spring selection. Source the coils to the wire, coil diameter, turn count, and length in the dimension file. All STEP parts use assembled machine coordinates. [Horizontal drive and spring installation](../outlet_shoe/README.md) · [Dimensions](dimensions.json)

The commanded motion uses a quintic rise with zero velocity and acceleration at each end. At nominal dimensions the lower bound on convex pitch radius is 1.370 mm and the pressure angle stays below 17.04°. A rigid-body calculation gives a 3.470 g moving assembly and 1.252 N peak inertia on the first rise. Assembly play, loaded foil deflection and yarn compression determine actual jaw opening and transmitted tension. Measure platen load and delivery at both ends of the outlet when commissioning.

Run `python -m unittest benchmarks.test_outlet_lift` with NumPy to reproduce the stroke, acceleration and finite-roller checks. [Motion model](../../examples/outlet_lift.py)
