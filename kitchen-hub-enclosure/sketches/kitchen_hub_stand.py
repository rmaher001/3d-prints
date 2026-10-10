# THROWAWAY sketch: how the stand (the Ash Gray base from ipad_frame_full.py) meets the CURRENT frame and back cover from
# ../ipad_frame.py: frame leaning back 15 deg on the base, base held by 4 BT2.6x8 screws into pads on the cover, the
# cable leaving through the cover notch into the base. Writes kitchen-hub-stand.html into the current folder.
import json, os, runpy, itertools, numpy as np, trimesh
here = os.path.dirname(os.path.abspath(__file__))
_cwd = os.getcwd(); os.chdir(os.path.join(here, '..')); g = runpy.run_path('ipad_frame.py'); os.chdir(_cwd)
E = 'manifold'
frame, cover, box, cyl = g['frame'], g['cover'], g['box'], g['cyl']
IW, IH, FL, T, IPB, YB, B, XI, PORT = (g[k] for k in ('IW', 'IH', 'FL', 'T', 'IPB', 'YB', 'B', 'XI', 'PORT'))
gx0, gx1, gy0, gy1, xb, LIP = g['gx0'], g['gx1'], g['gy0'], g['gy1'], (g['nx0'] + g['nx1']) / 2, 3.0
# pads the base screws into: 12 mm round, 3.5 mm proud of the cover, 2.2 mm pilots 5 mm deep for BT2.6x8 screws
# the base sits flat and flush on the back (no pads, no gap). Its screws go from inside the base through its front wall
# and the cover into the frame's solid bottom border, below the cable channel: clearance holes in the cover, 2.2 mm
# pilots 6 mm deep in the frame, BT2.6x10 screws (tip 1 mm short of the pilot floor).
PADH = 0.0
PADS = [(-60.0, -13.0), (-15.0, -13.0), (40.0, -13.0)]
cover = trimesh.boolean.difference([cover] + [cyl(px, py, 1.5, IPB - 0.1, T + 0.1) for px, py in PADS], engine=E)
frame = trimesh.boolean.difference([frame] + [cyl(px, py, 1.1, IPB - 6, IPB + 0.01) for px, py in PADS], engine=E)
# French cleat near the top of the base, as a keyhole: a separate printed bar, its underside sloping down toward the back
# at 45 deg, held to the cover by 4 countersunk BT2.6x8 screws driven from the cover's inner face (heads flush, the iPad
# lies on them). The base's pocket opens only on its front face (hidden behind the cover), closed at the top so nothing
# collects there: the bar goes in 8 mm high and drops onto the hook. The bottom screws stop it lifting back out.
CY0, CY1, CD, CC, CX, DROP = 36.0, 50.0, 6.0, 0.3, 78.0, 8.0
def cleat(c=0.0, top=None):
    y1 = CY1 + c if top is None else top
    return trimesh.convex.convex_hull(np.array([[x, y, z] for x in (-CX - c, CX + c) for y, z in
        ((CY0 + CD - c * 0.41, T - 0.01), (y1, T - 0.01), (y1, T + CD + c), (CY0 - c * 2.41, T + CD + c))]))
CSX = (-65.0, -25.0, 25.0, 65.0); CSY = (CY0 + CD + CY1) / 2          # bar screws, clear of the cover split at x = -45
bar = trimesh.boolean.difference([cleat()] + [cyl(x, CSY, 1.1, T + 0.5, T + CD + 0.1) for x in CSX], engine=E)
csk = []
for x in CSX:                                      # through the cover, 90 deg countersink on its inner (iPad) face
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda rr, z: np.c_[x + rr * np.cos(a), CSY + rr * np.sin(a), np.full(40, z)]
    csk.append(trimesh.convex.convex_hull(np.vstack([ring(2.8, IPB - 0.5), ring(2.8, IPB), ring(1.4, IPB + 1.4), ring(1.4, T + 0.5)])))
cover = trimesh.boolean.difference([cover] + csk, engine=E)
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
parts['bar'] = (place(bar), '#5a5d63')
parts['ipad'] = (place(box(-IW/2 + LIP, IW/2 - LIP, LIP, IH - LIP, FL - 0.3, FL)), '#141518')
parts['display'] = (place(box(-197/2, 197/2, IH/2 - 74, IH/2 + 74, FL - 0.4, FL - 0.2)), '#2f3a4a')
plug = g['plug']
parts['plug'] = (place(plug), '#e8e8e8')
# base: Ash Gray, behind the frame's lower part, hollow with a removable bottom panel
PW, PH, PD, r = 184, 104, 104, 10
fy = lambda z: T / cs + (z - LIFT) * tn           # sphere centres on the back plane; the front is cut flat there below
def hull_spheres(centers, rad, sub=3):
    s = trimesh.creation.icosphere(subdivisions=sub, radius=rad)
    return trimesh.convex.convex_hull(np.vstack([s.vertices + np.array(c) for c in centers]))
pts = [(sx*(PW/2 - r), y, z) for sx in (-1, 1) for (y, z) in [(fy(r), r), (fy(PH - r), PH - r), (PD - 10 - r, PH - r), (PD - r, r)]]
base = hull_spheres(pts, r)
pin = [(x, y + r if i % 4 < 2 else y, z) for i, (x, y, z) in enumerate(pts)]   # front wall 2.5 thick behind the flat face
inner = hull_spheres(pin, r - 2.5); iv = inner.vertices; low = iv[iv[:, 2] < 30].copy(); low[:, 2] = -5
base = base.difference(trimesh.convex.convex_hull(np.vstack([iv, low])), engine=E)
base = base.difference(place(box(-600, 600, -600, 600, -400, T)), engine=E)   # flat front, sharp edges, flush on the back
# solid block round the cleat pocket inside the hollow base, then the pocket itself, open at the base's top
block = place(box(-CX - 5, CX + 5, CY0 - 9, 200, T + 0.5, T + CD + 5)).intersection(hull_spheres(pts, r - 0.5), engine=E)
base = trimesh.boolean.union([base, block], engine=E)   # inside the walls by 0.5 so no faces coincide
base = base.difference(place(cleat(CC, top=CY1 + DROP + CC)), engine=E)   # keyhole: open only at the front, closed on top
entry = place_pt((xb, (gy0 + gy1) / 2, T))                                 # cable leaves the cover here
print('xb', round(xb, 1), '| screw tip at', round(T + 2.5 - 10, 2), 'from the front; pilot floor at', round(IPB - 6, 2))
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
    sc = trimesh.creation.cylinder(radius=1.3, height=10, sections=16); sc.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), n)); sc.apply_translation(a + n * (2.5 - 5))
    hd = trimesh.creation.cylinder(radius=2.5, height=2.6, sections=24); hd.apply_transform(trimesh.geometry.align_vectors((0, 0, 1), n)); hd.apply_translation(a + n * (2.5 + 1.3))
    screws.append(sc); screws.append(hd)
base = base.difference(hull_spheres([(10, y, z) for y in (PD - 24, PD + 8) for z in (-4, 3)], 2.5, 2), engine=E)   # notch out the back
print('base top in frame y', round((PH - LIFT) / cs - H0, 1), '| pocket roof', round((PH - LIFT) / cs - H0 - (CY1 + DROP + CC), 1), 'mm | bar clears the hook going in by', round(CY0 + DROP - (CY0 + CD + CC), 1), 'mm', '| base overlaps frame mm3', round(base.intersection(place(frame), engine=E).volume, 2), '| base overlaps cover mm3', round(base.intersection(place(cover), engine=E).volume, 2))
parts['base'] = (base, '#7f878e')
parts['switch'] = (box(10, 70, 50, 70, 3, 15), '#7a3b8a')
parts['screws'] = (trimesh.util.concatenate(screws), '#c9a227')
# cable: plug -> down the side groove -> along the bottom groove -> through the cover into the base -> switch; brick cable out the notch
local = [tuple(p) for p in g['cable_pts'][:-1]] + [(xb, (gy0 + gy1) / 2, T + 1.5)]
wp = [place_pt(p) for p in local] + [np.array((xb, 45, 12)), np.array((70, 55, 9))]
s = trimesh.creation.icosphere(subdivisions=1, radius=2.5)
parts['cable'] = (trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(wp, wp[1:])]), '#d9482b')
bp = [np.array((10, 60, 9)), np.array((10, 60, 6)), np.array((10, PD - 12, 4)), np.array((10, PD + 30, 4))]
parts['power'] = (trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices + a, s.vertices + b])) for a, b in zip(bp, bp[1:])]), '#1c1c1e')
b = trimesh.util.concatenate([m for m, _ in parts.values()]).bounds; d = np.round(b[1] - b[0]); print('bbox W x D x H mm', d)

here = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(here, 'viewer-template.html')).read()
t = t.replace('<title>Kitchen Hub Sketch</title>', '<title>Kitchen Hub Stand</title>')
t = t.replace('<b>Rough proportions only.</b> Drag to turn, scroll to zoom.',
  '<b>Full design.</b> Charcoal frame and cover · Ash Gray base · <span style="color:#d9482b">red = iPad cable</span>, black = power from the brick. Exploded pulls the cover off the back; X-ray sees through the frame and base.')
t = t.replace('251 W × 133 D × 202 H mm (Hub Max: 250 × 101 × 183) · everything inside the base · X-ray shows voice board, 3" driver, amp, power, iPad switch',
  '%d W × %d D × %d H mm · current frame (18.8 mm border, 11.8 deep, front edge rounded 4 mm) and back cover · L plug in its slot, 5 mm cable down the side, along the bottom, up the ramp and out through the cover notch into the base, to the Zigbee switch (purple) · base flat and flush on the back · near the top of the base a French cleat: a bar screwed to the cover (4 countersunk screws from inside) goes into a keyhole pocket and drops onto its hook, so the top cannot be pulled forward; the pocket is closed on top, nothing collects there · 3 M3 screws (gold) into heat-set inserts at the bottom stop it lifting off' % tuple(d))
t = t.replace('if(k===\'pod\'||k===\'frame\')', 'if(k===\'base\'||k===\'frame\'||k===\'cover\')')
t = t.replace('<button id="xr" aria-pressed="false">X-ray</button>', '<button id="xr" aria-pressed="false">X-ray</button><button id="ex" aria-pressed="false">Exploded</button><button id="ce">Cable exit</button><button id="cl">Cleat</button>')
ex3 = (float(entry[0]), float(entry[2]), float(-entry[1]))
js = '''
document.getElementById('ce').onclick=function(){const xr=document.getElementById('xr');if(xr.getAttribute('aria-pressed')!=='true')xr.click();
  tgt.set(EXX,EXY+g.position.y,EXZ);az=Math.PI+0.55;el=0.32;dist=230;place()};
document.querySelectorAll('button[data-v]').forEach(b=>b.addEventListener('click',()=>{tgt.set(0,0,0);place()}));   // the standard views re-centre
(function(){const keys=Object.keys(DATA),cov=g.children[keys.indexOf('cover')];let on=false;
 document.getElementById('ex').onclick=function(){on=!on;this.setAttribute('aria-pressed',on);
  const a=15*Math.PI/180;cov.position.set(0,on?-60*Math.sin(a):0,on?-60*Math.cos(a):0);place()}})();
'''
cp = place_pt((0, (CY0 + CY1) / 2, T + CD / 2)); cl3 = (float(cp[0]), float(cp[2]), float(-cp[1]))
js += '''
document.getElementById('cl').onclick=function(){const xr=document.getElementById('xr');if(xr.getAttribute('aria-pressed')!=='true')xr.click();
  tgt.set(CLX,CLY+g.position.y,CLZ);az=Math.PI/2;el=0.08;dist=110;place()};
'''.replace('CLX', '%.1f' % cl3[0]).replace('CLY', '%.1f' % cl3[1]).replace('CLZ', '%.1f' % cl3[2])
js = js.replace('EXX', '%.1f' % ex3[0]).replace('EXY', '%.1f' % ex3[1]).replace('EXZ', '%.1f' % ex3[2])
t = t.replace("bg();size();", "bg();size();" + js)
D = {k: {'color': c, 'v': np.round(m.vertices, 2).ravel().tolist(), 'f': m.faces.ravel().tolist()} for k, (m, c) in parts.items()}
t = t.replace('__DATA__', json.dumps(D, separators=(',', ':')))
open('kitchen-hub-stand.html', 'w').write(t); print(len(t) // 1024, 'KB')
frame.export('frame-full.stl'); cover.export('cover-full.stl')
