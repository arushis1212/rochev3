# Spring bias for the receiver

The marked strand bears against the original two hook faces as a swinging jaw closes on it. A separate keyed spindle lets the jaw slide into place between the cheeks. The torsion spring biases the spindle in the closing direction. [Receiving hook](replacement_hook.step) · [Swinging jaw](swinging_jaw.step) · [Keyed spindle](keyed_spindle.step) · [Spring at the closed angle](spring_at_closed.step)

Across 12 simulated loaded poses, the admissible closing-torque ranges intersect at **0.005255221 to 0.005371286 N·mm**. This includes the force at each pose and the force needed when the impulse at entry is distributed over the interval. The nominal spring supplies **0.00530 N·mm** at the closed position. Run `python3 -m examples.receiver_torque` to reproduce the intersection. [Torque data](torque_ranges.csv) · [Replay code](../../../examples/receiver_torque.py)

The nominal winding has 12 active coils of 0.0762 mm wire on a 0.57 mm mean diameter. The estimated rate is 0.01573 N·mm/rad. Opening through 75° raises the required input torque to 0.02590 N·mm before bearing friction. The pressure delivered to the strand depends on the manufactured spring, bearing friction and the yarn's compression response. [Winding dimensions](spring_dimensions.json)
