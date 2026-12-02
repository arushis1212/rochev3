# Receiver entry under load

Four spherical crowns and two flat lands grip a 0.600 mm yarn at a marked section. The hook and pivoting jaw share one CAD coordinate frame. This benchmark asks whether the contacts can deliver a prescribed force and moment to the yarn at 14 successive saved poses. Open the two solids together to inspect the entry geometry. [Hook STEP](landing_hook.step) · [Jaw STEP](landing_jaw.step)

From the repository root, run the NumPy example. CadQuery adds a direct check of every contact point and normal against its trimmed STEP face.

```sh
python -m examples.registered_entry
python -m examples.registered_entry --cad
```

Each pose includes six yarn vertices, an independently specified section load and 51 site forces. The program rotates the specified force and moment into the receiver frame, sums the 51 forces and takes their moments about the marked yarn. It also checks how those forces load the two endpoints of each yarn edge and takes the moving jaw’s torque about its own pivot. The target force magnitude ranges from 6.6604 to 6.8240 mN. The jaw torque is 5.805735 mN·mm in every pose.

The contact model uses a 1 N/mm indentation stiffness per crown, static friction coefficient 0.22 and flat-land line-load limit of 0.35 N/mm. The force and moment tolerances are 1 µN and 1 µN·mm. These are calculations at the supplied poses. [Dimensions and assumptions](fixture.json) · [Replay code](../../../examples/registered_entry.py)

[Contact data](contacts.npz) uses millimetres and newtons. `s_mm` indexes the same physical yarn by material length. The mark lies at 1073 mm. The columns of `section_to_world` and `receiver_to_world` give the two frames’ axes in world coordinates. `source_force_N` and `source_moment_Nmm` are specified in the section frame about the mark. `point_mm`, `normal` and `site_force_N` use the receiver frame. `site_offsets` selects each pose’s block of contacts. Body 0 is the hook and body 1 is the jaw.
