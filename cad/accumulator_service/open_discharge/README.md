# Open-outlet yarn equilibrium

With its outlet cam parked 1.00 mm open, the HIGH accumulator can exchange yarn between the guide and three pulley grooves. This static example starts at the upstream end of a modeled section of G01, follows the yarn through the open discharge and ends inside the closed brass inlet. The guide-end boundary supplies **33.268 mN**. The original outlet mark is free to move and lies **1.372 mm** from its former position. The peak displacement inside the 6 mm inlet grip is **0.04522 mm**.

Run from the repository root with standard Python.

```sh
python3 -B cad/accumulator_service/open_discharge/replay.py
```

The replay calculates axial and bending forces, yarn weight, three pulley reactions, carriage weight and pressure in both inlet faces and their square lips. It reconstructs each additional compressive reaction from its saved closest point on the actual steel surface and applies it to both nodes on the contacting yarn edge. Native sites include G01, the P11 fairlead, the sliding yoke and the upper carriage. The yoke and guide surfaces use frictionless normal contact in this example. The grip uses 1.4 N/mm² tangential stiffness for the two faces together and 4 N/mm² normal stiffness per face. These are material assumptions for a bench test.

The complete geometry survey considered 797 solids and 209,775 eligible pairs of nonadjacent yarn segments. The replay uses the surveyed contact witnesses. It tests free yarn and carriage force balance against **1 µN**. The imposed section force identifies the load that the upstream yarn must supply in this pose. [Material coordinates and native contact sites](operating_point.json) · [Python replay](replay.py) · [Inlet material model](../inlet_grip/README.md)
