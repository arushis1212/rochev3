# Yarn equilibrium through the G06 guide

G06 guides the working yarn from the receiver hook into the longer G01 tube. In this static example, the jaw holds two marks on a 0.60 mm yarn. A total of 124 nodes can move between the jaw and a prescribed section inside G01. Each node settles under elastic stretching, bending, gravity and contact with the hardware or earlier yarn.

Two adjacent marks at **1125.983217 and 1126.504710 mm** illustrate the effect of releasing an internal support. Holding the marks in the reference pose requires a resultant of **34.944072 mN**. When released with the surrounding yarn, they move **2.679596 and 2.670621 mm**. The residual resultant there is **0.000280 µN**. Across all 124 moving nodes, the largest Cartesian force residual is **0.671941 µN** against a **1 µN** tolerance.

## Physical boundary conditions

| Location on the yarn | Condition in the example |
|---|---|
| Jaw at 1072.547258 and 1073.068752 mm | Both coordinates are fixed at the registered jaw pose. |
| Working span from 1073.592296 to 1275.619774 mm | The nodes can translate in three dimensions. The guide insert, tube, hook and keeper can supply compressive normal reactions. |
| Old swatch at 867.990354 mm | The held strand receives 0.939320 mN from the moving yarn. |
| Earlier working yarn at 1052.041708 mm | The held strand receives 0.106378 mN from a second yarn contact. |
| Guide end at 1277.703631 and 1279.787487 mm | The downstream coordinates are prescribed. Balancing these two nodes requires **34.598314 mN** from the continuation of the yarn. |

The model uses an axial rigidity of 2 N, a bending rigidity of 0.02 N·mm² and frictionless contact at the listed guide and yarn surfaces. Positions, gravity and surface normals are expressed in the machine's coordinate frame. Material marks measure unstretched distance along the yarn. The example represents one loaded pose.

## Run the calculation

From the repository root, run the example with standard Python.

```sh
python3 -B cad/guide_transfer/g06_equilibrium/replay.py
```

The replay calculates rod forces from the saved material marks and coordinates. At each contact it reconstructs the normal from the nearest steel surface or the earlier yarn centerline, then apportions the reaction to the two adjacent nodes. The output includes the guide-end support vector and the contact loads on the earlier strands. [Operating point](operating_point.json) · [Python replay](replay.py) · [Receiver spring and jaw geometry](../../receiver_spring_set/README.md)
