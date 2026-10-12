# Kitchen hub: the one-piece iPad 6 frame, sized for the SUNGUY L plug (sticks out 14.5 mm, 7 mm thick, by caliper).
# Equal 19.9 mm border round the iPad on all four sides. The screen lip is a 45 deg chamfer facing the viewer (1.5 mm in
# from the opening at the front face, 3 mm over the glass where the iPad bears on it), its front edge rounded 1 mm and
# its edge on the glass left sharp; at 45 deg it prints without supports when the frame stands on its long edge.
# The iPad is held by a 2.5 mm contact band at the front of the pocket wall; behind that the wall steps back 1.2 mm
# all round so no side button is ever pressed, wherever it sits. The plug sits in a slot at the port, its cable runs
# in a groove down the port side and along the bottom to the base. M3 heat-set inserts take M3x6 countersunk screws through the cover.
# Writes frame.stl (frame coordinates, front face at z=0), frame-standing.stl (stood on its bottom edge, turned 45 deg:
# it does not fit the 256 mm bed flat), cover-standing.stl, and the cover in two halves for the smooth plate.
import numpy as np, trimesh
from shapely.geometry import box as sbox
E = 'manifold'
# Modelled with the port at +x and the front face at z=0, which seen from the front is the LEFT. Every export goes
# through mirrored() so that, seen from the front, the port, plug slot, cable channel and exit are at the lower RIGHT.
def mirrored(m):
    m = m.copy(); m.apply_transform(trimesh.transformations.reflection_matrix([0, 0, 0], [1, 0, 0])); return m
IW, IH, IT = 240.0, 169.5, 7.6                     # iPad 6: Apple's 240 x 169.5 confirmed by caliper (2026-10-10);
DCL = 0.2                                          # thickness 7.6 by caliper (hard to read, Apple says 7.5), plus DCL
PZ = 3.5                                           # Lightning port centre from the front glass (caliper), centred on the edge
CL, B = 0.5, 19.4                                  # clearance round the iPad, border: >= 3 mm of wall round the plug slot, even at the front round
LIPC, FL = 1.5, 1.5                                # lip overlap where the iPad bears on it, lip thickness
T = FL + IT + DCL + 2.5                            # 11.8 deep: lip + iPad + depth clearance + 2.5 mm back cover
IPB = FL + IT + DCL                                # where the cover sits: the iPad's back face plus the clearance
RC, RF, RB, RIM = 6.0, 4.0, 2.0, 3.0               # outer corner radius, front and back edge rounds, rim the cover sits in
BAND, RELIEF = 2.5, 1.2                            # contact band behind the lip, button relief behind it
PLUG = 14.5 + 1.3                                  # slot depth from the iPad's edge: SUNGUY sticks out 14.5 (caliper) + room
XI, YB = IW / 2 + CL, -CL                          # pocket faces: port side, bottom
PORT = IH / 2
xb = 72.0                                          # where the cable leaves the frame for the base

def rounded(p, r): return p.buffer(-r, join_style='round').buffer(r, join_style='round')
def box(x0, x1, y0, y1, z0, z1): return trimesh.creation.box((x1-x0, y1-y0, z1-z0)).apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
def cyl(x, y, r, z0, z1): return trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=32).apply_translation((x, y, (z0 + z1) / 2))

env = rounded(sbox(-XI - B, YB - B, XI + B, IH + CL + B), RC)
pocket = rounded(sbox(-XI, YB, XI, IH + CL), 1.0)
RL = 1.0                                           # round where the front face turns into the lip's chamfer
def window(z):                                     # 45 deg chamfer facing the viewer: inset LIPC at the front face, LIPC + FL on the
    i = LIPC + z                                   # glass, the edge on the glass left sharp so it seals; the front edge rounded RL
    if z < RL * (1 - np.sqrt(0.5)):                # inside the round: arc tangent to the front face and to the chamfer
        i = LIPC - RL * (np.sqrt(2) - 1) + np.sqrt(RL**2 - (z - RL)**2)
    return rounded(sbox(-IW/2 + i, i, IW/2 - i, IH - i), 8.0)
def off(z):                                        # rounded front and back outer edges
    if z < RF: return RF - np.sqrt(max(RF**2 - (RF - z)**2, 0))
    if z > T - RB: return RB - np.sqrt(max(RB**2 - (z - (T - RB))**2, 0))
    return 0.0
def section(z):
    outer = env.buffer(-off(z), join_style='round')
    if z < FL: return outer.difference(window(z))
    if z < FL + BAND: return outer.difference(pocket)
    return outer.difference(pocket.buffer(RELIEF, join_style='round'))
zs = sorted(set(np.r_[np.linspace(0, 0.3, 7), np.linspace(0, FL, 16), np.linspace(0, RF, 33), np.linspace(T - RB, T, 13), [FL + BAND, T]].round(4)))
slabs = []
for z0, z1 in zip(zs, zs[1:]):
    p = section((z0 + z1) / 2)
    for g in getattr(p, 'geoms', [p]):
        m = trimesh.creation.extrude_polygon(g, z1 - z0 + 0.002); m.apply_translation((0, 0, z0 - 0.001)); slabs.append(m)
frame = trimesh.boolean.union(slabs, engine=E)

step = trimesh.creation.extrude_polygon(env.buffer(-RIM, join_style='round'), T + 1 - IPB).apply_translation((0, 0, IPB))
gx0, gx1 = IW / 2 + 7.0, IW / 2 + PLUG             # side groove, under where the cable leaves the elbow
gy0, gy1 = YB - RELIEF - 1.5 - 6.0, YB - RELIEF - 1.5   # bottom groove, 1.5 mm wall behind the relief (5 mm cable fits, tested)
RAMP = 12.0                                        # ramp up to the back exit so a stiff cable is not kinked there
CR = 2.5                                           # the cable is 5 mm thick (caliper)
pilots = [(x, IH + CL + 8) for x in (-90, 0, 90)] + [(x, YB - 8) for x in (-90, 0)] + \
         [(-XI - 8, PORT + s) for s in (-30, 30)] + [(XI + 8, PORT + 30)]
cuts = [step,
        box(XI - 0.01, IW / 2 + PLUG, PORT - 30, PORT + 7, FL + IT - 7.3, T + 1),   # plug slot (floor 0.3 in front of the plug body)
        box(gx0, gx1, gy0, PORT - 29.9, FL, T + 1),                            # groove down the port side
        box(xb - 3, gx1, gy0, gy1, FL, T + 1),                                 # round the corner, along the bottom
        trimesh.convex.convex_hull(np.array([[x, y, z] for y in (gy0, gy1) for x, z in
            ((xb - 3 + 0.01, FL), (xb - 3 + 0.01, T + 1), (xb - 3 - RAMP, T + 1))]))]   # ramp: the cable rises to the exit
# M3 x 5 x 4 heat-set inserts (Bambu kit) for the cover's 8 screws and the stand's 3; hole size from the practice block
INS_D, INS_L = 4.4, 5.5                            # insert hole diameter (practice block winner), depth (insert 4 + 1.5)
STAND = [(-60.0, YB - 12.5), (-15.0, YB - 12.5), (40.0, YB - 12.5)]   # stand screws: bottom border, below the cable groove
cuts += [cyl(x, y, INS_D / 2, IPB - INS_L, T + 1) for x, y in pilots + STAND]
frame = trimesh.boolean.difference([frame] + cuts, engine=E)

ipad = box(-IW/2, IW/2, 0, IH, FL, FL + IT)
wall = XI + B - (IW / 2 + PLUG)
print('watertight', frame.is_watertight, '| overlaps iPad mm3', round(frame.intersection(ipad, engine=E).volume, 3),
      '| size', np.round(frame.bounds[1] - frame.bounds[0], 1), '| wall behind plug mm', round(wall, 2),
      '| visible border mm', XI + B - (IW / 2 - LIPC - FL), '| volume cm3', round(frame.volume / 1000, 1))
mirrored(frame).export('frame.stl')

st = mirrored(frame)                                # stand it on its bottom edge, front facing -y, turned 45 deg on the bed
st.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
st.apply_transform(trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1]))
st.apply_translation(-st.bounds[0])
print('standing footprint x height', np.round(st.bounds[1] - st.bounds[0], 1))
st.export('frame-standing.stl')

# ---- back cover: fills the step behind the iPad, 0.15 mm clearance, square edges so it meets the frame's rim in a hairline (a rounded edge read as a gap). A recess over the plug,
# a lay-in notch at the bottom edge where the cable turns back into the base, countersunk holes over the 8 pilots.
CCL = 0.15
cpoly = env.buffer(-RIM - CCL, join_style='round')
cover = trimesh.creation.extrude_polygon(cpoly, T - IPB).apply_translation((0, 0, IPB))
kr = (T + 1 - FL) / RAMP                           # ramp slope; the cable's centre rides CR above the floor, measured square to it
def on_ramp(x): return FL + (xb - 3 - x) * kr + (CR + 0.15) * np.sqrt(1 + kr**2)
x_in = xb - 3 - (IPB - on_ramp(xb - 3)) / kr       # cable centre reaches the cover's inner face
x_out = xb - 3 - (T - on_ramp(xb - 3)) / kr        # and its outer face
hw = CR * np.sqrt(1 + kr**2) / kr                  # half the cable's footprint across the sloped crossing
nx0, nx1 = x_out - hw - 0.5, x_in + hw + 0.5       # the notch: where the cable passes through the cover, 0.5 play
ccuts = [box(IW / 2 - 2, IW / 2 + PLUG + 0.3, PORT - 30, PORT + 7, IPB - 1, IPB + 1.5),           # room for the elbow
         box(nx0, nx1, YB - B - 1, gy1 + 0.5, IPB - 1, T + 1)]                                      # cable notch, open at the bottom
for x, y in pilots:
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda r, z: np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(40, z)]
    ccuts.append(trimesh.convex.convex_hull(np.vstack([ring(1.7, IPB - 1), ring(1.7, T - 1.5), ring(3.2, T), ring(3.2, T + 1)])))  # M3 DIN 7991: 3.4 hole, 90 deg countersink to 6.4
ccuts += [cyl(x, y, 1.7, IPB - 1, T + 1) for x, y in STAND]                    # the stand's M3 screws pass through
# cleat bar (a separate part) held to the cover by 4 M2.6 x 8 flat-head self-tappers driven from the cover's inner face
CY0, CY1, CD, CX = 36.0, 50.0, 7.0, 78.0          # bar bottom/top (frame y), depth (an M2.6x8 ends 1.5 mm short of its back), half width
CSX, CSY = (-65.0, -25.0, 25.0, 65.0), (CY0 + CD + CY1) / 2
for x in CSX:
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda r, z: np.c_[x + r * np.cos(a), CSY + r * np.sin(a), np.full(40, z)]
    ccuts.append(trimesh.convex.convex_hull(np.vstack([ring(2.6, IPB - 1), ring(2.6, IPB), ring(1.45, IPB + 1.15), ring(1.45, T + 1)])))
bar = trimesh.convex.convex_hull(np.array([[x, y, z] for x in (-CX, CX) for y, z in
          ((CY0 + CD, T), (CY1, T), (CY1, T + CD), (CY0, T + CD))]))   # underside sloping 45 deg down toward the back
bar = trimesh.boolean.difference([bar] + [cyl(x, CSY, 1.1, T - 0.1, T + CD - 1.0) for x in CSX], engine=E)   # 2.2 pilots, 1 mm short of the bar's back
cover = trimesh.boolean.difference([cover] + ccuts, engine=E)
print('cable notch x', round(nx0, 1), 'to', round(nx1, 1), '=', round(nx1 - nx0, 1), 'mm')
print('cover watertight', cover.is_watertight, '| overlaps frame mm3', round(cover.intersection(frame, engine=E).volume, 3),
      '| size', np.round(cover.bounds[1] - cover.bounds[0], 1))
cs_ = mirrored(cover)                               # 267 x 196 does not fit the 256 bed flat: stand it like the frame
cs_.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
cs_.apply_transform(trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1]))
cs_.apply_translation(-cs_.bounds[0]); cs_.export('cover-standing.stl')
print('cover standing footprint x height', np.round(cs_.bounds[1] - cs_.bounds[0], 1))

# ---- assembly preview: frame face down, cover lifted 40 mm off its back, the plug and the cable to the base
zc, ym = FL + IT - 7.3 + CR + 0.1, (gy0 + gy1) / 2   # the cable just above the plug slot's floor
cable_pts = [(IW / 2 + 11, PORT, zc), (IW / 2 + 11, PORT - 28, zc), ((gx0 + gx1) / 2, ym + 4, zc), ((gx0 + gx1) / 2 - 4, ym, zc),
             (xb + 1, ym, zc), (xb - 4, ym, on_ramp(xb - 4)), (xb - 3 - RAMP + 2, ym, on_ramp(xb - 3 - RAMP + 2)),
             (xb - 3 - RAMP - 2, YB - B - 40, T + 8)]
ball = trimesh.creation.icosphere(subdivisions=2, radius=CR)
cable = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([ball.vertices + a, ball.vertices + b])) for a, b in zip(cable_pts, cable_pts[1:])])
plug = trimesh.util.concatenate([box(IW / 2 - 6.7, IW / 2, PORT - 3.85, PORT + 3.85, FL + PZ - 0.65, FL + PZ + 0.65), box(IW / 2, IW / 2 + 14.5, PORT - 5, PORT + 5, FL + IT - 7.0, FL + IT),
                                 box(IW / 2 + 8, IW / 2 + 14, PORT - 22, PORT - 5, FL + IT - 5.75, FL + IT - 1.25)])
lifted = cover.copy(); lifted.apply_translation((0, 0, 40))
for name, m in [('asm-frame', frame), ('asm-cover', lifted), ('asm-ipad', ipad), ('asm-cable', trimesh.util.concatenate([cable, plug]))]:
    mirrored(m).export(name + '.stl')

# ---- back cover for the smooth plate: 274 x 203 does not fit the 256 bed flat, so it splits in two just beside the
# centre screws (x = -6): near enough the middle to read as centred, and the seam clears the centre countersinks by
# 2.8 mm. Each half screws straight to the one-piece frame (4 screws each), so the seam carries no load.
# Both halves print FACE-UP, visible back face on top, and get ironed: a plate-side face came out with unfused lines.
XC = -6.0
for x, y in pilots: assert abs(x - XC) > 4, 'cover split crosses a screw hole'
x0_, x1_ = cover.bounds[0][0] - 1, cover.bounds[1][0] + 1
y0_, y1_ = cover.bounds[0][1] - 1, cover.bounds[1][1] + 1
halves = {'cover-plain-half': cover.intersection(box(x0_, XC - 0.1, y0_, y1_, -1, T + 1), engine=E),
          'cover-port-half': cover.intersection(box(XC + 0.1, x1_, y0_, y1_, -1, T + 1), engine=E)}
for n, m in halves.items():
    held = [p for p in pilots if (p[0] < XC) == (n == 'cover-plain-half')]
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1 and len(held) == 4, (n, len(held))
    m = mirrored(m)                                # face-up: the visible back face on top, ironed
    m.apply_translation(-m.bounds[0]); m.export(n + '.stl')
    fp = m.bounds[1] - m.bounds[0]
    assert fp[0] <= 245 and fp[1] <= 245, (n, fp)
    print(f'{n}: {fp[0]:.1f} x {fp[1]:.1f} on the bed, {fp[2]:.1f} thick, {len(held)} screws')

# ---- cleat bar: prints with the face that sits on the cover down; its 45 deg underside is a self-supporting slope
for x in CSX: assert abs(x - XC) > 6, 'bar screw too near the cover split'
assert bar.is_watertight
cb = mirrored(bar); cb.apply_translation(-cb.bounds[0]); cb.export('cleat-bar.stl')
print('cleat bar', np.round(cb.bounds[1], 1), round(cb.volume / 1000, 1), 'cm3')

# ---- fit-test pair, flat on the smooth plate: the connector half of the frame (seen from the back: the whole left side
# with both corners, top and bottom out just past the middle) and the matching half of the back cover with the cable
# notch. Lay in the iPad, plug and cable, screw the cover on (4 screws), and check
# the route from the plug to the back exit before the 10-hour frame.
def c_region(x_bot, y_bot, x_side, x_top, y_top):
    return trimesh.boolean.union([box(x_bot, 200, -200, y_bot, -5, T + 5), box(x_side, 200, -200, 400, -5, T + 5),
                                  box(x_top, 200, y_top, 400, -5, T + 5)], engine=E)
fc = frame.intersection(c_region(-6.0, 20.0, 105.0, -6.0, 150.0), engine=E)
cc = cover.intersection(c_region(-6.0, 15.0, 100.0, -6.0, 155.0), engine=E)
held = [p for p in pilots if (p[0] > -6 and p[1] < 15) or p[0] > 100 or (p[0] > -6 and p[1] > 155)]
assert len(held) == 4, held                        # bottom (0), side (port, upper), top (0 and 90) screws
for n, m, back in (('fit-test-frame', fc, False), ('fit-test-cover', cc, True)):
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1, n
    m = mirrored(m)
    # covers print face-up (visible back face on top, ironed in the slicer)
    m.apply_translation(-m.bounds[0]); m.export(n + '.stl')
    fp = m.bounds[1] - m.bounds[0]
    assert fp[0] <= 245 and fp[1] <= 245, (n, fp)
    print(f'{n}: {fp[0]:.1f} x {fp[1]:.1f} on the bed, {fp[2]:.1f} tall, {m.volume / 1000:.1f} cm3')
print('screws holding the test cover:', held)

# ---- corner fit-test pair: the connector-side bottom corner of the frame (plug slot, side and bottom channels, the ramp
# to the exit) up to just past the connector-side screw, and the same corner of the back cover with the cable notch,
# held by that one screw. The quick check of plug, cable and exit before the full print.
corner = box(xb - 3 - RAMP - 6, 200, -200, PORT + 38, -5, T + 5)
held = [p for p in pilots if p[0] > xb - 3 - RAMP - 6 + 3 and p[1] < PORT + 38 - 3]
assert held == [(XI + 8, PORT + 30)], held
for n, m, back in (('corner-test-frame', frame.intersection(corner, engine=E), False),
                   ('corner-test-cover', cover.intersection(corner, engine=E).intersection(      # only the L over the border,
                       trimesh.boolean.union([box(IW / 2 - 18, 200, -200, 400, -5, T + 5),      # the plug recess and the exit
                                              box(-200, 200, -200, 15, -5, T + 5)], engine=E), engine=E), True)):
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1, n
    m = mirrored(m)
    # covers print face-up (visible back face on top, ironed in the slicer)
    m.apply_translation(-m.bounds[0]); m.export(n + '.stl')
    fp = m.bounds[1] - m.bounds[0]
    print(f'{n}: {fp[0]:.1f} x {fp[1]:.1f} on the bed, {fp[2]:.1f} tall, {m.volume / 1000:.1f} cm3')

# ---- standing finish test: the port-side bottom corner of the real frame, stood up and turned exactly like
# frame-standing.stl, to see the front face, the 4 mm front round and the lip as the full frame will print them.
sct = frame.intersection(box(60.0, 200, -200, 45.0, -5, T + 5), engine=E)
assert sct.is_watertight and len(sct.split(only_watertight=False)) == 1
sct = mirrored(sct)
sct.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
sct.apply_transform(trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1]))
sct.apply_translation(-sct.bounds[0]); sct.export('standing-test.stl')
print('standing finish test', np.round(sct.bounds[1], 1), round(sct.volume / 1000, 1), 'cm3')
