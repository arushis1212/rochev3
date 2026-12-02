# Registered squeeze receiver

Three polished crowns hold the same cross section of a 0.60 mm nominal yarn while the receiving head moves. Two 0.70 mm radius crowns belong to the fixed hook. A 0.16 mm radius nose turns with the jaw. The reference material coordinate is 1073 mm from the yarn datum. The included trace carries the three forces, three moments, head motion and neighboring-rod stiffness at each position.

| Nominal dimension | Value |
|---|---:|
| Fixed cheek advance toward yarn | 0.019691 mm |
| Floor crown rise | 0.001637 mm |
| Jaw nose advance toward yarn | 0.019523 mm |
| Leading and rear journal diameters | 0.120 mm and 0.180 mm |
| Two locating planes relative to the positive u axis | −65° and +65° |
| Clearance at the third plane | 0.000600 mm |
| Thrust clearance on each side | 0.004 mm |
| Design yarn contact secant per crown | 1.0 N/mm, assumed |

The third plane limits radial play under load reversals. At the nominal journal diameter, in-plane center travel is bounded by 0.000600 mm along u and 0.000280 mm to either side along v. A specimen-specific force–indentation curve sets how far the crowns should advance. The three-land guide requires a matched metal bearing and journal. Ordinary filament printing cannot make this interface directly. The jaws and arbor need a micromachining or replicated-metal process with assembled runout inspection.

The narrow round journal enters from the large-ear side. Slide the jaw into the clevis radially, orient the shaft flat to the socket, and insert the leading journal. Set the jaw timing against the loaded setup fixture before retaining the D-key. Keep retaining compound clear of both journal faces and yarn. The active metal bond area in the calculation is 0.0733 mm². Qualify the keyed assembly at twice the nominal opening torque, 0.0528 N·mm, with no relative rotation. Use the existing 12-turn, 0.0762 mm wire torsion spring and set its installed torque to the value in `dimensions.json`. The assembled closed coil shape comes from the adjacent spring-bias assembly. Its leg set controls the installed torque. [Spring dimensions](../spring_bias/spring_dimensions.json)

Run `python -m examples.sprung_receiver` from the repository root to replay an elastic yarn section with a rotating jaw and a dry bearing. The three-dimensional wrench drives the section. Each pressure comes from signed physical interference, local stiffness and damping. The simulation follows bearing sticking and sliding as separate states and checks the friction reserve at each face. Run `python -m unittest benchmarks.test_sprung_receiver` for nominal, friction, clearance and specimen-sizing checks. NumPy and SciPy are required. The optional `python cad/receiver_wrist/registered_squeeze/build.py` reconstructs the solids from the preceding public STEP models with CadQuery.

Measure normal force and indentation, tangential force and displacement, static friction and repeatability on the selected yarn against each actual crown. Apply the operating axial pretension, humidity and loading history. The `size_curves` function accepts three monotone normal-loading curves and returns crown advances, initial shear forces and a matching installed spring torque. Preserve the specimen’s conditioned loading branch when supplying the trace. A three-face coupon also measures cross-coupling and hysteresis that separate single-face tests miss. For a changed crown height, regenerate the solids and recheck their fit and mass properties.

The model treats each finite patch by its resultant force and uses a local rod-energy tangent. A conditioned entry must establish the initial traction distribution. Transverse stiffness varies with yarn construction and load history. The 1.0 N/mm value is an example for sizing. [Yarn transverse compression experiments](https://journals.sagepub.com/doi/10.1177/15280837231176859) · [Transverse compression model and experiments](https://research.manchester.ac.uk/en/publications/modeling-of-transverse-compression-behavior-of-yarns/)

A separate four-crown calibration fixture resolves a prescribed yarn force and bending moment into four contact tractions using the receiver pivot and an explicit yarn-compression law. [Calibration CAD and load replay](../four_crown/README.md)
