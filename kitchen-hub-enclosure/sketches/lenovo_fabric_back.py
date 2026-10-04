# THROWAWAY sketch: the Hub Max sketch (iPad v3 look) with the Lenovo Tab Plus Gen 2 in a charcoal frame.
# Tablet right way up: mics on the top edge (pinholes in the frame), USB-C plug inside the frame at the
# top-left, cable down inside the left border into the base. Frame back covers the round speaker unit.
import json, itertools, numpy as np, trimesh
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
TILT=15; LIFT=28
TW,TH,TT=278.8,181.1,6.8          # Lenovo (PSREF); speaker unit to 22.7 mm total
BS,BT=10,6; W,H,T=TW+2*BS,TH+2*BT,12   # frame: 10 mm sides (plug), 6 mm top/bottom, 12 mm deep at the edges
TB=26                               # depth of the back bulge that covers the round speaker unit
tn=np.tan(np.radians(TILT)); cs=np.cos(np.radians(TILT))
back_y=lambda z: T/cs+(z-LIFT)*tn
pivot=np.array((0,0,LIFT)); Rm=trimesh.transformations.rotation_matrix(np.radians(-TILT),[1,0,0],pivot)
def place(m): m=m.copy(); m.apply_translation(pivot); m.apply_transform(Rm); return m
parts={}
ring=ycyl(76,TB,(0,TB/2,H/2),128).difference(ycyl(70,TB+2,(0,TB/2,H/2),128),engine='manifold')   # open charcoal ring around the speaker
frame=trimesh.boolean.union([slab(W,T,H,6,1.5,(0,T/2,H/2)),ring],engine='manifold')
# fine slots in the short sides, in line with the Lenovo's side speakers
slots=[trimesh.creation.box((5,7,1.6)).apply_translation((sx*(W/2-1.5),T/2,z)) for sx in (-1,1) for z in np.arange(45,150,6)]
frame=frame.difference(trimesh.boolean.union(slots,engine='manifold'),engine='manifold')
for k,(m,c) in {'frame':(frame,'#2b2b2d'),
                'tablet':(slab(TW,1.0,TH,10,0.4,(0,-0.3,H/2)),'#141518'),
                'display':(slab(262,1.0,164,2,0.3,(0,-0.6,H/2)),'#2f3a4a'),
                'speaker':(ycyl(72,16,(0,1+TT+8,H/2)),'#a7a9ac'),
                'grille':(ycyl(70.5,1.2,(0,TB-1.4,H/2),128),'#7c7e80'),   # grey heather fabric across the ring
                'plug':(trimesh.creation.box((7,8,10)).apply_translation((-TW/2-4,5.5,H-BT-14)),'#55575c')}.items():
    parts[k]=(place(m),c)
for i,x in enumerate((32,-47)):   # mic pinholes in the top border (Lenovo mics, right way up)
    h=trimesh.creation.cylinder(radius=0.9,height=1.0,sections=16); h.apply_transform(trimesh.transformations.rotation_matrix(0,[1,0,0]))
    h.apply_translation((x,3.5,H-0.45)); parts['mic%d'%i]=(place(h),'#9a9ca3')
# Hub Max base, narrower than the screen, behind its lower part
ring_top=place(ycyl(76,TB,(0,TB/2,H/2),128)).bounds[1][2]
PW,PD,r=200,136,8; PH=ring_top+6      # base rises just above the speaker grille so none of it shows from behind
TOPD=44                               # slim top: depth behind the frame back at the top of the base
fy=lambda z: T/cs+(z-LIFT)*tn+r/cs+0.8          # base front sits against the frame back
pod=hull_spheres([(sx*(PW/2-r),y,z) for sx in (-1,1) for (y,z) in [(fy(r),r),(fy(PH-r),PH-r),(fy(PH-r)+TOPD,PH-r),(PD-r,r)]],r)
pod=pod.difference(place(ycyl(77.5,TB+2,(0,TB/2+1,H/2),128)),engine='manifold')   # round pocket the speaker cover nests in
inner=hull_spheres([(sx*(PW/2-r),y,z) for sx in (-1,1) for (y,z) in [(fy(r),r),(fy(PH-r),PH-r),(fy(PH-r)+TOPD,PH-r),(PD-r,r)]],r-3)
chan=place(ycyl(70,300,(0,TB+150,H/2),128)).intersection(inner,engine='manifold')   # sound channel to the base's back, behind its fabric
pod=pod.difference(chan,engine='manifold')
parts['pod']=(pod,'#7c7e80')
s=trimesh.creation.icosphere(subdivisions=1,radius=2.2)
pl=parts['plug'][0].centroid
lo=place(trimesh.creation.box((1,1,1)).apply_translation((-TW/2-4,5,BT/2))).centroid; mid=place(trimesh.creation.box((1,1,1)).apply_translation((-PW/2+30,5,BT/2))).centroid
cab=[tuple(pl),tuple(lo),tuple(mid),(-PW/2+30,60,10),(-PW/2+30,PD+6,10)]
parts['cable']=(trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices+np.array(a),s.vertices+np.array(b)])) for a,b in zip(cab,cab[1:])]),'#222327')
parts['weight']=(trimesh.creation.box((170,80,8)).apply_translation((0,80,8)),'#5a5f66')
b=trimesh.util.concatenate([m for m,_ in parts.values()]).bounds; d=np.round(b[1]-b[0]); print('bbox W x D x H mm',d)
json.dump({k:{'color':c,'v':np.round(m.vertices,2).ravel().tolist(),'f':m.faces.ravel().tolist()} for k,(m,c) in parts.items()},open('sketch15.json','w'))
t=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'viewer-template.html')).read()
t=t.replace('<title>Kitchen Hub Sketch</title>','<title>Kitchen Hub Lenovo Fabric Back</title>')
t=t.replace('251 W × 133 D × 202 H mm (Hub Max: 250 × 101 × 183) · everything inside the base · X-ray shows voice board, 3" driver, amp, power, iPad switch',
  '%d W × %d D × %d H mm (Hub Max: 250 × 101 × 183) · Lenovo Tab Plus Gen 2 in a charcoal frame 12 mm deep, bezel 6 mm top/bottom and 10 mm sides · speaker behind a fabric-faced round grille, sound out through the fabric back of the base and side slots · mic pinholes in the top border · X-ray: plug at the top left, cable down the left border and along the bottom border into the base, steel plate'%tuple(d))
t=t.replace("roughness:k==='screen'?.25:.7","roughness:k==='display'?.25:(k==='pod'?1:.6)")
t=t.replace('__DATA__',open('sketch15.json').read())
open('kitchen-hub-lenovo-fabric.html','w').write(t); print(len(t)//1024,'KB')
