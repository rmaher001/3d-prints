# Kitchen hub, no-frame option: a low charcoal stand as wide as the iPad. The bare iPad leans back 15 deg on it, its
# bottom edge in a ledge, its aluminium back held to a short back rest with 3M poster tape. The stand is one extruded
# side profile (a wedge, hollow inside for the smart switch and the cable), so it prints lying on its base with no
# overhang past 45 deg. A slim post at the right end holds the L plug and hides its cable on the way into the stand.
# Writes stand-sleek-preview.json (meshes for the viewer page), world x across, y front to back, z up.
import json, base64, numpy as np, trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
E = 'manifold'
IW, IH, IT = 240.0, 169.5, 7.6                       # iPad 6 (caliper)
TILT, H, D, W = 15.0, 18.0, 95.0, 240.0              # lean, ledge height, stand depth (95: hard to tip back), stand width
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
opening = lambda p, r: p.buffer(-r, join_style='round', quad_segs=32).buffer(r, join_style='round', quad_segs=32)   # rounds the outside corners, finely
# right-end post: rises beside the iPad's right edge to just above the port; the iPad's edge tucks TUCK into a slot in
# it, so its front overlaps the bezel like the frame's lip did and no gap shows. The L plug sits in a pocket in it that is
# open only toward the iPad: set the iPad in the ledge a little to the left, plug in, and slide it right so the plug
# goes into the pocket. The cable runs down inside the post into the stand, so the plug can't wobble and nothing shows.
PLUGZ = IH / 2                                        # the port is halfway up the right edge
PW_, PTOP, RR, RS = 19.0, PLUGZ + 14.0, 1.2, 5.0      # post width past the iPad's edge, its top; side-profile rounds: at the lip, elsewhere
TUCK, PDEEP = 3.0, 16.5                              # the iPad's edge tucks 3 into the post (tested: the lip may touch the home button ring, that is fine); pocket depth
RF, RP, RPP = 8.0, 12.0, 5.0                         # rounds: post top (seen from the front); corners from above at the right end, at the post
REND, NS = 8.0, 32                                    # the far (left) end: one even round all the way round it, built in NS steps
X0, X1 = -W / 2, IW / 2 + PW_
lipzone = quad(-LIP - 2, 1.0, -12, LIPH + 2)          # the thin front lip keeps the small round; everything else the big one
def round_profile(p):                                 # bottom edges stay square: a round that starts on the bed prints badly
    p = p.union(sbox(0, -RS - 2, D, 0.5))
    big = opening(p, RS).union(p.intersection(lipzone))   # round everything, then put the thin lip back
    big = opening(big, RR).intersection(sbox(-50, 0, D + 50, 400))
    return Polygon(max(getattr(big, "geoms", [big]), key=lambda q: q.area).exterior).simplify(0.02).buffer(0)   # no near-duplicate points
prof_main = round_profile(profile)
prof_post = round_profile(unary_union([quad(-2.3, IT + TAPE + REST, -8, PTOP), profile]).buffer(0))
def inset_profile(d):                                 # the side profile shrunk by d all round except along the bed
    q = prof_main.union(sbox(0, -d - 2, D, 0.5)).buffer(-d, quad_segs=32).intersection(sbox(-50, 0, D + 50, 400))
    return max(getattr(q, 'geoms', [q]), key=lambda r: r.area)
end_steps = []
for k in range(NS):                                   # the left end: a quarter-round of radius REND swept round the profile
    sa = (k + 0.5) * REND / NS                        # distance in from the end face
    d = REND - np.sqrt(REND ** 2 - (REND - sa) ** 2)
    end_steps.append(along_x(inset_profile(d), X0 + k * REND / NS, X0 + (k + 1) * REND / NS + 0.02))
body = trimesh.boolean.union([along_x(prof_main, X0 + REND, IW / 2 + 1.0), along_x(prof_post, IW / 2 - TUCK, X1)] + end_steps, engine=E)   # one solid
zt_main, zt_post = prof_main.bounds[3], prof_post.bounds[3]
front = sbox(X0 - 1, -0.5, X1 + 1, zt_main + 1).union(opening(sbox(IW / 2 - TUCK, -RF - 1, X1, zt_post), RF)).intersection(sbox(X0 - 1, -0.5, X1 + 1, 300))   # seen from the front: the post's top corners round (the left end has its own round), bed edges square
def rounded_rect(x0, y0, x1, y1, radii):                 # corners: front-left, back-left, back-right, front-right
    p = sbox(x0, y0, x1, y1)
    for (cx, cy, sx, sy), r in zip(((x0, y0, 1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1), (x1, y0, -1, 1)), radii):
        sq = sbox(min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r))
        p = p.difference(sq).union(Point(cx + sx * r, cy + sy * r).buffer(r, 64).intersection(sq))
    return Polygon(p.buffer(0.01).buffer(-0.01).exterior).simplify(0.02)   # one clean outline
plan = rounded_rect(X0 - 0.3, -0.3, X1 + 0.3, D + 0.3, (0, 0, RP, RPP))   # seen from above (0.3 proud: no faces coincide); the left end has its own round
plan_m = trimesh.creation.extrude_polygon(plan, 300); plan_m.apply_translation((0, 0, -10))
def solid(m):                                         # drop the zero-volume stray triangles a boolean can leave behind,
    keep = [q for q in m.split(only_watertight=False) if q.is_watertight and abs(q.volume) > 1.0]   # keeping any hollow's
    return trimesh.util.concatenate(keep)             # inside surface
stand = solid(body.intersection(along_y(front, -10, D + 10), engine=E).intersection(plan_m, engine=E))
inner = prof_main.buffer(-SHELL)
inner = max(getattr(inner, 'geoms', [inner]), key=lambda q: q.area)   # the lip is too thin to be hollow
inner = inner.difference(Polygon([(-50, -50), (Y45 := 20.0, Y45), (Y45, 400), (-50, 400)]))   # under the ledge, no hollow above a 45 deg line up
inner = max(getattr(inner, 'geoms', [inner]), key=lambda q: q.area)            # from the front wall: that ceiling prints without supports
HX0, HX1 = X0 + SHELL + RP, W / 2 - SHELL            # the hollow (clear of the rounded far-end corners), and the opening below it
stand = stand.difference(along_x(inner, HX0, HX1), engine=E)
BY0, BY1 = SHELL + 1.0, D - SHELL - 1.0                # the bottom panel: SHELL thick, flush with the underside
PCX, PCY = 0.75, 0.3                                   # the panel's gap each side, end to end and front to back. v9 had 0.2 all round and its
                                                       # panel was too long: the opening printed 222.3 long (drawn 223.2), the panel 223.0 (drawn 222.8),
                                                       # and very tight front to back. A test ring with 0.9 / 1.1 had about 0.5 to spare in length
                                                       # and came out too narrow, so 0.75 / 0.3
opening_cut = trimesh.creation.box((HX1 - HX0, BY1 - BY0, SHELL + 1)); opening_cut.apply_translation(((HX0 + HX1) / 2, (BY0 + BY1) / 2, SHELL / 2 - 0.5))
BOSS = [(-W / 2 + 22, 11.0), (80.0, 11.0), (-W / 2 + 22, D - 13.0), (W / 2 - 18, D - 13.0)]   # screw posts for the bottom panel, countersinks 4 mm in from its edge
cylz = lambda x, y, r, z0, z1: trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=32).apply_translation((x, y, (z0 + z1) / 2))
bosses = trimesh.boolean.union([cylz(x, y, 4.0, SHELL - 0.01, 300) for x, y in BOSS], engine=E)   # posts run up to the roof
bosses = bosses.intersection(along_x(prof_main, X0, X1), engine=E)
stand = trimesh.boolean.difference([solid(trimesh.boolean.union([stand, solid(bosses) if len(bosses.split(only_watertight=False)) == 1 else bosses], engine=E)), opening_cut] +
                                   [cylz(x, y, 2.2, SHELL - 0.5, SHELL + 5.5) for x, y in BOSS], engine=E)   # M3 heat-set inserts
# the power cable leaves through a notch in the bottom edge of the back wall, in the middle; a tab on the bottom panel
# closes the notch under the cable
PCR, PZ = 3.25, SHELL + 0.5 + 2.75                     # notch half width (6.5 for the cable), cable centre height
notch2d = sbox(-PCR, -1, PCR, PZ).union(Point(0, PZ).buffer(PCR, 32))
pnotch = along_y(notch2d, D - SHELL - 2, D + 1)
stand = stand.difference(pnotch, engine=E)
panel = trimesh.creation.box((HX1 - HX0 - 2 * PCX, BY1 - BY0 - 2 * PCY, SHELL)); panel.apply_translation(((HX0 + HX1) / 2, (BY0 + BY1) / 2, SHELL / 2))
a_ = np.linspace(0, 2 * np.pi, 32, endpoint=False)
csk = [trimesh.convex.convex_hull(np.vstack([np.c_[x + r * np.cos(a_), y + r * np.sin(a_), np.full(32, z)] for r, z in ((3.2, -1), (3.2, 0), (1.7, 1.5), (1.7, SHELL + 1))])) for x, y in BOSS]
# ballast: four rolls of nickels (40 x 5 g each, 800 g), measured 22 x 82 mm in their wrappers. Two channels run the
# full width of the panel, open at both ends, with a solid block in the middle: a roll slides in from each end until it
# meets the block, so the weight sits in the four corners. Lips along the wall tops leave a gap narrower than a roll, so
# the rolls stay in with the panel upside down (it goes in from below); their undersides slope at 45 deg, so the panel
# still prints flat with no supports. Once the panel is in, the stand's end walls close the channels. Loose enough to
# slide in and out by hand: 0.7 each side, 1 above, 2 in length (Richard, 2026-11-20: "it needs to slide in and out easily")
RD, RL = 22.0, 82.0                                    # a wrapped roll, measured
ROLLD, SLOT, RIB = RD + 1.4, RL + 2.0, 1.6             # channel width, each roll's slot from the panel's end to the block, wall
LIPW, LIPT, LIPC = 2.2, 1.6, 1.0                       # lip overhang (gap 19.0), its flat top, clearance over the roll
LIPZ = SHELL + RD / 2 + np.sqrt((RD / 2) ** 2 - (ROLLD / 2 - LIPW) ** 2) + LIPC   # lip underside at its tip
RIBH = LIPZ + LIPT - SHELL                             # wall height above the panel
CRY0 = 25.5                                            # first wall; the last ends at 77.1, clear of the back screw posts (78)
CRX0, CRX1 = HX0 + PCX, HX1 - PCX                      # the panel's ends
BLK0, BLK1, BLKH = CRX0 + SLOT, CRX1 - SLOT, 12.0      # the middle block, the rolls' stop
cradles, rolls = [], []
walls = [CRY0 + k * (ROLLD + RIB) for k in range(3)]
for k, ya in enumerate(walls):                         # each wall with its lips, as one (y, z) outline run across x
    yb = ya + RIB
    pts = [(ya, SHELL - 0.01), (yb, SHELL - 0.01)]
    pts += [(yb, LIPZ - LIPW), (yb + LIPW, LIPZ), (yb + LIPW, LIPZ + LIPT)] if k < 2 else [(yb, LIPZ + LIPT)]
    pts += [(ya - LIPW, LIPZ + LIPT), (ya - LIPW, LIPZ), (ya, LIPZ - LIPW)] if k > 0 else [(ya, LIPZ + LIPT)]
    cradles.append(along_x(Polygon(pts), CRX0, CRX1))
cradles.append(trimesh.creation.box((BLK1 - BLK0, walls[2] - walls[0] - RIB, BLKH)).apply_translation(
    ((BLK0 + BLK1) / 2, (walls[0] + RIB + walls[2]) / 2, SHELL + BLKH / 2 - 0.01)))
for k in range(2):
    cy = walls[k] + RIB + ROLLD / 2
    for rx in (CRX0 + RL / 2 + 1.0, CRX1 - RL / 2 - 1.0):   # one roll in from each end
        r = trimesh.creation.cylinder(radius=RD / 2, height=RL, sections=32)
        r.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); r.apply_translation((rx, cy, SHELL + RD / 2 + 0.1))
        rolls.append(r)
ptab = trimesh.creation.box((2 * (PCR - PCY), D - 0.2 - (BY1 - PCY - 0.2), SHELL + 0.5)); ptab.apply_translation((0, (BY1 - PCY - 0.2 + D - 0.2) / 2, (SHELL + 0.5) / 2))
LX0, LX1, LY1, LZ = IW / 2 - 30.0, IW / 2 + PDEEP - 2.0, 13.0, 8.0   # from where the cable drops before the 2 cm slide, with room to turn up   # the cable channel under the post (see below)
tongue = trimesh.creation.box((LX1 - PCX - (HX1 - PCX - 0.2), LY1 - PCY - (BY0 + PCY), SHELL)); tongue.apply_translation(((HX1 - PCX - 0.2 + LX1 - PCX) / 2, (BY0 + PCY + LY1 - PCY) / 2, SHELL / 2))
panel = trimesh.boolean.union([panel, ptab, tongue] + cradles, engine=E)
steel = trimesh.util.concatenate(rolls)
panel = trimesh.boolean.difference([panel] + csk, engine=E)                                        # M3 countersunk from below
pocket = along_x(quad(0.0, IT + 0.6, -12, PTOP - 3), IW / 2 - TUCK - 1, IW / 2 + PDEEP)   # plug, L and cable; closed on top, 3 mm roof
edge = along_x(quad(-0.3, IT + 0.6, -0.3, IH + 20), IW / 2 - TUCK - 1, IW / 2 + 0.5)     # the iPad's edge slot, out through the post's top
pocket = solid(trimesh.boolean.union([pocket, edge], engine=E))
from shapely.geometry import LineString
# the cable's way in: the pocket's foot opens down into a channel along the underside that joins the bottom opening, so
# with the bottom panel off the cable lays in from below (no hole for a plug to pass through); a tongue on the panel
# closes the channel again
layin = trimesh.creation.box((LX1 - LX0, LY1 - BY0, LZ + 1)); layin.apply_translation(((LX0 + LX1) / 2, (BY0 + LY1) / 2, LZ / 2 - 0.5))
drop = along_x(quad(0.0, IT + 0.6, -12, 1.0), LX0, IW / 2 - TUCK)   # the post's side open all the way down, behind the lip:
stand = stand.difference(solid(trimesh.boolean.union([pocket, layin, drop], engine=E)), engine=E)   # the cable just drops in
stand = solid(stand)
assert stand.is_watertight and len(stand.split(only_watertight=False)) == 1, 'stand is not one solid'   # open at the bottom: one surface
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
pts = [ipad_pt(xc, IT / 2, PLUGZ - 22), ipad_pt(xc, IT / 2, -8), np.array((xc - 2, 8.0, SHELL + 2.7)), np.array((100, 8.0, SHELL + 2.7)), np.array((100, 30, 24)), np.array((95, 50, 30))]
cable = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(pts, pts[1:])])
switch = trimesh.creation.box((60, 20, 12)); switch.apply_translation((80, 50, SHELL + RD + 0.5 + 6))   # on the rolls; placeholder size until measured
pw = [np.array((55, 50, 30)), np.array((40, 60, 34)), np.array((20, 82, 22)), np.array((0, D - 8, PZ + 4)), np.array((0, D - 2, PZ)), np.array((0, D + 25, PZ))]
power = trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(pw, pw[1:])])
print('stand %.0f W x %.0f D x %.0f H mm, %.0f cm3 | iPad top %.0f mm above the table | iPad overlaps stand mm3 %.2f' % (
    *(stand.bounds[1] - stand.bounds[0]), stand.volume / 1000, ipad.bounds[1][2], stand.intersection(ipad, engine=E).volume))
c = trimesh.util.concatenate([stand, ipad]).bounds.mean(0)
out = {}
for k, m in {'base': stand, 'panel': panel, 'steel': steel, 'ipad': ipad, 'display': display, 'plug': plug, 'cable': cable, 'switch': switch, 'power': power}.items():
    if k in ('base', 'panel'):                        # smooth shading on curves, sharp at real edges, so rounds don't look stepped
        m = m.smooth_shaded
    v = m.vertices - c; v3 = np.c_[v[:, 0], v[:, 2], -v[:, 1]].astype(np.float32)
    out[k] = base64.b64encode(v3[m.faces].reshape(-1, 3).astype(np.float32).tobytes()).decode()
    if k in ('base', 'panel'):
        n = m.vertex_normals; n3 = np.c_[n[:, 0], n[:, 2], -n[:, 1]].astype(np.float32)
        out[k + '_n'] = base64.b64encode(n3[m.faces].reshape(-1, 3).astype(np.float32).tobytes()).decode()
json.dump(out, open('stand-sleek-preview.json', 'w'))
