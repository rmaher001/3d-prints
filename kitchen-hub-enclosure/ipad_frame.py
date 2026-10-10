# Kitchen hub: the one-piece iPad 6 frame, sized for the SUNGUY L plug (14.4 mm from the port face to the back of the elbow).
# Equal 16.5 mm border round the iPad on all four sides. The screen lip is bevelled 45 deg (3 mm over the glass at the
# front, 1.5 mm where the iPad bears on it) so it prints without supports when the frame stands on its long edge.
# The iPad is held by a 2.5 mm contact band at the front of the pocket wall; behind that the wall steps back 1.2 mm
# all round so no side button is ever pressed, wherever it sits. The plug sits in a slot at the port, its cable runs
# in a groove down the port side and along the bottom to the base. Pilot holes take BT2.6x8 screws through the cover.
# Writes frame.stl (frame coordinates, front face at z=0), frame-standing.stl and cover-standing.stl (each stood on its
# bottom edge, turned 45 deg: neither fits the 256 mm bed flat).
import numpy as np, trimesh
from shapely.geometry import box as sbox
E = 'manifold'
IW, IH, IT = 240.0, 169.5, 7.5                     # iPad 6, Apple's figures; port centred on a short edge
CL, B = 0.5, 16.0                                  # clearance round the iPad, border outside the pocket
LIPC, FL = 1.5, 1.5                                # lip overlap where the iPad bears on it, lip thickness
T = FL + IT + 2.5                                  # 11.5 deep: lip + iPad + 2.5 mm back cover
IPB = FL + IT                                      # the iPad's back face
RC, RF, RB, RIM = 6.0, 1.5, 2.0, 3.0               # outer corner radius, front and back edge rounds, rim the cover sits in
BAND, RELIEF = 2.5, 1.2                            # contact band behind the lip, button relief behind it
PLUG = 14.4 + 0.4                                  # slot depth from the iPad's edge: SUNGUY elbow + clearance
XI, YB = IW / 2 + CL, -CL                          # pocket faces: port side, bottom
PORT = IH / 2
xb = 72.0                                          # where the cable leaves the frame for the base

def rounded(p, r): return p.buffer(-r, join_style='round').buffer(r, join_style='round')
def box(x0, x1, y0, y1, z0, z1): return trimesh.creation.box((x1-x0, y1-y0, z1-z0)).apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
def cyl(x, y, r, z0, z1): return trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=32).apply_translation((x, y, (z0 + z1) / 2))

env = rounded(sbox(-XI - B, YB - B, XI + B, IH + CL + B), RC)
pocket = rounded(sbox(-XI, YB, XI, IH + CL), 1.0)
def window(z):                                     # 45 deg bevel: inset LIPC + FL at the front face, LIPC at the back of the lip
    i = LIPC + (FL - z)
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
zs = sorted(set(np.r_[np.linspace(0, FL, 16), np.linspace(T - RB, T, 13), [FL + BAND, T]].round(4)))
slabs = []
for z0, z1 in zip(zs, zs[1:]):
    p = section((z0 + z1) / 2)
    for g in getattr(p, 'geoms', [p]):
        m = trimesh.creation.extrude_polygon(g, z1 - z0 + 0.002); m.apply_translation((0, 0, z0 - 0.001)); slabs.append(m)
frame = trimesh.boolean.union(slabs, engine=E)

step = trimesh.creation.extrude_polygon(env.buffer(-RIM, join_style='round'), T + 1 - IPB).apply_translation((0, 0, IPB))
gx0, gx1 = IW / 2 + 7.0, IW / 2 + PLUG             # side groove, under where the cable leaves the elbow
gy0, gy1 = YB - RELIEF - 1.5 - 6.0, YB - RELIEF - 1.5   # bottom groove, 1.5 mm wall behind the relief
pilots = [(x, IH + CL + 8) for x in (-90, 0, 90)] + [(x, YB - 8) for x in (-90, 0)] + \
         [(-XI - 8, PORT + s) for s in (-30, 30)] + [(XI + 8, PORT + 30)]
cuts = [step,
        box(XI - 0.01, IW / 2 + PLUG, PORT - 30, PORT + 7, 0.9, T + 1),       # plug slot, open to the port
        box(gx0, gx1, gy0, PORT - 29.9, FL, T + 1),                            # groove down the port side
        box(xb - 3, gx1, gy0, gy1, FL, T + 1)]                                 # round the corner, along the bottom
cuts += [cyl(x, y, 1.1, IPB - 7, T + 1) for x, y in pilots]                    # 2.2 mm pilots, 7 mm deep
frame = trimesh.boolean.difference([frame] + cuts, engine=E)

ipad = box(-IW/2, IW/2, 0, IH, FL, IPB)
wall = XI + B - (IW / 2 + PLUG)
print('watertight', frame.is_watertight, '| overlaps iPad mm3', round(frame.intersection(ipad, engine=E).volume, 3),
      '| size', np.round(frame.bounds[1] - frame.bounds[0], 1), '| wall behind plug mm', round(wall, 2),
      '| visible border mm', XI + B - (IW / 2 - LIPC - FL), '| volume cm3', round(frame.volume / 1000, 1))
frame.export('frame.stl')

st = frame.copy()                                  # stand it on its bottom edge, front facing -y, turned 45 deg on the bed
st.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
st.apply_transform(trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1]))
st.apply_translation(-st.bounds[0])
print('standing footprint x height', np.round(st.bounds[1] - st.bounds[0], 1))
st.export('frame-standing.stl')

# ---- back cover: fills the step behind the iPad, 0.2 mm clearance, back edge rounded 1 mm. A recess over the plug,
# a lay-in notch at the bottom edge where the cable turns back into the base, countersunk holes over the 8 pilots.
cpoly = env.buffer(-RIM - 0.2, join_style='round')
czs = sorted(set(np.r_[[IPB], np.linspace(T - 1.0, T, 9)].round(4)))
cs = []
for z0, z1 in zip(czs, czs[1:]):
    zm = (z0 + z1) / 2; o = 1.0 - np.sqrt(max(1.0 - (zm - (T - 1.0))**2, 0)) if zm > T - 1.0 else 0
    m = trimesh.creation.extrude_polygon(cpoly.buffer(-o, join_style='round'), z1 - z0 + 0.002); m.apply_translation((0, 0, z0 - 0.001)); cs.append(m)
cover = trimesh.boolean.union(cs, engine=E)
ccuts = [box(IW / 2 - 2, IW / 2 + PLUG + 0.3, PORT - 30, PORT + 7, IPB - 1, IPB + 1.5),           # room for the elbow
         box(xb - 3.5, xb + 3.5, YB - B - 1, gy1 + 0.5, IPB - 1, T + 1)]                          # cable notch, open at the bottom
for x, y in pilots:
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda r, z: np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(40, z)]
    ccuts.append(trimesh.convex.convex_hull(np.vstack([ring(1.4, IPB - 1), ring(1.4, T - 1.4), ring(2.8, T), ring(2.8, T + 1)])))  # 2.8 mm hole, 90 deg countersink at the back
cover = trimesh.boolean.difference([cover] + ccuts, engine=E)
print('cover watertight', cover.is_watertight, '| overlaps frame mm3', round(cover.intersection(frame, engine=E).volume, 3),
      '| size', np.round(cover.bounds[1] - cover.bounds[0], 1))
cs_ = cover.copy()                                 # 267 x 196 does not fit the 256 bed flat: stand it like the frame
cs_.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
cs_.apply_transform(trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1]))
cs_.apply_translation(-cs_.bounds[0]); cs_.export('cover-standing.stl')
print('cover standing footprint x height', np.round(cs_.bounds[1] - cs_.bounds[0], 1))

# ---- assembly preview: frame face down, cover lifted 40 mm off its back, the plug and the cable to the base
cable_pts = [(IW / 2 + 11, PORT, (FL + IPB) / 2), (IW / 2 + 11, PORT - 28, (FL + IPB) / 2), ((gx0 + gx1) / 2, (gy0 + gy1) / 2, (FL + IPB) / 2),
             (xb, (gy0 + gy1) / 2, (FL + IPB) / 2), (xb, (gy0 + gy1) / 2, T + 60)]
ball = trimesh.creation.icosphere(subdivisions=1, radius=1.8)
cable = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([ball.vertices + a, ball.vertices + b])) for a, b in zip(cable_pts, cable_pts[1:])])
plug = trimesh.util.concatenate([box(IW / 2 - 6.7, IW / 2, PORT - 3.85, PORT + 3.85, 4.6, 5.9), box(IW / 2, IW / 2 + 14.4, PORT - 5, PORT + 5, 2.0, 8.5),
                                 box(IW / 2 + 8, IW / 2 + 14, PORT - 22, PORT - 5, 3.0, 7.5)])
lifted = cover.copy(); lifted.apply_translation((0, 0, 40))
for name, m in [('asm-frame', frame), ('asm-cover', lifted), ('asm-ipad', ipad), ('asm-cable', trimesh.util.concatenate([cable, plug]))]:
    m.export(name + '.stl')

# ---- flat print on the smooth plate: the frame cut in four, the cover in two, every piece face-down.
# The frame is 273 wide and fits the 256 bed only in pieces. Top and bottom are wide U pieces that keep all eight
# corners whole; the side pieces sit between them, seams 12 mm past the opening's corners. Each side piece carries a
# tongue at each end into an open-backed socket in the U piece (underside sloped 45 deg so it prints without support;
# on the port side it sits inside the cable groove's inner wall). The cover splits at x = -45, which crosses no frame
# seam, so each half screws across two frame joints like a splint.
SEAM = 12.0                                        # seam distance past the pocket's bottom and top edges
YS0, YS1 = SEAM + 3.0, IH - SEAM - 3.0             # 15.0 and 154.5: the opening's corner rounds end by 11
TL, TCL = 5.0, 0.15                                # tongue length, clearance all round
TZ0, TZ1 = 2.0, IPB                                # tongue height: 2 mm front skin under it, flush with the step
tongue_x = {-1: (-131.0, -123.5), 1: (122.6, 125.9)}   # inside the solid wall (port side: inside the groove's wall)
assert tongue_x[1][1] + TCL < gx0 - 0.8 and tongue_x[1][0] - TCL > XI + RELIEF + 0.7
assert tongue_x[-1][0] - TCL > -(XI + B - RIM) + 0.8 and tongue_x[-1][1] + TCL < -(XI + RELIEF) - 1.0
x0_, x1_ = frame.bounds[0][0] - 1, frame.bounds[1][0] + 1
y0_, y1_ = frame.bounds[0][1] - 1, frame.bounds[1][1] + 1
def slab_y(ya, yb): return box(x0_, x1_, ya, yb, -1, T + 1)
def tongue(s, end):                                # end -1: bottom (tongue points -y), +1: top
    xa, xb_ = tongue_x[s]; xa, xb_ = xa + TCL, xb_ - TCL
    yr = YS0 if end < 0 else YS1                   # root on the seam
    pts = [(yr, TZ0 + TCL), (yr, TZ1), (yr + end * (TL - TCL), TZ1), (yr + end * (TL - TCL), min(TZ1, TZ0 + TCL + TL - TCL))]
    v = [(x, y, z) for x in (xa, xb_) for y, z in pts]
    return trimesh.convex.convex_hull(np.array(v))
def socket(s, end):
    xa, xb_ = tongue_x[s]; yr = YS0 if end < 0 else YS1
    return box(xa, xb_, min(yr, yr + end * (TL + TCL)), max(yr, yr + end * (TL + TCL)), TZ0, T + 1)
bottom = trimesh.boolean.difference([frame.intersection(slab_y(y0_, YS0), engine=E), socket(-1, -1), socket(1, -1)], engine=E)
top = trimesh.boolean.difference([frame.intersection(slab_y(YS1, y1_), engine=E), socket(-1, 1), socket(1, 1)], engine=E)
sides = {}
for s, name in ((-1, 'left'), (1, 'right')):
    half = box(x0_, 0, YS0, YS1, -1, T + 1) if s < 0 else box(0, x1_, YS0, YS1, -1, T + 1)
    sides[name] = trimesh.boolean.union([frame.intersection(half, engine=E), tongue(s, -1), tongue(s, 1)], engine=E)
XC = -45.0                                         # cover split, clear of the pilots at -90 and 0
cover_parts = {'cover-left': cover.intersection(box(x0_, XC - 0.1, y0_, y1_, -1, T + 1), engine=E),
               'cover-right': cover.intersection(box(XC + 0.1, x1_, y0_, y1_, -1, T + 1), engine=E)}
for x, y in pilots: assert abs(x - XC) > 4, 'cover split crosses a screw hole'
pieces = {'frame-top': top, 'frame-bottom': bottom, 'frame-left': sides['left'], 'frame-right': sides['right'], **cover_parts}
for n, m in pieces.items(): assert m.is_watertight and len(m.split(only_watertight=False)) == 1, n
for n in ('frame-top', 'frame-bottom'):
    for s in ('frame-left', 'frame-right'):
        ov = pieces[n].intersection(pieces[s], engine=E).volume
        assert ov < 0.05, (n, s, ov)               # tongues clear their sockets
def flat_fit(m):                                   # best angle on the bed and the square side it needs
    p = m.vertices[:, :2]; best = (1e9, 0)
    for a in np.radians(np.arange(0, 90, 0.5)):
        r = p @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        best = min(best, (max(np.ptp(r[:, 0]), np.ptp(r[:, 1])), a))
    return best
for n, m in pieces.items():
    m = m.copy()
    if n.startswith('cover'):                      # visible back face on the plate
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    side, a = flat_fit(m)
    assert side <= 240, (n, side)                  # 256 bed, room for the purge line and spacing
    if max(np.ptp(m.vertices[:, :2], axis=0)) <= 240: a = 0.0   # lie square when it fits that way: packs better
    m.apply_transform(trimesh.transformations.rotation_matrix(-a, [0, 0, 1]))
    m.apply_translation(-m.bounds[0]); m.export(n + '.stl')
    fp = m.bounds[1] - m.bounds[0]
    assert fp[0] <= 245 and fp[1] <= 245, (n, fp)
    print(f'{n}: {fp[0]:.1f} x {fp[1]:.1f} on the bed, {fp[2]:.1f} tall, {m.volume / 1000:.1f} cm3')

# ---- fit-test: the port-side bottom corner as the real pieces print it, cut at the seam - the bottom piece's corner
# with its socket, and the right side piece's lower end with its tongue, plug slot and side groove. Try the real plug,
# cable, iPad corner and the tongue-and-socket slide before the full print.
region = box(xb - 12, x1_, y0_, PORT + 15, -1, T + 1)
for n, m in (('fit-test-corner', pieces['frame-bottom']), ('fit-test-side', pieces['frame-right'])):
    ft = m.intersection(region, engine=E)
    assert ft.is_watertight and len(ft.split(only_watertight=False)) == 1, n
    ft.apply_translation(-ft.bounds[0]); ft.export(n + '.stl')
    print(n, np.round(ft.bounds[1], 1), round(ft.volume / 1000, 1), 'cm3')
