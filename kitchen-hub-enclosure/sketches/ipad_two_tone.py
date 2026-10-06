# THROWAWAY sketch: iPad 6 kitchen hub, current plan. Slim frame around the iPad (Lightning plug hidden in the
# port-side border, home button left reachable), small Hub Max-style base holding only the Zigbee USB switch,
# power brick outside at the outlet. Viewer switches between two-tone wood colour schemes.
# iPad 6 size from Apple (240 x 169.5 x 7.5 mm); port and button positions to be measured.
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
TILT=15; LIFT=26
IW,IH,IT=240,169.5,7.5
BS,BT=12,8; W,H=IW+2*BS,IH+2*BT      # 12 mm side borders (Lightning plug on one side, matched on the other), 8 mm top/bottom: with the lips (3 sides, 7 top/bottom) the visible frame is 15 mm all round
T=12                                   # frame depth: iPad 7.5 + front lip + back wall
tn=np.tan(np.radians(TILT)); cs=np.cos(np.radians(TILT))
pivot=np.array((0,0,LIFT)); Rm=trimesh.transformations.rotation_matrix(np.radians(-TILT),[1,0,0],pivot)
def place(m): m=m.copy(); m.apply_translation(pivot); m.apply_transform(Rm); return m
parts={}
parts['frame']=(place(slab(W,T,H,6,1.5,(0,T/2,H/2))),'#2b2b2d')
parts['ipad']=(place(slab(IW-6,0.8,IH-14,9,0.3,(0,-0.3,H/2))),'#141518')   # frame lip: 3 mm over the sides (home button), 7 mm over the top and bottom
parts['display']=(place(slab(197,0.8,148,2,0.3,(0,-0.6,H/2))),'#2f3a4a')
hb=trimesh.creation.cylinder(radius=5.5,height=0.8,sections=48); hb.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); hb.apply_translation((IW/2-3-11,-0.75,H/2))
parts['button']=(place(hb),'#1d1e21')
parts['plug']=(place(trimesh.creation.box((7,6,10)).apply_translation((IW/2+4,T/2,H/2))),'#55575c')
# small Hub Max base: narrower than the frame, behind its lower part; holds only the Zigbee USB switch
PW,PH,PD,r=184,104,104,10
fy=lambda z: T/cs+(z-LIFT)*tn+r/cs+0.8
base=hull_spheres([(sx*(PW/2-r),y,z) for sx in (-1,1) for (y,z) in [(fy(r),r),(fy(PH-r),PH-r),(PD-10-r,PH-r),(PD-r,r)]],r)
# cable exit: with the bottom panel removable, the plug goes in from below, so the back only needs a 5 mm notch at its
# bottom edge, open downwards; the bottom panel closes it under the cable
EX,EZ=10,3
slot=hull_spheres([(EX,y,z) for y in (PD-24,PD+8) for z in (-4,EZ+2.5-2.5)],2.5,2)
base=base.difference(slot,engine='manifold')
# hollow base, open underneath; a removable 3 mm bottom panel closes it (4 screws into brass inserts, rubber feet on it)
pts=[(sx*(PW/2-r),y,z) for sx in (-1,1) for (y,z) in [(fy(r),r),(fy(PH-r),PH-r),(PD-10-r,PH-r),(PD-r,r)]]
inner=hull_spheres(pts,r-2.5)
iv=inner.vertices; low=iv[iv[:,2]<30].copy(); low[:,2]=-5
cavity=trimesh.convex.convex_hull(np.vstack([iv,low]))                        # inner volume, extended out through the bottom
base=base.difference(cavity,engine='manifold')
panel=cavity.intersection(trimesh.creation.box((600,600,3)).apply_translation((0,0,1.5)),engine='manifold')   # fills the opening, flush with the bottom
panel.apply_translation(-panel.centroid); panel.apply_scale([0.996,0.994,1]); panel.apply_translation(cavity.intersection(trimesh.creation.box((600,600,3)).apply_translation((0,0,1.5)),engine='manifold').centroid)
print('check: switch/base overlap mm3',round(base.intersection(parts['switch'][0] if 'switch' in parts else trimesh.creation.box((60,20,12)).apply_translation((40,60,12)),engine='manifold').volume,1),
      '| panel/base overlap mm3',round(base.intersection(panel,engine='manifold').volume,2),'| shell cm3',round(base.volume/1000,1))
parts['panel']=(panel,'#4a4846')
pb=panel.bounds
for i,(sx,sy) in enumerate(itertools.product((-1,1),repeat=2)):
    cx=sx*(PW/2-22); cy=(pb[0][1]+pb[1][1])/2+sy*((pb[1][1]-pb[0][1])/2-14)
    sc=trimesh.creation.cylinder(radius=1.6,height=10,sections=16); sc.apply_translation((cx,cy,5)); parts['screw%d'%i]=(sc,'#b8a36a')
    ft=trimesh.creation.cylinder(radius=8,height=2,sections=32); ft.apply_translation((sx*(PW/2-30),cy,-1)); parts['foot%d'%i]=(ft,'#1a1a1a')
parts['pod']=(base,'#8a8783')
# accent band in the frame's tone, printed in the same job with the AMS (a 5 mm band a third of the way up)
AZ=PH*0.32
band=base.intersection(trimesh.creation.box((600,600,5)).apply_translation((0,0,AZ)),engine='manifold')
band.apply_translation(-band.centroid); band.apply_scale([1.006,1.012,1.0]); band.apply_translation(base.intersection(trimesh.creation.box((600,600,5)).apply_translation((0,0,AZ)),engine='manifold').centroid)
parts['accent']=(band,'#2b2b2d')
parts['switch']=(trimesh.creation.box((60,20,12)).apply_translation((40,60,12)),'#7a3b8a')
s=trimesh.creation.icosphere(subdivisions=1,radius=2.2)
pl=parts['plug'][0].centroid
c1=place(trimesh.creation.box((1,1,1)).apply_translation((IW/2+4,T/2,BT/2))).centroid
c2=place(trimesh.creation.box((1,1,1)).apply_translation((PW/2-20,T/2,BT/2))).centroid
cab=[tuple(pl),tuple(c1),tuple(c2),(PW/2-20,45,12),(70,60,12),(EX,60,12),(EX,PD-12,EZ+2),(EX,PD+10,EZ+2)]
parts['cable']=(trimesh.util.concatenate([trimesh.convex.convex_hull(np.vstack([s.vertices+np.array(a),s.vertices+np.array(b)])) for a,b in zip(cab,cab[1:])]),'#222327')
b=trimesh.util.concatenate([m for m,_ in parts.values()]).bounds; d=np.round(b[1]-b[0]); print('bbox W x D x H mm',d)
here=os.path.dirname(os.path.abspath(__file__))
t=open(os.path.join(here,'viewer-template.html')).read()
t=t.replace('<title>Kitchen Hub Sketch</title>','<title>Kitchen Hub Two Tone</title>')
t=t.replace('251 W × 133 D × 202 H mm (Hub Max: 250 × 101 × 183) · everything inside the base · X-ray shows voice board, 3" driver, amp, power, iPad switch',
  '%d W × %d D × %d H mm (Hub Max: 250 × 101 × 183) · iPad 6 in a slim frame, home button reachable · small base, brick at the outlet · charcoal frame (echoes the dark upper cabinets); base A: light grey matte with fuzzy skin, B: brushed-metal grey, C: gunmetal (Iron Gray Metallic), D: light frame over a grey base like the Chalk Hub Max, or your Chalk Hub Max colours; shown on a speckled grey counter · 5 mm cable notch at the bottom of the back · removable bottom panel (4 screws, rubber feet) for access · X-ray: Lightning plug in the border, cable, Zigbee USB switch'%tuple(d))
# colour schemes with a procedural wood grain on the frame and base
schemes='''<div class="schemes" style="position:absolute;top:2.6rem;left:16px;display:flex;gap:.4rem;flex-wrap:wrap">
<button data-s="0" aria-pressed="true">A · Light grey base</button><button data-s="1">B · Brushed metal base</button><button data-s="2">C · Gunmetal base</button><button data-s="3">D · Light frame, grey base (Hub Max Chalk style)</button><button data-s="4">Your Chalk Hub Max colours</button></div>'''
t=t.replace('<div class="bar">',schemes+'\n  <div class="bar">')
js='''
const SCHEMES=[{frame:{c:'#2b2b2d'},pod:{c:'#a9abad',fuzzy:true},band:false},     // A: Bambu PLA Matte Ash Gray, fuzzy skin
               {frame:{c:'#2b2b2d'},pod:{c:'#9a9ea3',metal:true},band:false},     // B: metal-finish grey PLA
               {frame:{c:'#2b2b2d'},pod:{c:'#54585a',metal:true},band:false},     // C: Bambu PLA Metal Iron Gray Metallic (filamentcolors #4349)
               {frame:{c:'#e2ddd2'},pod:{c:'#a9abad',fuzzy:true},band:false},     // D: warm off-white matte frame (between Bambu PLA Matte Ivory White and Bone White) over an Ash Gray base
               {frame:{c:'#2b2b2d'},pod:{c:'#b3b2ae',fabric:true},band:false}];   // reference: Chalk fabric colour
function fuzz(hex){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle=hex;g.fillRect(0,0,256,256);
  for(let i=0;i<9000;i++){const v=Math.random()*.14-.07;g.fillStyle=v>0?`rgba(255,255,255,${v})`:`rgba(0,0,0,${-v})`;g.fillRect(Math.random()*256,Math.random()*256,1.5,1.5)}
  const tx=new THREE.CanvasTexture(c);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(5,5);return tx}
function brushed(hex){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle=hex;g.fillRect(0,0,256,256);
  for(let y=0;y<256;y++){const v=Math.random()*.12-.06;g.fillStyle=v>0?`rgba(255,255,255,${v})`:`rgba(0,0,0,${-v})`;g.fillRect(0,y,256,1)}
  const tx=new THREE.CanvasTexture(c);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(2,2);return tx}
// the counter: mid-grey quartz with black and white flecks (colour sampled from Richard's kitchen photos)
(function(){const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');x.fillStyle='#929497';x.fillRect(0,0,512,512);
  for(let i=0;i<2600;i++){const d=Math.random()<.55;x.fillStyle=d?'rgba(30,32,36,.85)':'rgba(255,255,255,.8)';const r=Math.random()*1.8+.4;x.beginPath();x.arc(Math.random()*512,Math.random()*512,r,0,7);x.fill()}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(3,2);
  const pl=new THREE.Mesh(new THREE.PlaneGeometry(900,600),new THREE.MeshStandardMaterial({map:t,roughness:.35,metalness:0}));pl.rotation.x=-Math.PI/2;pl.position.set(0,-2.2,-60);g.add(pl)})();
function weave(hex){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle=hex;g.fillRect(0,0,256,256);
  for(let y=0;y<256;y+=2)for(let x=0;x<256;x+=2){const v=Math.random()*.16-.08+(((x+y)>>1)%2?.03:-.03);g.fillStyle=v>0?`rgba(255,255,255,${v})`:`rgba(0,0,0,${-v})`;g.fillRect(x,y,2,2)}
  const tx=new THREE.CanvasTexture(c);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(6,6);return tx}
function grain(hex){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle=hex;g.fillRect(0,0,512,512);
  for(let i=0;i<160;i++){const y=Math.random()*512,a=Math.random()*.10+.03,dark=Math.random()<.6;g.strokeStyle=dark?`rgba(0,0,0,${a})`:`rgba(255,255,255,${a*.7})`;
  g.lineWidth=Math.random()*2.2+.4;g.beginPath();g.moveTo(0,y);for(let x=0;x<=512;x+=32)g.lineTo(x,y+Math.sin(x/70+i)*3+Math.random()*1.5);g.stroke()}
  const tx=new THREE.CanvasTexture(c);tx.wrapS=tx.wrapT=THREE.RepeatWendering;return tx}
function boxUV(geo){const p=geo.attributes.position,n=geo.attributes.normal,uv=new Float32Array(p.count*2);
  for(let i=0;i<p.count;i++){const ax=Math.abs(n.getX(i)),ay=Math.abs(n.getY(i)),az=Math.abs(n.getZ(i));let u,v;
   if(ax>=ay&&ax>=az){u=p.getZ(i);v=p.getY(i)}else if(ay>=az){u=p.getX(i);v=p.getZ(i)}else{u=p.getX(i);v=p.getY(i)}uv[2*i]=u/180;uv[2*i+1]=v/180}
  geo.setAttribute('uv',new THREE.BufferAttribute(uv,2))}
const byName={};g.children.forEach((m,i)=>{byName[Object.keys(DATA)[i]]=m});['frame','pod','accent'].forEach(k=>boxUV(byName[k].geometry));
function apply(s){const S=SCHEMES[s];
  const fm=byName.frame.material;fm.color.set(S.frame.c);fm.map=null;fm.roughness=.8;fm.needsUpdate=true;
  const pm=byName.pod.material,P=S.pod;pm.color.set('#d0d0d0');pm.metalness=P.metal?.55:0;pm.roughness=P.metal?.38:.95;
  pm.map=P.fuzzy?fuzz(P.c):P.metal?brushed(P.c):weave(P.c);pm.needsUpdate=true;
  byName.accent.visible=S.band;place()}
document.querySelectorAll('button[data-s]').forEach(b=>b.onclick=()=>{document.querySelectorAll('button[data-s]').forEach(x=>x.setAttribute('aria-pressed',x===b));apply(+b.dataset.s)});
apply(0);
'''
js=js.replace('RepeatWendering','RepeatWrapping')
t=t.replace("bg();size();","bg();size();"+js)
t=t.replace("roughness:k==='screen'?.25:.7","roughness:k==='display'?.25:.85")
D={k:{'color':c,'v':np.round(m.vertices,2).ravel().tolist(),'f':m.faces.ravel().tolist()} for k,(m,c) in parts.items()}
t=t.replace('__DATA__',json.dumps(D,separators=(',',':')))
open('kitchen-hub-two-tone.html','w').write(t); print(len(t)//1024,'KB')
