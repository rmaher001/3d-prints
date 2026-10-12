# Kitchen hub, two-piece version: the frame from ipad_frame.py with its back built in, split into a left and a right
# half that each print lying flat, back down (a one-piece frame only fits the bed standing, and its top lip sagged).
# The halves meet in a straight seam down the middle of the front (x = 0) and overlap in a lap behind it: the left half's
# back layer reaches over the right half to x = LAP, and one M3 x 8 countersunk screw at the top and one at the bottom
# go from the back through that lap into heat-set inserts in the right half. The cable runs hidden inside the port-side
# bottom corner and comes out of a sideways-U notch in the back at the seam, behind the stand. To fit the iPad: plug in, slide a half on from each side.
# Writes frame-2pc-plain.stl and frame-2pc-port.stl (back down, ready for the bed) and frame-2pc-preview.npz.
import os, runpy, numpy as np, trimesh
from shapely.geometry import Point
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, '.2pc-build'); os.makedirs(TMP, exist_ok=True)
cwd = os.getcwd(); os.chdir(TMP)                       # the one-piece script writes its own STLs; keep them out of the way
g = runpy.run_path(os.path.join(HERE, 'ipad_frame.py'))
os.chdir(cwd)
E, box, cyl, mirrored = g['E'], g['box'], g['cyl'], g['mirrored']
T, IPB, IH, CL, B, YB, RIM, env = g['T'], g['IPB'], g['IH'], g['CL'], g['B'], g['YB'], g['RIM'], g['env']
cuts, INS_D, CSX, CSY = g['cuts'], g['INS_D'], g['CSX'], g['CSY']

LAP, ZL, GAP = 16.0, 7.0, 0.1                          # lap reach past the front seam, lap face depth, gap at every seam
SCREWS = [(LAP / 2, IH + CL + B / 2), (LAP / 2, YB - B / 2)]   # middle of the top and bottom borders
# the stand's three screws, all in the plain half's bottom border: the cable runs along the port half's
STAND = [(-80.0, YB - 12.5), (-40.0, YB - 12.5), (-8.0, YB - 12.5)]
INS_L2 = 4.6                                           # insert hole depth from the lap face: 4 mm insert + 0.6, 2.4 mm front skin

# the frame again, without the 8 cover-screw insert holes, and with the back filled in where the cover used to sit
body = trimesh.boolean.union(g['slabs'], engine=E)
back = trimesh.creation.extrude_polygon(env.buffer(-RIM + 0.05, join_style='round'), T - IPB).apply_translation((0, 0, IPB))
body = trimesh.boolean.union([body, back], engine=E)
# the cable corner: instead of the one-piece frame's narrow channels and ramp, one roomy space inside the border, closed
# front and back, from the plug slot down the port-side border and along the bottom border to a sideways-U notch in the
# back at the seam (hidden behind the stand). The notch is open toward the other half, so the cable lies in from the side
# with the halves apart; only the small iPad-end plug travels through the inside, from the notch to the plug slot. The cable and connector lie in it loosely. OUTW of wall to the outside (the back edge's 2 mm round included), 1.5 mm to the pocket's
# button relief, and a 3 mm floor under the front face so the front skin bridges it cleanly when it prints back down.
XI, PLUG, PORT, FL, gy1 = g['XI'], g['PLUG'], g['PORT'], g['FL'], g['gy1']
OUTW, RX0, FLOOR = 5.0, 57.0, 3.0                                 # wall to the outer faces; where the bottom run starts (the stand's cable window)
sbox = g['sbox']
corner = sbox(XI + g['RELIEF'] + 1.5, YB - B + OUTW, XI + B - OUTW, PORT + 7).union(sbox(LAP, YB - B + OUTW, XI + B - OUTW, gy1))
corner = corner.buffer(-4.0, join_style='round').buffer(4.0, join_style='round')   # its outer corner follows the frame's 6 mm one
SKIN = 1.5                                             # the back stays closed over the cable room
rcorner = trimesh.creation.extrude_polygon(corner, T - SKIN - FLOOR).apply_translation((0, 0, FLOOR))
IW = g['IW']
slot = box(XI - 0.01, IW / 2 + PLUG, PORT - 30, PORT + 7, FL + g['IT'] - 7.3, T - SKIN)          # the plug, closed behind too
# where the cable leaves: a sideways U in the port half's back at the seam, just wide enough for the 5 mm cable, open
# toward the other half so the cable lies in from the side; it sits behind the stand
UR, YU = 3.0, (YB - B + OUTW + gy1) / 2                # U radius (6 mm wide), on the bottom run's centre line
NX0, NX1 = LAP, LAP + 6.0 + UR
u2d = sbox(LAP - 1, YU - UR, NX1 - UR, YU + UR).union(Point(NX1 - UR, YU).buffer(UR, 32))
notch = trimesh.creation.extrude_polygon(u2d, SKIN + 1.5).apply_translation((0, 0, T - SKIN - 0.5))
keep = [slot, rcorner, notch] + [cyl(x, y, INS_D / 2, IPB - g['INS_L'], T + 1) for x, y in STAND]   # plug slot, cable corner, stand inserts
for x in CSX:                                          # the cleat bar's M2.6 countersinks, from the pocket side as before
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda r, z: np.c_[x + r * np.cos(a), CSY + r * np.sin(a), np.full(40, z)]
    keep.append(trimesh.convex.convex_hull(np.vstack([ring(2.6, IPB - 1), ring(2.6, IPB), ring(1.45, IPB + 1.15), ring(1.45, T + 1)])))
body = trimesh.boolean.difference([body] + keep, engine=E)

BIG = 400
left_zone = trimesh.boolean.union([box(-BIG, -GAP / 2, -BIG, BIG, -5, T + 5),
                                   box(-GAP / 2, LAP - GAP / 2, -BIG, BIG, ZL + GAP / 2, T + 5)], engine=E)
right_zone = trimesh.boolean.union([box(LAP + GAP / 2, BIG, -BIG, BIG, -5, T + 5),
                                    box(GAP / 2, LAP + GAP / 2, -BIG, BIG, -5, ZL - GAP / 2)], engine=E)
left, right = body.intersection(left_zone, engine=E), body.intersection(right_zone, engine=E)

a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
lcuts, rcuts = [], []
for x, y in SCREWS:
    ring = lambda r, z: np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(40, z)]
    lcuts.append(trimesh.convex.convex_hull(np.vstack([ring(1.7, ZL - 1), ring(1.7, T - 1.5), ring(3.2, T), ring(3.2, T + 1)])))   # M3 DIN 7991
    rcuts.append(cyl(x, y, INS_D / 2, ZL - INS_L2, ZL + 1))
left = trimesh.boolean.difference([left] + lcuts, engine=E)
right = trimesh.boolean.difference([right] + rcuts, engine=E)

ipad = g['ipad']
for n, m in (('plain', left), ('port', right)):
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1, n
    assert m.intersection(ipad, engine=E).volume < 3, n                      # only the rounded pocket corners vs the box iPad
print('halves overlap mm3', round(left.intersection(right, engine=E).volume, 3))
for x, y in SCREWS:                                    # the insert must sit in solid plastic with wall all round
    probe = cyl(x, y, INS_D / 2 + 1.5, ZL - INS_L2 - 1.5, ZL - 0.01)
    lost = probe.volume - probe.intersection(right, engine=E).volume - cyl(x, y, INS_D / 2, ZL - INS_L2, ZL).volume
    print('insert at', (x, round(y, 1)), 'plastic missing round it mm3', round(lost, 2))

flip = trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])        # back down on the bed
for n, m in (('plain', left), ('port', right)):
    p = mirrored(m); p.apply_transform(flip); p.apply_translation(-p.bounds[0]); p.export(f'frame-2pc-{n}.stl')
    fp = p.bounds[1] - p.bounds[0]
    assert fp[0] <= 245 and fp[1] <= 245, (n, fp)
    print(f'frame-2pc-{n}: {fp[0]:.1f} x {fp[1]:.1f} on the bed, {fp[2]:.1f} tall, {p.volume / 1000:.1f} cm3')

# preview data: both halves, the iPad, the plug and cable, the four screws and the cleat bar, all in viewing position
cab = mirrored(trimesh.util.concatenate([g['cable'], g['plug']]))
scr = trimesh.util.concatenate([cyl(x, y, 1.5, T - 8, T) for x, y in SCREWS] + [cyl(x, y, 3.2, T - 0.3, T) for x, y in SCREWS])
ins = trimesh.util.concatenate([cyl(x, y, 2.5, ZL - INS_L2, ZL - INS_L2 + 4) for x, y in SCREWS])
parts = {'left': mirrored(left), 'right': mirrored(right), 'ipad': mirrored(ipad), 'cable': cab,
         'screws': mirrored(scr), 'inserts': mirrored(ins), 'bar': mirrored(g['bar'])}
np.savez_compressed('frame-2pc-preview.npz', **{f'{k}_v': v.vertices.astype(np.float32) for k, v in parts.items()},
                    **{f'{k}_f': v.faces.astype(np.int32) for k, v in parts.items()})
