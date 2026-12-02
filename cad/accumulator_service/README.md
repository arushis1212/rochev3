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
