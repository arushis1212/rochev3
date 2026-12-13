# Yarn contact with the knockover plate

As a yarn segment presses against the flat face of the knockover plate, its contact length changes. This example follows two adjacent segments and computes the normal force on their shared node. The finite CAD model provides a separate force prediction at each sampled pose.

The input is the signed gap between the yarn surface and the plate at each node. Negative values mean compression. Along each straight segment, the gap varies linearly. The model uses a linear normal stiffness of 1000 N/mm² per unit rest length. Integrating the pressure over the compressed part of each segment with the linear nodal weights gives the shared-node force. At 4.25 and 6.25 µs the modeled forces toward negative Y are approximately 4.932376 and 3.673635 mN. These are simulation operating points. The contact law assumes a planar interior face and requires the loaded region to remain within its finite boundaries.

Run `python3 replay.py` from this directory to compare the integrated force with the saved native CAD values. The script uses only the Python standard library. [Operating points](operating_points.json)

## Contact at the rear stripper

Three yarn segments press against the same straight metal edge. The compressed portion of each segment changes as the yarn moves. The simulation recomputes the two points where the centerline lies one yarn radius from the edge and integrates pressure along the interval between them. The contact normal rotates along that interval.

Run `python3 stripper.py` from this directory to compare the two nodal force vectors on each segment at nine saved poses. The moving-interval calculation uses 12 quadrature points. An independent calculation uses 20 points and the installed CAD solid. Their largest difference is 3.758 × 10⁻¹³ N across the 27 comparisons. This measures numerical agreement for the modeled contact law. [Recorded contact forces](stripper.json)
