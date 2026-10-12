# Kitchen hub, no-frame option: a low charcoal stand as wide as the iPad. The bare iPad leans back 15 deg on it, its
# bottom edge in a ledge, its aluminium back held to a short back rest with 3M poster tape. The stand is one extruded
# side profile (a wedge, hollow inside for the smart switch and the cable), so it prints lying on its base with no
# overhang past 45 deg. A slim post at the right end holds the L plug and hides its cable on the way into the stand.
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
def along_y(poly, y0, y1):                            # extrude an (x, z) outline front to back
    m = trimesh.creation.extrude_polygon(poly, y1 - y0)
    m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0], [0, 0, 0, 1]], float))   # keeps it right-handed
    return m
opening = lambda p, r: p.buffer(-r, join_style='round').buffer(r, join_style='round')   # rounds the outside corners
# right-end post: rises beside the iPad's right edge to just above the port. The L plug sits in a pocket in it that is
# open only toward the iPad: set the iPad in the ledge a little to the left, plug in, and slide it right so the plug
# goes into the pocket. The cable runs down inside the post into the stand, so the plug can't wobble and nothing shows.
PLUGZ = IH / 2                                        # the port is halfway up the right edge
PW_, PTOP, RR, RE = 18.0, PLUGZ + 14.0, 1.2, 4.0      # post width past the iPad's edge, its top; edge rounds (side, front/top)
X0, X1 = -W / 2, IW / 2 + PW_
prof_main = opening(profile, RR)
prof_post = opening(unary_union([quad(-2.3, IT + TAPE + REST, -8, PTOP), profile]).buffer(0), RR)
body = trimesh.boolean.union([along_x(prof_main, X0, IW / 2 + 1.0), along_x(prof_post, IW / 2 + 0.3, X1)], engine=E)   # one solid
zt_main, zt_post = prof_main.bounds[3], prof_post.bounds[3]
front = opening(sbox(X0, 0, X1, zt_main).union(sbox(IW / 2 + 0.3, 0, X1, zt_post)), RE)   # seen from the front
plan = opening(sbox(X0 - 0.3, -0.3, X1 + 0.3, D + 0.3), RE)   # seen from above (0.3 proud: no faces coincide)
plan_m = trimesh.creation.extrude_polygon(plan, 300); plan_m.apply_translation((0, 0, -10))
def solid(m):                                         # drop the zero-area stray triangles a boolean can leave behind
    return max(m.split(only_watertight=False), key=lambda q: abs(q.volume))
stand = solid(body.intersection(along_y(front, -10, D + 10), engine=E).intersection(plan_m, engine=E))
inner = prof_main.buffer(-SHELL)
stand = stand.difference(along_x(inner, X0 + SHELL + RE, W / 2 - SHELL), engine=E)
pocket = along_x(quad(0.0, IT + 0.6, -12, PTOP - 3), IW / 2 - 1, IW / 2 + 15.5)        # closed on top, 3 mm roof
from shapely.geometry import LineString
CU, CV = IT / 2, -7.0                                 # where the cable turns from the pocket into the stand
tun2d = LineString([P(CU, CV), P(CU + 14, CV)]).buffer(3.2, 16)
assert prof_main.buffer(-1.2).contains(tun2d), 'cable tunnel breaks the stand surface'
tunnel = along_x(tun2d, W / 2 - 30, IW / 2 + 14.0)    # from the pocket's foot, inward under the end wall into the hollow
stand = stand.difference(trimesh.boolean.union([pocket, tunnel], engine=E), engine=E)
assert stand.is_watertight and len(stand.split(only_watertight=False)) == 1, 'stand is not one solid'
def ipad_pt(x, u, v): y, z = P(u, v); return np.array([x, y, z])
xc = IW / 2 + 11.0
ipad = trimesh.creation.box((IW, IT, IH)); ipad.apply_translation((0, IT / 2, IH / 2))
R = np.eye(4); R[1:3, 1:3] = np.array([[U[0], V[0]], [U[1], V[1]]]); R[1:3, 3] = O
ipad.apply_transform(R)
display = trimesh.creation.box((197, 0.4, 148)); display.apply_translation((0, -0.2, IH / 2)); display.apply_transform(R)
plug = trimesh.util.concatenate([trimesh.creation.box((14.5, 7, 10)).apply_translation((IW / 2 + 7.25, IT / 2, PLUGZ)),
                                 trimesh.creation.box((6, 4.5, 17)).apply_translation((IW / 2 + 11, IT / 2, PLUGZ - 13))])
plug.apply_transform(R)
s = trimesh.creation.icosphere(subdivisions=1, radius=2.5)
pts = [ipad_pt(xc, IT / 2, PLUGZ - 22), ipad_pt(xc, CU, CV), ipad_pt(xc - 4, CU + 6, CV), ipad_pt(W / 2 - 26, CU + 8, CV), np.array((65, 42, 8))]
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
