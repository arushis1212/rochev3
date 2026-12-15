# F2-A · Two-pin loop gauge

**First experiment** — Can a marked crochet loop stay on two smooth pins while the pins spread, and can you withdraw the hook without losing the loop?

This camera-free bench tool isolates one mechanical question. It reproduces the transverse directions, top heights and relative positions of the two nominal pilot pins. You bring the loop to the pins by hand. The full machine would insert the pins along their axes, release the two old loops and meter the yarn. The gauge has no axial drive, jaw, feeder or tension control. A successful trial establishes feasibility for the particular specimen and measured setup only.

## Print and gather

| Quantity | Item | Detail |
| ---: | --- | --- |
| 1 | [Base STL](base.stl) | 76 × 48 mm footprint. Put the broad, flat side on the bed. |
| 2 | [Identical slide STL](slide.stl) | About 30.5 × 8 × 8 mm. Put the flat side down with the raised thumb pad up. |
| 2 | Smooth 0.70 mm diameter metal pins | Straight, with polished hemispherical ends of nominal radius 0.35 mm. With flat ends flush at the bottom, lengths including the round end are 10.150 and 10.475 mm. Inspect for burrs. Use blunt stock. |
| 2 | Removable shim stacks | Measure near 0.308 and 0.964 mm. Feeler leaves or smooth sheet offcuts work for setup. |
| 1 each | Hand pin vise, fitting drill or reamer, calipers or micrometer | Check the instrument's accuracy. Record actual dimensions. |
| As needed | Yarn, matching hand hook, marker, adhesive suitable for the pin and plastic | Start with one identified thread lot. The model assumes 0.60 mm yarn diameter. |

Print only the STLs, in mm at 100%. Use available PLA for a first fitting. Try a 0.4 mm nozzle, 0.2 mm layers, four walls, five top and bottom layers, and 30% infill. No supports are designed in. Inspect the slicer preview for enclosed or missing pilot centers. Both slides use the same file. Total solid-model volume is 14.61 cm³ for all three prints. The assembly STEP files include metal shafts and finished bores and are for CAD inspection.

## Fit the slides

1. Orient the flat base with one lane pointing right and the other toward the lower left. The right lane is **1**. The diagonal lane is **2**. Keep the rails and underside flat. Remove first-layer lips. Insert the two slides from above, narrow ends pointing toward each other. They must sit flat and move independently. The open lanes have 0.20 mm nominal clearance per side. Use light downward finger pressure during travel.
2. Remove the slides. Support each on a sacrificial block and finish the nominal 0.60 mm pilot square to the base using a hand pin vise. Fit the measured pin diameter. If the pilot is closed, locate its center 1.50 mm from the narrow end, midway across the 3 mm tip. Reject a loose, tilted or cracked fit. Keep all metal ends blunt and smooth. Have the shop prepare the small rounded ends if needed.
3. Install the shorter pin in slide 1, the longer in slide 2. Set top heights above the main slide face to **4.150 mm** and **4.475 mm** respectively. The thumb pads are higher and are not the reference. Secure the pins in the bores, let the bond cure, and keep the undersides flush. Recheck the heights and that the pins stay fixed. Use this fixture only with light hand-guided yarn.
4. Put both slides back in the lanes. At the outer ends, insert the 0.308 mm shim behind slide 1 and the 0.964 mm shim behind slide 2. Push each slide outward gently until its flat end contacts its shim against the end wall. Hold the shims clear of the yarn. Removing a shim allows its slide to reach its hard stop. Keep the pins upright and press on the thumb pads.
5. Check the outside span of the pins at a common height on the straight sections. Rotate the measuring direction to find the largest outside span without bending the pins. Repeat each setting three times and record the range. The numbers below are **nominal geometry**, with more digits than an ordinary print can reproduce. The gap changes by about 1.017 mm. If a slide binds, tips, or the pins touch, stop and correct the fit before adding yarn.

| Setting | Pin centers (mm) | Inside gap (mm) | Outside span (mm) |
| --- | ---: | ---: | ---: |
| [Both shims in](entry.step) | 3.986 | 3.286 | 4.686 |
| [First shim out, first slide against wall](first_spread.step) | 4.293 | 3.593 | 4.993 |
| [Both slides against walls](both_spread.step) | 5.003 | 4.303 | 5.703 |

## Run the test

**Start with a loose loop.** With both shims in, put one marked loop over both pins. Mark each leg just outside the contact region, then note the distance from each mark to the nearest pin. Hold the legs in the same direction with only enough tension to remove slack. Remove shim 1, press slide 1 fully to the outer wall, then repeat for slide 2. Observe whether the loop stays over both tips or slips off the short pin. Record each mark's change in position. Close the spread before lifting the loop to reset.

**Then try a real stitch.** Work a short foundation by hand and begin a single crochet until two loops are on the hook. Draw the next yarn-over through both loops. With the new loop still on the hook, lower the loop over both pins at the entry spacing. Let both pins engage before withdrawing the hook. Spread slide 1, then slide 2. Note whether the live loop is still the same loop, whether either side splits or snags, and whether you can retrieve it on the hook and work another stitch. Record all manual corrections. This is a hand-assisted transfer experiment.

Try ten repetitions per setup as an exploratory screen. Change one variable at a time. Keep misses in the record. If the loop falls off, record which tip and which step. If it snags, check the metal finish, slide tilt and free loop length before changing spacing. If the marks move, measure the shift on both sides. Use a new row for each attempt.

## Save measurements

Copy [trials.csv](trials.csv) to a new file. Use unique trial IDs. Use `loop` or `stitch` for mode and `yes` or `no` for each observation. Enter dimensions in mm, including the instrument uncertainty for the outside span and the magnitude of mark shifts. Use the same setup ID only for the same material, hook, measured pin diameters and configuration. If an observation is unavailable, preserve the raw row and collect it before analysis.

Run `python3 analyze.py my_trials.csv`. The report subtracts half the sum of measured pin diameters from each outside span to estimate center distance. For two span measurements with absolute uncertainty U, it bounds the spread change by ±2U for fixed pins. The result distinguishes an observed increase from a change smaller than the measurement uncertainty. The script reports observed outcomes and manual interventions separately. It does not qualify the machine or estimate production reliability.

[Dimensions](dimensions.json) · [Nominal geometry checks](checks.json) · [CadQuery generator](build.py). Regenerate in a scratch copy with Python and CadQuery using `python3 build.py`. The generator checks STEP imports, binary STL edge incidence, mesh volume, deck contact and separation of the moving slides.
