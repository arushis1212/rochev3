# Holding six millimetres of yarn in a brass inlet

Two opposed brass faces hold a marked six-millimetre length of yarn while the weighted three-pulley feeder supplies a draw. The native inlet has a 0.50 mm closed gap and a 0.60 mm nominal yarn diameter. The camera-free register allows 0.05 mm of material motion.

The example uses a distributed elastic yarn model. At the reference operating point, flat faces carry −73.15 mN in the machine X direction. The two square lips push outward with +9.78 mN. The resulting inlet reaction holds the same material while the 0.1260 N HIGH carriage balances on its pulley. The largest registered displacement is **0.04533 mm**. [Operating-point data](operating_point.json)

Run these offline checks from this directory with Python 3.

```sh
python3 -B nip_span.py
python3 -B check_equilibrium.py
python3 -B face_split.py
```

The first calculation gives the one-dimensional minimum grip stiffness with material moving past the pad edge. At a 63.392 mN planar pull, a 2 N axial yarn stiffness and 0.05 mm allowable motion, the two flat faces need a combined shear stiffness of **0.857 N/mm²** under this reduced model. This value is per millimetre of registered yarn per millimetre of relative displacement. [Input values](input.json)

The second calculation independently reconstructs three-dimensional rod forces, bending, weight, distributed face compression and shear, finite lip contact, and all active pulley normals. The model operating point uses **1.4 N/mm²** combined tangential stiffness and **4 N/mm²** compression stiffness per face. Each face carries about **1.19 N**. The required static coefficient depends on how the faces share shear. It is **0.1531** when the two tractions are proportional to normal pressure, **0.1569** for equal tangential stiffness and **0.3137** to cover every nonnegative share at this operating point. The third calculator checks the two faces separately. The outlet position is prescribed. Actual yarn compression, pre-slip tangential stiffness, friction and creep are specimen properties that can be measured on the installed pads.
