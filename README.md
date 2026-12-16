# Roche

**Crochet through mechanical registration.**

Roche explores how constrained yarn paths and repeatable tool motions can handle
a deformable material without cameras. The first application is a manually
actuated research prototype for stitch and swatch development.

[Follow two yarn marks through the outlet](cad/outlet_shoe/README.md#following-two-material-marks-at-the-outlet) and reproduce the simulated change from tension to compression with a standard-library Python example.

The receiver’s torsion spring holds the same marked yarn at a closing torque of 0.0072 N·mm. The benchmark checks 71 simulated grip positions and reconstructs the force balance at a four-crossing terminal pose. [Receiver CAD, spring setting and force replay](cad/receiver_spring_set/README.md)

A plate-contact example calculates how much of each yarn segment presses on the knockover plate and replays the resulting load at two simulated positions. [Plate force calculation](cad/guide_transfer/knockover_contact/README.md)

**[Build the two-pin loop gauge](cad/pin_transfer/loop_gauge/README.md)** with one printed base, two identical slides and two smooth 0.70 mm pins. The bench experiment follows a marked loop as the pin centers spread from 3.986 to 5.003 mm. The build folder includes STL files, STEP assemblies and a trial sheet.

[Check pin insertion clearance](cad/pin_transfer/registered_pilots/README.md#pin-approach-through-a-held-swatch) with a standalone Python calculation for a rounded steel pin approaching a held loop.

Two steel pins share the load of a single yarn bight as the receiver opens. The fixture includes both pin solids, the marked yarn geometry, and a reproducible force calculation for the closed and open poses. [Pin-transfer CAD and benchmark](cad/pin_transfer/dual_pilot/README.md) · [Force bounds on both pins with the original yarn mark held](cad/pin_transfer/registered_pilots/README.md)

A distributed-contact calculation follows six millimetres of yarn in the brass inlet under load from the three-pulley feeder. It computes the grip stiffness, friction and registered displacement at the modeled operating point. [Inlet geometry and force replay](cad/accumulator_service/inlet_grip/README.md)

A three-land spindle register locates the spring-loaded jaw. A replay of 51 simulated load states checks bearing play, yarn compression and resistance to slip. The example includes the assumed contact stiffness and a procedure for measuring it on the intended yarn. [CAD and dimensions](cad/receiver_wrist/registered_squeeze) · [Contact model](examples/sprung_receiver.py)

The open-eye clearance example follows the same strand through three consecutive simulated movements. It checks every yarn segment against the withdrawing hook, open gate and hinge pin. The smallest certified clearance in those three movements is 0.00369 mm. [Runnable example](examples/open_eye_sweep.py) · [STEP assembly and material trajectories](cad/receiver_wrist/open_eye)

[![CAD views of the complete Roche machine and its stitch station, with the hook in orange, support bed in gold, and transfer mechanism in teal](docs/images/assembly.png)](cad/machine/generated/machine.step)

*Both views use the same assembly pose. The detail shows how the closable hook (orange) sits beside the paired supports (gold) and transfer mechanism (teal).*

In a simulation starting with the yarn captured, the hook pulls 11.95 mm of additional yarn through a foundation loop while retaining the prior loop. A 0.48 mm guide withdrawal exposes the captured fold. The guide then returns to park in four movements, including a 0.793 mm hook backoff that gives the working yarn room to clear the foundation. The parked gap measures 0.368 mm. [Reproduce the first draw](docs/CLOSED_HOOK_RETURN.md#following-two-yarn-marks-through-the-foundation) · [Replay the parking sequence](docs/CLOSED_HOOK_RETURN.md#parking-the-guide)

The original steel hook supports a moving 0.600 mm yarn element at its edge. A runnable benchmark reconstructs the approach, calculates the normal impulse from the two yarn-node masses, and checks the complete contact trajectory against the hook STEP. Run `python -m examples.hook_edge_impact` with the CAD environment. [Impact calculation](examples/hook_edge_impact.py) · [Source hook](cad/side_entry/S1-aux-hook.step)

A spring-loaded cam and a 0.8 mm steel pushrod brake the receiver fork. The subassembly includes the generated cam flank, both guide rails and a benchmark that starts the modeled fork at 181 mm/s. A separate indexed latch holds the receiver under load and moves out of the yarn path for cast-off. [Fork brake and simulation](cad/fork_brake/README.md) · [Indexed latch and native interface tests](cad/indexed_latch/README.md)

An overhead cam opens the outlet vertically while a keyed carriage continues the horizontal feed. The two-axis model includes the spring-loaded roller, both outlet pads, and the stroke calculation. [Outlet lift and motion benchmark](cad/outlet_lift/README.md)

Two flush outlet shoes move under a profiled cam while the fixed lips guide the yarn. The example reconstructs one driven stroke and its roller path from the dimensions used to generate the CAD. [Outlet shoe and drive](cad/outlet_shoe/README.md)

A removable front crank picks up the accumulator carriage and transfers its weight to a straight service pin. [See the crank CAD and replay its five poses](cad/accumulator_service/README.md)

A split-spindle spring mechanism biases the original two-wall hook through twelve loaded receiver poses. [Spring CAD and closing-torque benchmark](cad/receiver_wrist/spring_bias/README.md)

A receiving hook with a 0.50 mm side relief keeps a flat bearing face for the yarn. Its three-site grip benchmark balances force and moment at 372 simulated jaw positions. [Hook CAD, tolerances and load replay](cad/receiver_wrist/hook_relief/README.md)

A seven-leg jaw trajectory passes through both measured loop openings in sequence. The example includes the loop centerlines, the receiver and station STEP files, and a test that replays the clearance against 752 components. [Replay the two-aperture path](docs/CASTOFF.md#aiming-the-receiver-through-both-held-loops)

A four-crown receiver holds a marked yarn during 0.20 mm of keeper withdrawal in a simulated load case. Its bench fixture includes the revised hook, moving jaw and finite cheek pressure distribution. [Download the parts and replay the forces](cad/receiver_wrist/four_crown/withdrawal/README.md)

A second receiver geometry registers the same marked yarn at 14 positions on a moving-feeder trajectory. The benchmark reconstructs the applied load from the modeled contact forces and positions and checks the native STEP surfaces. [Replay the registered-entry jaw](cad/receiver_wrist/registered_entry/README.md)

A tilted receiver can reach both parked yarn loops in the nominal model. Its two fingers enter on parallel paths, and a crossbolt closes the opening around a strand from each loop. At a stationary 2.060672 mm gate opening, the model resolves 3.227 mN of normal load on the receiving needle. A transient replay lets both yarn spans move, finds their first mutual contact, and reconstructs the load on the needle over 132 time steps. [Reproduce the receiver geometry](docs/TWO_LOOP_RECEIVER.md)

The downloadable **D26-T17-S3-indexed-candidate** machine assembly contains **692 installed native solids**.
It combines a closable hook, four paired-support stations, an indexed transfer
module, a gravity feeder, two retained service nips and a hanging fabric clamp.
Printed structural parts work with machined metal yarn-contact tools and
purchased fasteners and bearings.

- [Complete assembly STEP](cad/machine/generated/machine.step)
- [Individual manufacturing profiles](manufacturing/current/cad)
- [Parts register](docs/manufacturing_parts.csv)
- [Machine inputs](spec/current_machine.json)
- [Spring-mounted yarn retainer and STEP files](docs/YARN_RETAINER.md)
- [Sliding crochet gate, hook and individual STEP files](docs/CAPTURE_GATE.md)
- [257-member registered hook station, single STEP and installation instructions](cad/registered_station/README.md)
- [Shim-defined spring sockets, printable test coupon and metal cutting drawings](cad/shim_sockets/README.md)
- [Hook, stripper and spring mounting dimensions](docs/P5_MOUNTING.md)
- [Replay the marked yarn leaving the original eye](docs/CASTOFF.md#replaying-release-from-the-original-eye)
- [Engineering and mechanics](docs/ENGINEERING.md)
- [Elastic interface benchmarks](docs/ELASTIC_INTERFACES.md)
- [Convex search methods and benchmarks](docs/CONVEX_SEARCH.md)
- [Bounded quadratic solvers and analytical tests](docs/BOUNDED_QUADRATIC.md)
- [Yarn length through a retracting guide](docs/GUIDE_TRAVEL.md)
- [43-member feeder jaw, steel spring spacer and cured root geometry](cad/spring_shoe_joint/README.md)
- [Rear-inserted stock-tube stop for the feeder](cad/feeder_cartridge/README.md)
- [Formed feeder retainer and dimensional check](cad/feeder_ball_retainer/README.md)
- [Feeder, spring-carrier and forming-gate calculations](docs/YARN_HANDOFF_FIXTURES.md)
- [Printable spring carriers and three-axis inspection probe](cad/spring_carriers/BUILD.md)
- [Barrel stop, inspection gauge and assembled transfer head](cad/barrel_stop/README.md)
- [Sprung cloth clamp assemblies for two yarn diameters](cad/sprung_clamp/README.md)
- [A spring shoe for the fabric clamp](docs/PASSIVE_JAW.md)
- [A gravity-loaded carrier supported by yarn](docs/GRAVITY_CARRIER.md)
- [Yarn weight and force balance](docs/YARN_WEIGHT.md)
- [Continuous yarn self-clearance on an analytical coil](docs/YARN_CLEARANCE.md)
- [When the working yarn reaches the forming face](docs/FORMING_FACE.md)
- [Contact integration and analytical refinement](docs/CONTACT_INTEGRATION.md)
- [Yarn pressure on the machined knockover plate](docs/KNOCKOVER_PRESSURE.md)
- [Force at all four ends of a finite yarn contact](docs/FINITE_SEGMENTS.md)
- [A single yarn segment bearing on two pins](docs/TWO_BEARING_SEGMENT.md)
- [Passing a folded strand through a ring](docs/BIGHT_PASSAGE.md)
- [Measuring two-direction yarn compliance](docs/SECTION_CALIBRATION.md)
- [A deformable yarn section against two supports](docs/TWO_CONTACT_SECTION.md)
- [Unilateral contact and friction benchmarks](docs/UNILATERAL_CONTACT.md)
- [Newton contact solver and analytical tests](docs/SEMISMOOTH_CONTACT.md)
- [Piloted service driver and screw CAD](docs/PILOTED_DRIVER.md)
- [Hex-drive fit and tolerance benchmark](docs/HEX_DRIVE_FIT.md)
- [Sizing a retaining screw near moving yarn](docs/RETAINING_SCREW.md)
- [Washer bearing area near a plate edge](docs/WASHER_SUPPORT.md)
- [Guide motion between indexed wheel positions](docs/INDEXED_GUIDE.md)
- [Pressure and shear under a mounted bracket](docs/PLANAR_JOINT.md)
- [Guide bracket mounting ring and STEP model](docs/BRACKET_RING.md)
- [Load transfer between indexed carriage stops](docs/INDEXED_LOAD_TRANSFER.md)
- [Passive work and stored energy along a command](docs/PASSIVE_WORK.md)
- [Seven-turn spool payout between yarn marks](docs/SPOOL_PAYOUT.md)
- [Research references](docs/REFERENCES.md)

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r cad/r5m2/requirements.lock.txt
.venv/bin/python -m cad.r5m2.build
.venv/bin/python -m cad.transfer.build
.venv/bin/python -m cad.machine.assembly
.venv/bin/python examples/feeder.py
.venv/bin/python examples/rod_energy.py
.venv/bin/python -m unittest discover -s tests -v
```

The code regenerates native CAD and executes mechanics examples. Numerical
examples declare their benchmark material properties; component measurements
and physical stitch trials establish application performance.

Follow a marked yarn point through a moving held loop at two time resolutions. [Receiver simulation and replay](docs/TWO_LOOP_RECEIVER.md#a-material-point-crossing-a-moving-held-loop)

Created by [arushis1212](https://github.com/arushis1212).
