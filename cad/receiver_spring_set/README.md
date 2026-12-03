# Receiver spring setting

A four-crown jaw grips a 0.600 mm yarn while a spring biases the jaw about its spindle. A small relief in the fixed hook clears the outgoing yarn past the jaw. Open the two STEP solids in the same coordinate frame to inspect the assembly. [Fixed hook](hook.step) · [Pivoting jaw](jaw.step)

At a closing torque of **0.0072 N·mm**, the modeled receiver balances every interior yarn node at a terminal pose with two fresh limbs through two retained loops. The peak force component residual is **0.350396 µN** against a **1 µN** limit. Both endpoints of the gripped material interval retain their incoming positions to numerical precision. The terminal fixture holds the neck, guide and retained swatch at fixed positions. [Dimensions and loads](design.json)

## Reproduce the calculation

From the repository root, run the benchmark with NumPy and SciPy. Add `--cad` with CadQuery installed to check the contact positions and outward normals on the trimmed STEP faces.

```sh
python cad/receiver_spring_set/replay.py
python cad/receiver_spring_set/replay.py --cad
```

The entry calculation solves for the smallest and largest admissible spring torque at 21 successive incoming yarn states and two section loads per state. Four crown contacts carry calibrated normal loads. Each flat contact accepts up to 0.35 N/mm of normal load along its active length. The model uses a static friction coefficient of 0.22 and 48 directions per friction cone. Forces act at their actual surface points, including the moment arm from the centerline. The admissible intervals intersect over **0.003881950–0.011320995 N·mm**. [Entry coordinates, contact patches and section demands](entry.json)

The terminal calculation solves the finite-contact linear program again on a 129-node elastic rod. It checks the largest force defect on all 127 interior nodes, material twist on contacted edges, the moving jaw’s pivot torque and nonnegative reactions. The archive contains world coordinates in millimetres, material labels and rest lengths in millimetres, the equilibrium and inequality matrices in CSR form, their right-hand sides and the minimax objective. The solver uses millinewtons and millinewton-millimetres internally. [Terminal assembly](terminal.npz) · [Replay code](replay.py)

## Spring setting

The existing 12-turn spring uses 0.0762 mm round wire and a 0.570 mm mean closed coil diameter. Its calculated rate is 0.0157336 N·mm/rad. The proposed installed torque corresponds to a **5.077°** increase in free leg angle relative to the 0.005805735 N·mm setting. A 0.7342 g mass at a horizontal 1.000 mm lever provides the nominal calibration torque in standard gravity. At 75° of opening, the calculated torque is 0.027795 N·mm and the corrected wire bending stress is 711 MPa. The corresponding twice-opening joint proof target is 0.055590 N·mm. [Spring and joint calculations](design.json)

The G06 equilibrium example follows the yarn from the registered jaw, through the exit insert and into the G01 tube. It calculates the downstream support force with 124 yarn nodes free to move. [Yarn equilibrium through G06](../guide_transfer/g06_equilibrium/README.md)
