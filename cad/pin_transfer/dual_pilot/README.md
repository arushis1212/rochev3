# Two-pilot loop transfer

Two parallel 0.70 mm diameter steel noses enter a retained yarn bight. The first pin stays fixed. The second advances 1.10 mm along its axis, then moves sideways at 44° to the transverse basis vector. After first contact it moves 0.030 mm farther to place load on the fresh yarn. Both pins carry positive normal load while the receiver still holds the original material mark at 1073 mm.

| Quantity | First pin | Second pin |
| --- | ---: | ---: |
| Normal load in the modeled overlap | 0.139543 mN | 0.145198 mN |
| Yarn material coordinate | 1069.250713 mm | 1077.308201 mm |
| Maximum force residual at the two ends of the contacting yarn element | 0.990000 µN | 0.990000 µN |

The 3.800 mm first shaft extends 0.800 mm behind the original nose. The second shaft has a 3.000 mm straight axis. In the modeled open-receiver pose the pins carry 0.447127 and 1.278734 mN. The first also shares load with the older fabric. The two finite axes cross the bight 0.443500 and 1.548328 mm from their rear ends. At this endpoint all 107 interior yarn nodes are free and the maximum component of force imbalance is 0.306141 µN.

The STEP bodies show both pin noses in their loaded poses. The three translations give nominal clearances to the older stationary fabric of 0.009298, 0.093104 and 0.135421 mm. These values apply to a fixed-boundary fixture with a 0.30 mm yarn radius and the included material centerlines.

Run `python examples/dual_pilot_load.py` from the repository root with NumPy and SciPy installed. The script computes continuous pin-to-fabric distance over each translation. It then reconstructs local force balance from elastic stretching, bending, gravity, older-yarn contact and contact with the two metal surfaces. It checks finite-shaft crossings in the closed and open receiver poses. World coordinates, material coordinates and rest lengths in the data file use millimetres. The numbers describe a simulation.

## Marked yarn during jaw opening

With the second pilot backed off 0.0275 mm, the solver frees the translation and rotation of the section at material coordinate 1073 mm. Fifteen successive angular increments carry the jaw from 0.106400° to 0.150000°. The marked section moves **0.577094 µm** while both pins remain threaded and loaded. At the last pose the first pin carries 150.574448 µN and the second carries 1.382681 µN.

The same example reads `marked_slip.npz` and interpolates the original material label in each saved centerline. It checks the finite shaft intersections, the pin-to-yarn contact distances, the elastic force balance at both ends of each contacting element, and the 0.22 crown-friction bound. The greatest pin-contact node residual across these poses is 0.992245 µN. This benchmark covers the beginning of slip in a simulated fixture with fixed older fabric and two fixed outer yarn endpoints. The model uses 1 N/mm crown normal stiffness and 0.5 N/mm tangential stiffness.
