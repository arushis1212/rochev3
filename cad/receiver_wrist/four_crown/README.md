# Four-crown receiver calibration fixture

Four spherical contact crowns locate a 0.600 mm yarn in the receiver. Two sit on the fixed hook. Two sit on opposing 35° flanks of the jaw. Three crowns have a 0.120 mm radius. The upper moving crown uses a 0.037 mm radius at the same contact apex. In the registered yarn pose that profile gives the adjacent free strand 0.00307 mm of clearance. The STEP solids share the receiver coordinate frame. [Hook](hook.step) · [Jaw](jaw.step)

The fixture tests whether the faces can supply a prescribed force and bending moment at a marked yarn section. Its load model assumes 1 N/mm normal stiffness per face and a friction coefficient of 0.22. The four modeled indentation depths are 3.938, 0.779, 15.959 and 19.316 µm. The corresponding pressure centers sit at +0.190, +0.150, +0.087 and −0.164 mm along the yarn. Those quantities are inputs for a coupon measurement.

Run `python -m examples.receiver_crown_load` from the repository root to recover the four normal loads and the 0.005805735 N·mm jaw torque. The example checks compression, friction and all six components of force and moment. Its scope is a single load case with prescribed contact locations. [Calibration data](calibration.json) · [Replay code](../../../examples/receiver_crown_load.py)
