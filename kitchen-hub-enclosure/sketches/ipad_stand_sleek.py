# Kitchen hub, no-frame option: a low charcoal stand as wide as the iPad. The bare iPad leans back 15 deg on it, its
# bottom edge in a ledge, its aluminium back held to a short back rest with 3M poster tape. The stand is one extruded
# side profile (a wedge, hollow inside for the smart switch and the cable), so it prints lying on its base with no
# overhang past 45 deg. The L plug sticks out of the iPad's right edge; its cable drops beside the iPad into a hole
# in the stand's right end.
# Writes stand-sleek-preview.json (meshes for the viewer page), world x across, y front to back, z up.
import json, base64, numpy as np, trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
E = 'manifold'
IW, IH, IT = 240.0, 169.5, 7.6                       # iPad 6 (caliper)
TILT, H, D, W = 15.0, 18.0, 65.0, 240.0              # lean, ledge height, stand depth, stand width
LIP, LIPH, TAPE, REST, RESTH, SHELL = 3.0, 4.0, 1.0, 6.0, 60.0, 2.4   # front lip, its height over the glass, tape, back rest, its height, wall
U = np.array([np.cos(np.radians(TILT)), -np.sin(np.radians(TILT))])     # through the iPad, front to back
V = np.array([np.sin(np.radians(TILT)), np.cos(np.radians(TILT))])      # up the screen
O = np.array([LIP + 2.0, H])                          # the iPad's front bottom edge
P = lambda u, v: tuple(O + u * U + v * V)
quad = lambda u0, u1, v0, v1: Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
ipad2d = quad(0, IT, 0, IH)
rest_top_back = P(IT + TAPE + REST, RESTH)
profile = unary_union([sbox(0, 0, D, H), quad(-LIP, 0, -6, LIPH), quad(IT + TAPE, IT + TAPE + REST, -8, RESTH),
                       Polygon([P(IT + TAPE, RESTH), rest_top_back, (D, 0), (D, H), P(IT + TAPE, 0)]).convex_hull])
profile = profile.difference(quad(-0.3, IT + TAPE, -0.3, IH + 10)).buffer(0.8).buffer(-0.8)   # the iPad's slot; soften corners
profile = Polygon(profile.exterior)
def along_x(poly, x0, x1):                            # extrude a (y, z) profile across x
    m = trimesh.creation.extrude_polygon(poly, x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    return m
stand = along_x(profile, -W / 2, W / 2)
inner = profile.buffer(-SHELL)
stand = stand.difference(along_x(inner, -W / 2 + SHELL, W / 2 - SHELL), engine=E)
# cable: out of the L plug at the iPad's right edge, down beside the iPad and into a hole in the stand's right end
PLUGZ = IH / 2                                        # the port is halfway up the right edge
def ipad_pt(x, u, v): y, z = P(u, v); return np.array([x, y, z])
xc = IW / 2 + 11.0
HY, HZ = 36.0, 9.0                                    # the hole in the right end, inside the hollow
from shapely.geometry import Point
assert inner.buffer(-3.5).contains(Point(HY, HZ)), 'cable hole not inside the hollow'
hole = trimesh.creation.cylinder(radius=3.2, height=20, sections=32)
hole.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); hole.apply_translation((W / 2, HY, HZ))
stand = stand.difference(hole, engine=E)
assert stand.is_watertight
ipad = trimesh.creation.box((IW, IT, IH)); ipad.apply_translation((0, IT / 2, IH / 2))
R = np.eye(4); R[1:3, 1:3] = np.array([[U[0], V[0]], [U[1], V[1]]]); R[1:3, 3] = O
ipad.apply_transform(R)
display = trimesh.creation.box((197, 0.4, 148)); display.apply_translation((0, -0.2, IH / 2)); display.apply_transform(R)
plug = trimesh.util.concatenate([trimesh.creation.box((14.5, 7, 10)).apply_translation((IW / 2 + 7.25, IT / 2, PLUGZ)),
                                 trimesh.creation.box((6, 4.5, 17)).apply_translation((IW / 2 + 11, IT / 2, PLUGZ - 13))])
plug.apply_transform(R)
s = trimesh.creation.icosphere(subdivisions=1, radius=2.5)
pts = [ipad_pt(xc, IT / 2, PLUGZ - 22), ipad_pt(xc, IT / 2, 12), np.array((xc, HY - 6, HZ + 3)), np.array((W / 2 + 4, HY, HZ)),
       np.array((W / 2 - 10, HY, HZ)), np.array((65, 42, 8))]
cable = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(pts, pts[1:])])
switch = trimesh.creation.box((60, 20, 12)); switch.apply_translation((35, 42, SHELL + 6))
pw = [np.array((35 - 30, 42, 8)), np.array((-40, 50, 5)), np.array((-40, D + 25, 4))]
power = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(pw, pw[1:])])
print('stand %.0f W x %.0f D x %.0f H mm, %.0f cm3 | iPad top %.0f mm above the table | iPad overlaps stand mm3 %.2f' % (
    *(stand.bounds[1] - stand.bounds[0]), stand.volume / 1000, ipad.bounds[1][2], stand.intersection(ipad, engine=E).volume))
c = trimesh.util.concatenate([stand, ipad]).bounds.mean(0)
out = {}
for k, m in {'base': stand, 'ipad': ipad, 'display': display, 'plug': plug, 'cable': cable, 'switch': switch, 'power': power}.items():
    v = m.vertices - c; v3 = np.c_[v[:, 0], v[:, 2], -v[:, 1]].astype(np.float32)
    out[k] = base64.b64encode(v3[m.faces].reshape(-1, 3).astype(np.float32).tobytes()).decode()
json.dump(out, open('stand-sleek-preview.json', 'w'))
