# Kitchen hub: the one-piece iPad 6 frame, sized for the SUNGUY L plug (14.4 mm from the port face to the back of the elbow).
# Equal 16.5 mm border round the iPad on all four sides. The screen lip is bevelled 45 deg (3 mm over the glass at the
# front, 1.5 mm where the iPad bears on it) so it prints without supports when the frame stands on its long edge.
# The iPad is held by a 2.5 mm contact band at the front of the pocket wall; behind that the wall steps back 1.2 mm
# all round so no side button is ever pressed, wherever it sits. The plug sits in a slot at the port, its cable runs
# in a groove down the port side and along the bottom to the base. Pilot holes take BT2.6x8 screws through the cover.
# Writes frame.stl (frame coordinates, front face at z=0) and frame-standing.stl (stood on its bottom edge, turned 45 deg).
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
