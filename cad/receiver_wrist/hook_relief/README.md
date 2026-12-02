# Receiving hook with side relief

A 0.50 mm circular scallop gives the yarn space beside the flat gripping cheek. The 0.60 mm nominal yarn sits between that cheek and a pivoting nose. Two contact sites on the cheek, spaced 0.050 mm apart, and one on the nose can support force without rotating the captured yarn. [Hook STEP](receiver_hook.step) · [Dimensions and setup limits](dimensions.json)

| Toleranced feature | Lower bound |
| --- | ---: |
| Metal below the cut | 0.245 mm |
| Cutter clearance to the gripping cheek | 0.035 mm |
| Axial overlap of the two cuts | 0.1344 mm |
| Clearance from yarn to the relieved side across 85 modeled motion intervals | 0.02050 mm |

The last measurement covers the gripped yarn and both adjoining edges out to 2 mm of material in each direction. It includes cutter radius and setup-position tolerances. The yarn has a circular nominal cross section in this calculation. Cut dimensions refer to the detachable hook in its local coordinate system. A 0.90 mm approach from each face fits within the 1.50 mm cutting length of the 0.50 mm MHRH230 tool. [Manufacturer's tool table](https://www.ns-tool.com/en/products/detail/181)

## Replay the grip loads

Run `python3 -m examples.hook_relief` from the repository root. The example checks 372 chronological load cases with a friction coefficient of 0.24. It independently adds the three contact forces and their moments, checks compressive contact and checks the original preload and the 0.08 N limit per jaw face. Force and torque use newtons and newton-millimetres. The cases are simulated working loads. [Load data](grip_loads.csv) · [Replay code](../../../examples/hook_relief.py)
