# THROWAWAY sketch: the full iPad 6 kitchen hub as tested so far. Rounded charcoal frame with a 2 mm lip over the
# screen, the iPad dropped in from the back, a 2.5 mm back cover in a step inside a 3 mm rim, and an Ash Gray base.
# The L plug sits in a slot at the Lightning port; the cable runs in a groove behind a 1.5 mm inner wall (so the iPad
# bears on solid wall all round), down the port side, along the bottom, through the cover into the base.
# iPad 6 size from Apple (240 x 169.5 x 7.5 mm), port centred on the short edge; plug size still a guess.
import json, os, itertools, numpy as np, trimesh
from shapely.geometry import box as sbox
E = 'manifold'
IW, IH, IT = 240.0, 169.5, 7.5
CL, B, LIP, FL, CT = 0.5, 9.0, 2.0, 1.5, 2.5      # clearance, border, lip over the screen, front lip, cover thickness
T = FL + IT + CT                                   # 11.5 deep
IPB = FL + IT                                      # the iPad's back face
RC, RF, RB, RIM = 4.0, 1.5, 2.0, 3.0               # outer corner radius, front and back edge rounds, rim width
SLOT, INW, CAB = 6.0, 1.5, 4.5                     # plug slot depth, inner wall, cable groove
XI = IW / 2 + CL                                   # inside face of the frame on the port side
YB = -CL                                           # inside face along the bottom
xb = 184 / 2 - 20                                  # where the cable goes back into the base: its port-side end, past the corner

def rounded(p, r): return p.buffer(-r, join_style='round').buffer(r, join_style='round')
def box(x0, x1, y0, y1, z0, z1): return trimesh.creation.box((x1-x0, y1-y0, z1-z0)).apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
def layered(polys_at, zs):
    out = []
    for z0, z1 in zip(zs, zs[1:]):
        p = polys_at((z0 + z1) / 2)
        for g in getattr(p, 'geoms', [p]):
            if g.is_empty: continue
            m = trimesh.creation.extrude_polygon(g, z1 - z0 + 0.002); m.apply_translation((0, 0, z0 - 0.001)); out.append(m)
    return trimesh.boolean.union(out, engine=E)

# ---- frame, in its own coordinates: x along the long edge, y along the short edge (iPad from y=0 to IH), z=0 the front
env = rounded(sbox(-XI - B, YB - B, XI + B, IH + CL + B), RC)
pocket = rounded(sbox(-XI, YB, XI, IH + CL), 1.0)
window = rounded(sbox(-IW/2 + LIP, LIP, IW/2 - LIP, IH - LIP), 8.0)
P_lip, P_border = env.difference(window), env.difference(pocket)
def off(z):
    if z < RF: return RF - np.sqrt(max(RF**2 - (RF - z)**2, 0))
    if z > T - RB: return RB - np.sqrt(max(RB**2 - (z - (T - RB))**2, 0))
    return 0.0
zs = sorted(set(np.r_[np.linspace(0, FL, 11), np.linspace(T - RB, T, 13), [FL, T - RB, T]].round(4)))
frame = layered(lambda z: (P_lip if z < FL else P_border).buffer(-off(z), join_style='round'), zs)
step = trimesh.creation.extrude_polygon(env.buffer(-RIM, join_style='round'), T + 1 - IPB); step.apply_translation((0, 0, IPB))
PORT = IH / 2
gx0, gx1 = XI + INW, XI + INW + CAB                # side groove, behind the inner wall
gy0, gy1 = YB - INW - CAB, YB - INW                # bottom groove, behind the inner wall
cuts = [step,
        box(XI - 0.01, XI + SLOT, PORT - 20, PORT + 6, FL, T + 1),            # L-plug slot, open to the port
        box(gx0, gx1, gy0, PORT - 19.9, FL, T + 1),                            # groove down the port side
        box(xb - CAB / 2, gx1, gy0, gy1, FL, T + 1)]                           # ...round the corner, along the bottom to the base
frame = trimesh.boolean.difference([frame] + cuts, engine=E)

# back cover: fills the step with 0.2 mm clearance, outer edge rounded 1 mm, a hole where the cable goes into the base
cpoly = env.buffer(-RIM - 0.2, join_style='round')
cover = layered(lambda z: cpoly.buffer(-(1.0 - np.sqrt(max(1.0 - (z - (T - 1.0))**2, 0))) if z > T - 1.0 else 0, join_style='round'),
                sorted(set(np.r_[[IPB], np.linspace(T - 1.0, T, 9)].round(4))))
notch = box(xb - CAB / 2 - 0.5, xb + CAB / 2 + 0.5, YB - B - 1, gy1 + 0.5, IPB - 1, T + 1)     # open at the bottom edge: lay the cable in
# pads the base screws into: 4 x 12 mm, 3.5 mm proud of the cover, 2.2 mm pilots 5 mm deep for BT2.6x8 self-tapping screws
PADH = 3.5
PADS = [(sx * 60.0, py) for sx in (-1, 1) for py in (22.0, 58.0)]
pads = []
for (px, py) in PADS:
    c = trimesh.creation.cylinder(radius=6, height=PADH, sections=48); c.apply_translation((px, py, T + PADH / 2 - 0.01)); pads.append(c)
cover = trimesh.boolean.union([cover] + pads, engine=E)
pilots = []
for (px, py) in PADS:
    c = trimesh.creation.cylinder(radius=1.1, height=5.0, sections=24); c.apply_translation((px, py, T + PADH - 2.5 + 0.01)); pilots.append(c)
cover = trimesh.boolean.difference([cover, notch] + pilots, engine=E)

# fit checks
ipad_local = box(-IW/2, IW/2, 0, IH, FL, IPB)
print('frame overlaps iPad mm3', round(frame.intersection(ipad_local, engine=E).volume, 2),
      '| cover overlaps frame mm3', round(cover.intersection(frame, engine=E).volume, 2),
      '| frame', np.round(frame.bounds[1] - frame.bounds[0], 1), '(P2S bed is 256: print in two halves)')

# ---- assembly: frame stands leaning back 15 deg on the base; world x across, y front-to-back, z up
TILT, LIFT = 15, 26
tn, cs = np.tan(np.radians(TILT)), np.cos(np.radians(TILT))
H0 = -(YB - B)                                       # raise so the frame's bottom edge is at 0
to_world = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, H0], [0, 0, 0, 1]], float)
Rm = trimesh.transformations.rotation_matrix(np.radians(-TILT), [1, 0, 0], (0, 0, LIFT))
def place(m): m = m.copy(); m.apply_transform(to_world); m.apply_translation((0, 0, LIFT)); m.apply_transform(Rm); return m
def place_pt(p): return trimesh.transform_points([p], Rm @ trimesh.transformations.translation_matrix((0, 0, LIFT)) @ to_world)[0]
parts = {}
parts['frame'] = (place(frame), '#2b2b2d')
parts['cover'] = (place(cover), '#323235')
parts['ipad'] = (place(box(-IW/2 + LIP, IW/2 - LIP, LIP, IH - LIP, FL - 0.3, FL)), '#141518')
parts['display'] = (place(box(-197/2, 197/2, IH/2 - 74, IH/2 + 74, FL - 0.4, FL - 0.2)), '#2f3a4a')
plug = trimesh.util.concatenate([box(XI - 7, XI + 0.1, PORT - 3.85, PORT + 3.85, 4.6, 5.9), box(XI + 0.1, XI + SLOT - 0.4, PORT - 19, PORT + 5, 2.2, 8.4)])
parts['plug'] = (place(plug), '#e8e8e8')
# base: Ash Gray, behind the frame's lower part, hollow with a removable bottom panel
PW, PH, PD, r = 184, 104, 104, 10
fy = lambda z: (T + PADH) / cs + (z - LIFT) * tn + r / cs + 0.2   # base front seats on the pads
def hull_spheres(centers, rad, sub=3):
    s = trimesh.creation.icosphere(subdivisions=sub, radius=rad)
    return trimesh.convex.convex_hull(np.vstack([s.vertices + np.array(c) for c in centers]))
pts = [(sx*(PW/2 - r), y, z) for sx in (-1, 1) for (y, z) in [(fy(r), r), (fy(PH - r), PH - r), (PD - 10 - r, PH - r), (PD - r, r)]]
base = hull_spheres(pts, r)
inner = hull_spheres(pts, r - 2.5); iv = inner.vertices; low = iv[iv[:, 2] < 30].copy(); low[:, 2] = -5
base = base.difference(trimesh.convex.convex_hull(np.vstack([iv, low])), engine=E)
entry = place_pt((xb, (gy0 + gy1) / 2, T))                                 # cable leaves the cover here
print('screw tip clearance to the iPad mm', round(T + PADH + 0.2 + 2.5 - 8 - IPB, 2), '| pilot floor above the cover front mm', round(T + PADH - 5 - IPB, 2))
# opening in the base's front wall only where the frame hides it: 18 x 10 mm, big enough to pass the USB-A plug
nrm = place_pt((xb, (gy0 + gy1) / 2, T + 1.0)) - entry
win = box(-9, 9, -5, 5, -12, 30); win.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), nrm)); win.apply_translation(entry + nrm * 0)
win.apply_translation((0, 0, max(0.0, LIFT + 1.0 - (entry[2] - 5))))   # keep its lower edge above the frame's bottom edge
base = base.difference(win, engine=E)
screws = []
for (px, py) in PADS:                                                         # clearance holes and the screws, driven from inside the base
    a = place_pt((px, py, T + PADH)); n = place_pt((px, py, T + PADH + 1.0)) - a
    h = trimesh.creation.cylinder(radius=1.5, height=12, sections=24); h.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), n)); h.apply_translation(a + n * 3)
    base = base.difference(h, engine=E)
    sc = trimesh.creation.cylinder(radius=1.3, height=8, sections=16); sc.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), n)); sc.apply_translation(a + n * (4 - 5))
    hd = trimesh.creation.cylinder(radius=2.5, height=2.6, sections=24); hd.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), n)); hd.apply_translation(a + n * (3 + 0.2 + 1.3))
    screws.append(sc); screws.append(hd)
base = base.difference(hull_spheres([(10, y, z) for y in (PD - 24, PD + 8) for z in (-4, 3)], 2.5, 2), engine=E)   # notch out the back
print('base overlaps cover+pads mm3', round(base.intersection(place(cover), engine=E).volume, 2))
parts['base'] = (base, '#7f878e')
parts['switch'] = (box(10, 70, 50, 70, 3, 15), '#7a3b8a')
parts['screws'] = (trimesh.util.concatenate(screws), '#c9a227')
# cable: plug -> down the side groove -> along the bottom groove -> through the cover into the base -> switch; brick cable out the notch
cz = (FL + IPB) / 2
local = [(XI + 3, PORT - 18, cz), ((gx0 + gx1) / 2, PORT - 22, cz), ((gx0 + gx1) / 2, (gy0 + gy1) / 2, cz), (xb, (gy0 + gy1) / 2, cz), (xb, (gy0 + gy1) / 2, T + 1)]
wp = [place_pt(p) for p in local] + [np.array((xb, 45, 12)), np.array((70, 55, 9))]
s = trimesh.creation.icosphere(subdivisions=1, radius=1.75)
parts['cable'] = (trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(wp, wp[1:])]), '#d9482b')
bp = [np.array((10, 60, 9)), np.array((10, 60, 6)), np.array((10, PD - 12, 4)), np.array((10, PD + 30, 4))]
parts['power'] = (trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(bp, bp[1:])]), '#1c1c1e')
b = trimesh.util.concatenate([m for m, _ in parts.values()]).bounds; d = np.round(b[1] - b[0]); print('bbox W x D x H mm', d)

here = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(here, 'viewer-template.html')).read()
t = t.replace('<title>Kitchen Hub Sketch</title>', '<title>Kitchen Hub Full Design</title>')
t = t.replace('<b>Rough proportions only.</b> Drag to turn, scroll to zoom.',
  '<b>Full design.</b> Charcoal frame and cover · Ash Gray base · <span style="color:#d9482b">red = iPad cable</span>, black = power from the brick. Exploded pulls the cover off the back; X-ray sees through the frame and base.')
t = t.replace('251 W × 133 D × 202 H mm (Hub Max: 250 × 101 × 183) · everything inside the base · X-ray shows voice board, 3" driver, amp, power, iPad switch',
  '%d W × %d D × %d H mm · frame 11 mm round the screen, 11.5 deep, every edge rounded · L plug in a slot at the port, cable behind a 1.5 mm inner wall down the side and along the bottom, through a slot in the cover and base into the base at its port-side end, to the Zigbee switch (purple) · base held by 4 BT2.6x8 screws (gold) from inside into pads on the cover · cover-to-frame screws still to place' % tuple(d))
t = t.replace('if(k===\'pod\'||k===\'frame\')', 'if(k===\'base\'||k===\'frame\'||k===\'cover\')')
t = t.replace('<button id="xr" aria-pressed="false">X-ray</button>', '<button id="xr" aria-pressed="false">X-ray</button><button id="ex" aria-pressed="false">Exploded</button><button id="ce">Cable exit</button>')
ex3 = (float(entry[0]), float(entry[2]), float(-entry[1]))
js = '''
document.getElementById('ce').onclick=function(){const xr=document.getElementById('xr');if(xr.getAttribute('aria-pressed')!=='true')xr.click();
  tgt.set(EXX,EXY+g.position.y,EXZ);az=Math.PI+0.55;el=0.32;dist=230;place()};
document.querySelectorAll('button[data-v]').forEach(b=>b.addEventListener('click',()=>{tgt.set(0,0,0);place()}));   // the standard views re-centre
(function(){const keys=Object.keys(DATA),cov=g.children[keys.indexOf('cover')];let on=false;
 document.getElementById('ex').onclick=function(){on=!on;this.setAttribute('aria-pressed',on);
  const a=15*Math.PI/180;cov.position.set(0,on?-60*Math.sin(a):0,on?-60*Math.cos(a):0);place()}})();
'''
js = js.replace('EXX', '%.1f' % ex3[0]).replace('EXY', '%.1f' % ex3[1]).replace('EXZ', '%.1f' % ex3[2])
t = t.replace("bg();size();", "bg();size();" + js)
D = {k: {'color': c, 'v': np.round(m.vertices, 2).ravel().tolist(), 'f': m.faces.ravel().tolist()} for k, (m, c) in parts.items()}
t = t.replace('__DATA__', json.dumps(D, separators=(',', ':')))
open('kitchen-hub-full.html', 'w').write(t); print(len(t) // 1024, 'KB')
frame.export('frame-full.stl'); cover.export('cover-full.stl')
