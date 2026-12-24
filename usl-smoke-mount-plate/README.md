# USL-Smoke mounting plate

A ceiling plate for a UniFi USL-Smoke (⌀120 × 48.5 mm), replacing a wired
Nest Protect 2nd Gen that sat on a single-gang PVC box. The USL-Smoke runs on
batteries, so the box's 120 V wires are capped with wire nuts and stay in the
box, and this plate closes it. The plate covers the Nest's 134 × 134 mm
footprint and screws to the ceiling through its four corners, into solid
drywall about 22 mm clear of the box (the drywall round a box cut-out is often
ragged, and under the alarm there is nothing else to screw into). Printed caps
press in over the screw heads, flush with the face, so no screw shows. The box's
own screw ears are not used. The USL-Smoke's mount plate screws to four M3 heat-set inserts.

![plate](preview-plate.png)

| Feature | Size (mm) | Why |
|---|---|---|
| outline | 134 × 134, R25 corners | Nest Protect 2nd Gen footprint (Google: 13.4 × 13.4 cm); hides its outline |
| thickness | 7 | 1.5 pocket + 4.7 insert hole + 0.8 plastic behind it |
| front edge | 1.5 × 45° chamfer | prints cleanly on the bed; a round would droop |
| back pocket | 64 × 100 × 1.5 | lets the plate sit flat if the box rim sticks out past the drywall |
| M3 inserts | ⌀4.4 × 4.7 deep, on a 50 mm square | Bambu M3 × 5 × 4 inserts; 50 mm read off the USL drill template |
| ceiling screws | 4 × ⌀3.4, 90° countersink ⌀6.5, at ±52 / ±52 | the M3 wood screws and anchors from the USL box, one per corner; hole edge ≥ 20 mm from the box whichever way it is turned |
| screw caps | recess ⌀8.5 × 2.6 over each countersink; cap ⌀8.2 × 2 with 6 crush ribs to ⌀8.5 (the printed recess runs undersize; +0.2 printed too big), tapered at the back end | press in flush over the screw heads; the 0.6 mm left behind the cap clears a head left a little proud; pry out with a knife tip to remove |

**Screw length for the USL mount plate:** the M3 screws must be no longer than
the USL plate's thickness at its screw holes + 4.5 mm. The long M3 machine
screws in the USL box are for ceiling tiles and are too long. Check on the
test ring first.

## Files

| File | Purpose |
|---|---|
| `create_plate.py` | Generator: every dimension is a named constant at the top |
| `test_create_plate.py` | Fit, cover, insert, screw and printability invariants |
| `usl-smoke-mount-plate.stl` | The plate, in print orientation (front face down) |
| `usl-smoke-screw-caps.stl` | The four screw caps, in print orientation (front face down) |
| `preview-plate.png` | To-scale view from the room side, with the box and alarm outlined |
| *test ring* | `create_plate.py` also writes `usl-smoke-insert-test-ring.stl`: the insert pattern alone, 64 × 64 × 5.5. Not kept in the repo; regenerate it |

```bash
../tools/venv/bin/python create_plate.py
../tools/venv/bin/python -m pytest test_create_plate.py -q
```

## Printing

1. **Test ring first.** Set 4 inserts, then screw the USL mount plate onto it
   with the screws you mean to use. The holes must line up, and no screw tip may
   come through the back of the ring.
2. **The plate and caps:** white PLA Tough+, front face down on the textured
   PEI plate, 0.20 mm layers, 4 walls, 15% infill, no supports. Give the caps
   a 5 mm outer brim: without one, two of four came loose and went to
   spaghetti. A caps-only reprint takes a few minutes.

## Installing

1. Turn off the breaker, take the Nest off, cap each wire with a wire nut, and
   fold the wires into the box.
2. Centre the plate on the box, mark the 4 corner holes, set the 4 anchors
   from the USL box, and screw the plate up with its 4 M3 wood screws.
3. Press a cap into each corner recess.
4. Screw the USL mount plate to the inserts and twist the alarm on.
