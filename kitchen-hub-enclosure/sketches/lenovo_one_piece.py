# THROWAWAY sketch: open-back version. Lenovo Tab Plus Gen 2 in a thin charcoal edge frame (bezel + edges +
# a narrow back lip; the plug and cable hide in the border), leaning on a curved saddle on a low,
# weighted grey-heather plinth (the ring stays folded). The round JBL unit and ring stay in view; nothing covers the speakers.
# Ring hinge position and travel are approximations; the real ones come from the tablet in hand.
import json, os, itertools, numpy as np, trimesh
def hull_spheres(centers, r, sub=3):
    s=trimesh.creation.icosphere(subdivisions=sub,radius=r)
    return trimesh.convex.convex_hull(np.vstack([s.vertices+np.array(c) for c in centers]))
def slab(w,t,h,r,edge,c):
    pts=[]
    for sx,sz in itertools.product((-1,1),repeat=2):
        cx,cz=sx*(w/2-r),sz*(h/2-r)
        for a in np.linspace(0,np.pi/2,10):
            for y in (-t/2+edge,t/2-edge): pts.append((cx+sx*(r-edge)*np.cos(a)+c[0],y+c[1],cz+sz*(r-edge)*np.sin(a)+c[2]))
    return hull_spheres(pts,edge,2)
def ycyl(r,l,c,sec=96):
    m=trimesh.creation.cylinder(radius=r,height=l,sections=sec)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); m.apply_translation(c); return m
TILT=15
TW,TH,TT=278.8,181.1,6.8               # Lenovo (PSREF); speaker unit to 22.7 mm total
BS,BT=10,6; W,H=TW+2*BS,TH+2*BT        # bezel: 10 mm sides (plug), 6 mm top/bottom
FL=1.5; T=TT+2*FL                      # frame wraps the edges with a 1.5 mm lip front and back
PLH,PLW,PLD=30,236,150                 # plinth height, width, depth
LIFT=PLH                               # frame stands on the plinth's top
tn=np.tan(np.radians(TILT)); cs=np.cos(np.radians(TILT))
pivot=np.array((0,0,LIFT)); Rm=trimesh.transformations.rotation_matrix(np.radians(-TILT),[1,0,0],pivot)
def place(m): m=m.copy(); m.apply_translation(pivot); m.apply_transform(Rm); return m
parts={}
outer=slab(W,T,H,6,1.5,(0,T/2,H/2))
window=slab(TW-2*3,T+4,TH-2*3,8,0.5,(0,T/2,H/2))            # open front (screen) and open back, 3 mm lip over the tablet edge
tabcav=slab(TW+0.6,TT+0.4,TH+0.6,10,0.5,(0,FL+TT/2,H/2))      # pocket the tablet sits in
frame=outer.difference(trimesh.boolean.union([window,tabcav],engine='manifold'),engine='manifold')
slots=[trimesh.creation.box((5,T-2,1.6)).apply_translation((sx*(W/2-1.5),T/2,z)) for sx in (-1,1) for z in np.arange(45,150,6)]
frame=frame.difference(trimesh.boolean.union(slots,engine='manifold'),engine='manifold')
TC=H/2                                   # tablet centre height in frame coords
yb=FL+TT                                 # tablet back face (frame coords)
# split: a separate front bezel (comes off, held by magnets) and the back part, which is one piece with the plinth
front=trimesh.creation.box((W+20,FL+0.5+10,H+20)).apply_translation((0,(FL+0.5)/2-5,H/2))
bezel=frame.intersection(front,engine='manifold'); back=frame.difference(front,engine='manifold')
parts['bezel']=(place(bezel),'#2b2b2d')
parts['tablet']=(place(slab(TW,TT,TH,10,1.5,(0,FL+TT/2,TC))),'#e7e7e8')
parts['display']=(place(slab(262,0.6,164,2,0.3,(0,FL-0.2,TC))),'#2f3a4a')
parts['grille']=(place(ycyl(52,15.9,(0,yb+7.95,TC),128)),'#b9babc')
parts['unit']=(place(ycyl(64,13,(0,yb+6.5,TC),128)),'#a3a5a8')
parts['plug']=(place(trimesh.creation.box((7,6,10)).apply_translation((-TW/2-4.2,T/2,H-BT-14))),'#55575c')   # right-angle plug, ~6 mm thick, inside the border
for i,x in enumerate((32,-47)):
    h=trimesh.creation.cylinder(radius=0.9,height=1.0,sections=16); h.apply_translation((x,FL+TT/2,H-0.45)); parts['mic%d'%i]=(place(h),'#9a9ca3')
# ring kickstand stays folded flat around the unit (in view); the tablet leans back onto a curved saddle on
# the plinth that cups the bottom of the round unit
ring=ycyl(72,9,(0,yb+4.5,TC),128).difference(ycyl(64.5,12,(0,yb+4.5,TC),128),engine='manifold')
parts['ring']=(place(ring),'#c9cbce')
plinth=hull_spheres([(sx*(PLW/2-6),y,z) for sx in (-1,1) for y in (-12+6,PLD-12-6) for z in (6,PLH-6)],6)
ledge=trimesh.creation.box((PLW+4,T+4,4)).apply_translation((0,T/2-1,PLH))   # shallow seat for the frame's bottom edge
plinth=plinth.difference(ledge,engine='manifold')
unit_env=place(ycyl(72.6,60,(0,yb+30,TC),384))                               # ring + unit envelope, along the tablet normal
ring_low=place(ring).bounds[0][2]
SH=ring_low-PLH+14
saddle=hull_spheres([(sx*42,y,z) for sx in (-1,1) for y in (yb+6,yb+40) for z in (PLH-2,PLH+SH-4)],4)   # rounded block, then cupped to the unit
saddle=saddle.difference(unit_env,engine='manifold').difference(place(trimesh.creation.box((W+10,T+0.6,H+10)).apply_translation((0,T/2,H/2))),engine='manifold')
# back spine: a solid wedge under the round unit across the plinth, plus two tapered side ribs, tying the
# frame's back part to the plinth so the whole body is one glued part (no screws)
gw=place(hull_spheres([(sx*(PLW/2-14),y,z) for sx in (-1,1) for (y,z) in [(T+1,-12),(T+1,20),(T+34,-12)]],2))
ribs=[place(hull_spheres([(sx*xx,y,z) for xx in (80,104) for (y,z) in [(T+1,-12),(T+1,96),(T+30,-12)]],2)) for sx in (-1,1)]
tabbox=place(trimesh.creation.box((W+10,T+0.6,H+10)).apply_translation((0,T/2,H/2)))
above=trimesh.creation.box((600,600,400)).apply_translation((0,0,200+PLH-2))   # nothing below the plinth top
spine=[pc.difference(unit_env,engine='manifold').difference(tabbox,engine='manifold').intersection(above,engine='manifold') for pc in [gw]+ribs]
# hollow plinth, filled with sand or steel shot through a capped hole underneath
cav=hull_spheres([(sx*(PLW/2-12),y,z) for sx in (-1,1) for y in (-12+12,PLD-12-12) for z in (8,PLH-8)],3)
plinth=trimesh.boolean.union([plinth,saddle],engine='manifold').difference(cav,engine='manifold')
parts['pod']=(plinth,'#7c7e80')
parts['body']=(trimesh.util.concatenate([place(back)]+spine),'#2b2b2d')   # glued into one body; drawn as its pieces
fill=cav.intersection(trimesh.creation.box((600,600,2*(PLH-12))),engine='manifold')
parts['fill']=(fill,'#b9a27a')
s=trimesh.creation.icosphere(subdivisions=1,radius=2.2)
pl=parts['plug'][0].centroid
c1=place(trimesh.creation.box((1,1,1)).apply_translation((-TW/2-4,FL+TT/2,BT/2))).centroid
c2=place(trimesh.creation.box((1,1,1)).apply_translation((-PLW/2+40,FL+TT/2,BT/2))).centroid
cab=[tuple(pl),tuple(c1),tuple(c2),(-PLW/2+40,c2[1],12),(-PLW/2+40,PLD-12+8,12)]
parts['cable']=(trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices+np.array(a),s.vertices+np.array(b)])) for a,b in zip(cab,cab[1:])]),'#222327')
b=trimesh.util.concatenate([m for m,_ in parts.values()]).bounds; d=np.round(b[1]-b[0]); print('bbox W x D x H mm',d)
json.dump({k:{'color':c,'v':np.round(m.vertices,2).ravel().tolist(),'f':m.faces.ravel().tolist()} for k,(m,c) in parts.items()},open('sketch17.json','w'))
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'viewer-template.html')).read()
t=t.replace('<title>Kitchen Hub Sketch</title>','<title>Kitchen Hub Lenovo One Piece</title>')
t=t.replace('251 W × 133 D × 202 H mm (Hub Max: 250 × 101 × 183) · everything inside the base · X-ray shows voice board, 3" driver, amp, power, iPad switch',
  '%d W × %d D × %d H mm · one glued body: frame back + back spine + plinth (no screws) · magnetic front bezel lifts off to insert the tablet · back open, JBL unit in view, resting in a saddle · X-ray: hollow plinth filled with sand or steel shot, plug and cable in the border'%tuple(d))
t=t.replace("roughness:k==='screen'?.25:.7","roughness:k==='display'?.25:(k==='pod'?1:(k==='ring'?.3:.6))")
t=t.replace("if(k==='pod'||k==='frame')","if(k==='pod'||k==='frame'||k==='body'||k==='bezel')")
t=t.replace('__DATA__',open('sketch17.json').read())
open('kitchen-hub-lenovo-onepiece.html','w').write(t); print(len(t)//1024,'KB')
