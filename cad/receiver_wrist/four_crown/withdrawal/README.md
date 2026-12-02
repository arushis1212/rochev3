# Receiver under keeper withdrawal

The two fixed crowns sit at +0.210 and +0.230 mm along the yarn axis. Their modeled normal advances are 3.938 and 0.779 µm. This hook pairs with the 35° moving jaw in the parent folder. The long flat cheek bears against the strand beside the crowns. [Fixed hook STEP](hook.step) · [Moving jaw STEP](../jaw.step)

The calibration file describes one simulated pose after 0.20 mm of keeper travel. It contains the four crown tractions, the moment about the marked yarn and the positive pressure strips on the cheek. Each strip has a contact length in the deformed configuration and a compressive line load in N/mm. Integrating the strips recovers their force on the yarn.

Run `python -m examples.receiver_cheek_pressure` from the repository root with NumPy installed. The script replays the normal loads at 1 N/mm stiffness, the friction test at μ = 0.22, the three force components, the three moment components and the spring torque. It also integrates cheek pressure over the physical contact length. The part and data describe a simulation fixture for a 0.600 mm yarn. [Calibration input](calibration.json) · [Runnable example](../../../../examples/receiver_cheek_pressure.py)
