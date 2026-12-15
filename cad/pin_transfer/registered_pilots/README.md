# Registered reload pilots

Two steel shafts of radius 0.35 mm enter a bight that is held by the spring-loaded receiver. Their straight lengths are 3.8 and 3.0 mm. The working strand retains its recorded material coordinates on both sides of the 1073 mm mark. Both old apertures and both remote yarn ends are held in this fixture. The spring supplies 0.0072 N mm at closure.

Run `python replay.py` in this directory with NumPy, SciPy and the repository’s Python modules. The example reconstructs the loaded strand’s axial, bending and gravitational forces, checks the finite shafts against the yarn tube and the bight, then solves for the lowest and highest admissible load on each shaft. The component force tolerance is 1 µN.

The archive contains yarn and shaft geometry, undeformed segment lengths, two continuation nodes at each yarn boundary, the registered receiver frame and assembled contact matrices. The columns transmit nonnegative loads from steel, the adjacent fabric and 48-direction Coulomb approximations at the four receiver crowns and finite-width bearing strips. The equality rows enforce material twist, hinge torque and calibrated radial crown loads. The inequality rows bound surface pressure and total face load. Distances are in mm and the linear programs use mN.

## Coordinated opening with both pins loaded

The modeled jaw opens from 0.172° to 0.174° while the first pin advances 0.000175 mm and the second pin stays at its registered position. The marked yarn edge remains between the crowns. Surrounding yarn moves up to 0.000426 mm. A 48-direction contact calculation gives positive reaction intervals of 1.292–2.072 µN and 14.327–15.046 µN on the two shafts. The largest component of force imbalance is 0.8784 µN. This result describes two neighboring fixture poses with a 0.0095 N·mm spring preload. Accuracy of the physical pin drive at this scale is a bench measurement. [Operating point](opening_step.json)

## Pin approach through a held swatch

A 0.100 mm transverse backstep sets the supply-side pin on its insertion line. The pin then travels along its own axis. For this motion the union of the rounded shaft positions is a single capsule. The minimum surface clearance is the distance from its centerline segment to the nearest yarn segment, less the pin and yarn radii of 0.35 and 0.30 mm.

Run `python3 axial.py` in this directory. The program checks both endpoints of each segment against the opposite segment and the interior closest pair. It finds **0.068844127 mm** of clearance at edge 660. The result agrees with the CAD sweep to within 0.00000001 mm. The [geometry sample](axial.json) includes 17 nearby edges. A bounding-box test on the full 1,146-edge chart placed the other 1,129 at least 0.532767 mm away after accounting for both radii.

This is a nominal axial approach with the yarn held still. The transverse move into bearing and the loaded jaw opening use separate calculations.
