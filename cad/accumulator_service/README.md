# Accumulator service crank

A removable front crank lets a lifting dowel and a straight support pin take the accumulator's weight in sequence. The plate rotates on the existing tower bore. A 2 mm steel dowel sits 5 mm off the axis of an M3 × 35 service pin. At the low handoff both supports touch the underside of the carriage. Turning the crank to its parked angle gives the dowel 5.5 mm clearance. [Service assembly STEP](support_at_park.step) · [Crank plate](crank_plate.step) · [Bushing](bushing.step) · [Dowel](contact_dowel.step)

| Nominal modeled pose | Carriage height | Crank angle | Dowel clearance |
| --- | ---: | ---: | ---: |
| Before pickup | 162.938 mm | 130.361° | 0.200 mm |
| First contact | 163.544 mm | 143.988° | 0 mm |
| Raised service position | 164.184 mm | 159.536° | 0 mm |
| Dowel and straight pin share contact | 160.000 mm | 95.739° | 0 mm |
| Straight pin holds the carriage | 160.000 mm | 0° | 5.500 mm |

The model places the plate 2.45 mm ahead of the carriage and gives the dowel at least 1.49999 mm clearance to nearby frame members during the tested rotation. The extended service pin occupies the carriage path below the 160 mm index. The assembly is a removable service fixture.

Run `python3 -m examples.accumulator_service` to reproduce the five poses. The check compares the circular crank law with the saved solid-to-solid gaps at each angle. [Dimensions](dimensions.json) · [Native pose measurements](poses.json) · [Replay code](../../examples/accumulator_service.py)

## Adjustable draw counterweight

A 3/8 inch diameter C36000 brass insert fits inside the P18 counterweight cup. The low-tension model targets an assembled mass of 11.853 g and a static guide tension of 5.032 mN at a carriage height of 186.948 mm. With an assumed 1 mN drag allowance and ±0.05 g uncertainty in each moving mass, the static calculation gives 3.524 to 6.538 mN over 17 sampled positions. Installed drag and masses are bench inputs.

At the modeled 1.187 g tare, the insert is 17.609 mm long. It leaves 0.238 mm to the cup wall and 1.891 mm to the cord-hole envelope. Weigh the empty moving assembly including attachments and run `python -m examples.accumulator_trim --tare-g 1.187` with that measured value. The calculation uses 8.50 g/cm³ brass density and checks the two native STEP solids. [Trim calculation](../../examples/accumulator_trim.py) · [Nominal insert STEP](p18_nominal_trim.step) · [C36000 material data](https://alloys.copper.org/alloy/C36000)

The open-outlet equilibrium benchmark follows the same marked yarn through G01, the free discharge, three grooves and the brass inlet at one loaded pose. [Replay the 33.268 mN guide-end load](open_discharge/README.md)
