# Registered reload pilots

Two steel shafts of radius 0.35 mm enter a bight that is held by the spring-loaded receiver. Their straight lengths are 3.8 and 3.0 mm. The working strand retains its recorded material coordinates on both sides of the 1073 mm mark. Both old apertures and both remote yarn ends are held in this fixture. The spring supplies 0.0072 N mm at closure.

Run `python replay.py` in this directory with NumPy, SciPy and the repository’s Python modules. The example reconstructs the loaded strand’s axial, bending and gravitational forces, checks the finite shafts against the yarn tube and the bight, then solves for the lowest and highest admissible load on each shaft. The component force tolerance is 1 µN.

The archive contains yarn and shaft geometry, undeformed segment lengths, two continuation nodes at each yarn boundary, the registered receiver frame and assembled contact matrices. The columns transmit nonnegative loads from steel, the adjacent fabric and 48-direction Coulomb approximations at the four receiver crowns and finite-width bearing strips. The equality rows enforce material twist, hinge torque and calibrated radial crown loads. The inequality rows bound surface pressure and total face load. Distances are in mm and the linear programs use mN.
