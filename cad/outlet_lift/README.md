# Two-axis yarn outlet

A pair of steel foils advances the yarn horizontally. An independent overhead cam raises the upper foil and pad as the downstream jaw takes the yarn. The lower jaw stays at Z237.750 mm. A keyed joint carries the horizontal motion into the upper foil while letting it slide vertically. The STEP files use millimetres and assembled machine coordinates.

| Dimension or command | Value |
| --- | ---: |
| Closed gap / full-open gap | 0.500 / 1.500 mm |
| Horizontal foil stroke | 0.100 mm |
| Vertical cam speed in the feeder simulation | 22.5 rad/s |
| First rise / next rise at that speed | 0.250 mm in 4 ms / 0.750 mm in 30 ms |
| Independent horizontal cam speed | 45 rad/s |
| Lift guide shaft / bore diameter | 2.48 / 2.50 mm |
| Overhead roller radius / base pitch radius | 1.25 / 18 mm |

The rise follows a quintic with zero speed and acceleration at its endpoints. Stop the indexed shaft inside the constant-radius dwell to hold the full gap through a long draw. The 45 rad/s vertical profile reference produces the same geometric cam in the numerical example. Its motion times are half the feeder-simulation values. [Motion model](../../examples/outlet_lift.py) · [Dimensions and motion inputs](dimensions.json)

## Assembly

1. Machine the two-gusset frame and drilled rear NS01 rail from aluminium and use the existing-geometry aluminium NS04 lower fixture. The M3 × 18 screws pass upward through the rail into the frame, with 6 mm nominal engagement. Ream the shaft bushings and fit the steel lift shaft and its retained roller cam. [Frame dimensions](frame.json) · [Lower fixture stock](../outlet_shoe/tapped_body_envelope.step)
2. Seat the machined C260 brass inserts on their hard registration shoulders. Keep adhesive inside the 0.080 mm wells. Nominal bonding areas are 31.05 mm² below and 30.15 mm² above. The solid land backs the foil from X112.1 to X123.9 mm. The two pilot guides position the moving upper body. The relieved bonded inserts replace the former central pad screw and nut on each face. [Upper insert](upper_port_pad.step) · [Lower insert](lower_port_pad.step)
3. Assemble the horizontal yoke, its vertical drive pin, the floating upper carriage and both foils. Install the two 0.10 × 0.50 mm keeper strips at 7.178° with 0.140 mm witness deflection. Fit the small horizontal spring over its 1 mm post. It keeps the shoe against one flank of the drive pin. [Preload dimensions](preload.json) · [Horizontal drive](../outlet_shoe/README.md)
4. Install the overhead follower bridge on its two guided posts. Each main coil uses 0.40 mm wire, 3.2 mm mean diameter, seven active turns and 9.5 mm free length. The nominal preloaded length is 6 mm. The installed STEP cylinders show occupied space. The fabrication files provide the free keeper blank, both winding paths and their wire diameters. [Spring stock](spring_stock/BLANKS.json)
5. Set the closed gap under the intended yarn preload. Measure opening and horizontal motion at both foil edges as the shafts index. Use two temporary displacement probes and load fixtures to commission the mechanism. The operating design uses the cam profiles and mechanical datums.

## Engineering checks

The geometric model gives a pressure angle below 17.04° and a minimum convex pitch radius of 1.370 mm. A simulation of the 4 ms command followed the yarn through the first 0.037326 mm of upper-face lift. Over those 80 simulation intervals the modeled upper film and drive pin stayed seated with minimum calculated load margins of 0.817 N and 0.534 N. Minimum clearance from the additional drive hardware to the yarn was 0.1016 mm. A 3.138 g moving-mass budget, steel spring surge and a guide friction coefficient of 0.10 give a lower bound of 1.974 N for follower contact through the prescribed stroke.

The installed-frame elastic model uses a 69 GPa aluminium frame, support rail and lower fixture with bonded joints. On a 65,192-element mesh, a load applied between the cam bearings and the lower pad displaced the bearings by 0.000144 mm/N vertically or 0.00317 mm/N laterally along the loaded direction. Both displacements affect the gap on the rising cam. The simply supported 4 mm steel shaft adds 0.000207 mm/N at the roller station. The prototype therefore needs a loaded gap measurement and a spring-force measurement at operating speed.

Run `python -m unittest benchmarks.test_outlet_lift` from the repository root to reproduce the cam shape and speed checks. The spring model uses the helical-coil rate equation. The mass estimate uses the published C26000 density of 8.53 g/cm³. [Spring calculations](https://us.misumi-ec.com/pdf/tech/mech/p2813.pdf) · [C26000 properties](https://alloys.copper.org/alloy/C26000)
