"""The city of Tallow under its iron sky, painted once as a wide panorama and used as the backdrop of the roof scene."""
import bpy, math, sys, numpy as np, os
OUT='/home/user/eleven-stars/public/assets/tex/'; Q='quick' in sys.argv; TAU=2*math.pi; g=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
FOG=(.017,.0092,.0050); FD=520.
def mat(name,col,rough=.9,emit=None,strength=0,fogk=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; p=n.get('Principled BSDF'); out=n.get('Material Output'); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=strength
    cd=n.new('ShaderNodeCameraData'); mt=n.new('ShaderNodeMath'); mt.operation='DIVIDE'; mt.inputs[1].default_value=-FD/fogk; nt.links.new(cd.outputs['View Distance'],mt.inputs[0]); ex=n.new('ShaderNodeMath'); ex.operation='EXPONENT'; nt.links.new(mt.outputs[0],ex.inputs[0])
    e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG,1); mx=n.new('ShaderNodeMixShader'); nt.links.new(ex.outputs[0],mx.inputs[0]); nt.links.new(e.outputs[0],mx.inputs[1]); nt.links.new(p.outputs[0],mx.inputs[2])
    lp=n.new('ShaderNodeLightPath'); m2=n.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); nt.links.new(p.outputs[0],m2.inputs[1]); nt.links.new(mx.outputs[0],m2.inputs[2]); nt.links.new(m2.outputs[0],out.inputs['Surface']); return m
class M:
    def __init__(s): s.v=[];s.f=[];s.n=0
    def add(s,v,f): s.v.append(v); s.f+=[tuple(i+s.n for i in q) for q in f]; s.n+=len(v)
    def obj(s,name,m,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(s.v).tolist(),[],s.f); me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
        if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        return o
walls=M(); roofs=M(); chim=M(); W=[M() for _ in range(4)]; ground=M(); spires=M()
def gz(r,a):  # ground: a bowl. the far side climbs the wall of the sky
    b=-30-16*np.clip((r-40)/160,0,1); return b+np.clip((r-230)/430,0,1)**1.45*178+4*np.sin(a*5+r*.02)+3*np.sin(a*11-r*.013)
def house(x,y,z,w,d,h,rh,ang,near):
    c,s=math.cos(ang),math.sin(ang); R=np.array([[c,-s,0],[s,c,0],[0,0,1]]); T=np.array([x,y,z]); P=lambda q:(np.array(q,float)@R.T)+T
    walls.add(P([(-w,-d,-14),(w,-d,-14),(w,d,-14),(-w,d,-14),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h),(0,-d,h+rh),(0,d,h+rh)]),[(0,1,5,8,4),(1,2,6,5),(2,3,7,9,6),(3,0,4,7)])
    o=.5; roofs.add(P([(-w-o,-d-o,h-o*rh/w),(0,-d-o,h+rh+.12),(0,d+o,h+rh+.12),(-w-o,d+o,h-o*rh/w),(w+o,-d-o,h-o*rh/w),(w+o,d+o,h-o*rh/w)]),[(0,1,2,3),(1,4,5,2)])
    for k in range(g.integers(1,3)):
        cx=(g.random()-.5)*w*1.2; cy=(g.random()-.5)*d*1.5; q=.55; t=h+rh+1.2+g.random()*1.6; chim.add(P([(cx-q,cy-q,h),(cx+q,cy-q,h),(cx+q,cy+q,h),(cx-q,cy+q,h),(cx-q,cy-q,t),(cx+q,cy-q,t),(cx+q,cy+q,t),(cx-q,cy+q,t)]),[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    lit=(.07+.36*g.random()**1.6)*(.35+1.1*(.5+.5*math.sin(x*.021+1.3)*math.sin(y*.019+.4)))+(.10 if near else 0)
    for (nx,ny,L) in((0,-1,w),(0,1,w),(1,0,d),(-1,0,d)):
        nw=np.array([nx,ny,0.])@R.T; 
        if np.dot(nw[:2],[-x,-y])<0: continue
        cols=max(1,int(L*2/2.3)); 
        for fl in np.arange(-6.5,h-1.2,3.0):
            for k in range(cols):
                if g.random()>lit: continue
                u=(k+.5)/cols*2*L-L; ww=.48; hh=.78
                if nx==0: q=[(u-ww,ny*(d+.05),fl),(u+ww,ny*(d+.05),fl),(u+ww,ny*(d+.05),fl+2*hh),(u-ww,ny*(d+.05),fl+2*hh)]
                else: q=[(nx*(w+.05),u-ww,fl),(nx*(w+.05),u+ww,fl),(nx*(w+.05),u+ww,fl+2*hh),(nx*(w+.05),u-ww,fl+2*hh)]
                W[int(g.choice(4,p=[.45,.3,.17,.08]))].add(P(q),[(0,1,2,3)])
        if g.random()<.28 and h>6:
            z0=h+rh*.18; q=[(-.45,ny*(d+.05),z0),(.45,ny*(d+.05),z0),(.45,ny*(d+.05),z0+1.2),(-.45,ny*(d+.05),z0+1.2)] if nx==0 else None
            if q: W[1].add(P(q),[(0,1,2,3)])
cnt=0; r=46.
while r<690:
    step=8.5+r*.012; n=int(TAU*r/(9.5+r*.012)); off=g.random()*TAU
    for k in range(n):
        a=off+TAU*k/n+g.normal()*.15/n*TAU; rr=r+g.normal()*2.0; x,y=rr*math.sin(a),rr*math.cos(a); f=y>-r*.35
        if not f and g.random()<.35: continue
        if abs(((a+.35*math.sin(r*.011)+r*.0009)*7/TAU)%1-.5)<.012+2.2/r: continue
        
        w=2.8+g.random()*1.9; d=3.4+g.random()*3.2; h=5+g.random()**2*13+(6 if g.random()<.06 else 0); house(x,y,float(gz(rr,a)),w,d,h,w*(.8+.6*g.random()),-a+g.normal()*.12+(math.pi/2 if g.random()<.4 else 0),r<120); cnt+=1
    r+=step
# churches and towers for a skyline with some character
def tower(x,y,h,r0,seg=8):
    a=math.atan2(x,y); z=float(gz(math.hypot(x,y),a)); prof=[(r0,-10),(r0,h*.55),(r0*1.18,h*.56),(r0*1.18,h*.58),(r0*.86,h*.60),(r0*.86,h*.74),(r0*1.05,h*.75),(r0*1.0,h*.77),(r0*.5,h*.86),(r0*.14,h*.97),(.05,h*1.06)]; v=[];f=[]
    for (q,zz) in prof: v+=[(x+q*math.cos(TAU*k/seg),y+q*math.sin(TAU*k/seg),z+zz) for k in range(seg)]
    for i in range(len(prof)-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    spires.add(np.array(v),f)
    for k in range(seg):
        t=TAU*(k+.5)/seg; c=np.array([x+r0*.84*math.cos(t),y+r0*.84*math.sin(t),z+h*.67]); u=np.array([-math.sin(t),math.cos(t),0]); W[2].add(np.array([c-u*.6-[0,0,1.8],c+u*.6-[0,0,1.8],c+u*.6+[0,0,1.8],c-u*.6+[0,0,1.8]])+np.array([math.cos(t),math.sin(t),0])*.35,[(0,1,2,3)])
for (x,y,h,r0) in((-118,205,62,6.5),(96,150,48,5),(210,300,80,8),(-265,310,86,8),(60,455,70,8),(-160,120,40,4.4),(330,140,70,7),(-330,60,72,7),(-60,540,76,9),(170,520,70,8),(40,-190,50,6),(-220,-120,60,6)): tower(x,y,h,r0)
# ground
nr,na=40,96; v=[]; 
for i in range(nr+1):
    rr=20+i/nr*760
    for k in range(na): a=TAU*k/na; v.append((rr*math.sin(a),rr*math.cos(a),float(gz(rr,a))-13))
ground.add(np.array(v),[(i*na+k,i*na+(k+1)%na,(i+1)*na+(k+1)%na,(i+1)*na+k) for i in range(nr) for k in range(na)])
ground.obj('ground',mat('ground',(.10,.08,.065))); walls.obj('walls',mat('walls',(.17,.125,.09))); roofs.obj('roofs',mat('roofs',(.075,.07,.075),.55)); chim.obj('chim',mat('chim',(.16,.10,.075))); spires.obj('spires',mat('spires',(.10,.13,.11),.5))
for i,(c,s) in enumerate((((1,.50,.15),2.2),((1,.58,.22),4.2),((1,.42,.10),6.5),((1,.70,.36),11))): W[i].obj(f'win{i}',mat(f'win{i}',(.1,.05,.02),emit=c,strength=s))
# street lamps: soft pools between the houses
lm=M()
for k in range(1500):
    a=g.random()*TAU; r=45+640*math.sqrt(g.random()); x,y=r*math.sin(a),r*math.cos(a); z=float(gz(r,a))-3; q=.35; lm.add(np.array([(x-q,y,z),(x,y-q,z),(x+q,y,z),(x,y+q,z),(x,y,z+q),(x,y,z-q)]),[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
lm.obj('lamps',mat('lamps',(.1,.05,.02),emit=(1,.55,.2),strength=60))
# the iron sky: ribs, rings and plates
dome=M(); ribs=M(); RX,RZ,CZ=745.,345.,-20.
def dp(e,a,k=1.): return np.array([RX*k*math.cos(e)*math.sin(a),RX*k*math.cos(e)*math.cos(a),CZ+RZ*k*math.sin(e)])
ne,nk=30,72; 
for i in range(ne):
    for k in range(nk):
        e0,e1=[(i+q)/ne*math.pi/2*.995+(-.05 if i+q==0 else 0) for q in(.012,.988)]; a0,a1=TAU*(k+.008)/nk,TAU*(k+.992)/nk; j=g.normal()*.0025
        dome.add(np.array([dp(e0,a0,1+j),dp(e0,a1,1+j),dp(e1,a1,1+j),dp(e1,a0,1+j)]),[(0,1,2,3)])
for k in range(36):
    a=TAU*k/36; 
    for i in range(24):
        e0,e1=i/24*1.56,(i+1)/24*1.56; w=2.6/RX/max(math.cos(e0),.05); w1=2.6/RX/max(math.cos(e1),.05); ribs.add(np.array([dp(e0,a-w,.985),dp(e0,a+w,.985),dp(e1,a+w1,.985),dp(e1,a-w1,.985),dp(e0,a-w,1),dp(e0,a+w,1),dp(e1,a+w1,1),dp(e1,a-w1,1)]),[(0,1,2,3),(0,4,7,3),(1,2,6,5)])
for e in np.linspace(.12,1.45,10):
    for k in range(144):
        a0,a1=TAU*k/144,TAU*(k+1)/144; d=.0045; ribs.add(np.array([dp(e-d,a0,.988),dp(e-d,a1,.988),dp(e+d,a1,.988),dp(e+d,a0,.988)]),[(0,1,2,3)])
dome.obj('dome',mat('dome',(.014,.026,.022),.62,fogk=.30)); ribs.obj('ribs',mat('ribs',(.007,.010,.009),.6,fogk=.30))
# the great chandelier: a wheel of light nobody has lit for a long time, a handful of flames still on it
ch=M(); fl=M(); C=np.array([0,330,112.]); KS=1.55
def ring(R,z,t,seg=60):
    R,z,t=R*KS,z*KS,t*KS
    v=[];f=[]
    for k in range(seg):
        a=TAU*k/seg
        for j in range(6): b=TAU*j/6; v.append(C+[(R+t*math.cos(b))*math.cos(a),(R+t*math.cos(b))*math.sin(a),z+t*math.sin(b)])
    for k in range(seg):
        for j in range(6): f.append((k*6+j,((k+1)%seg)*6+j,((k+1)%seg)*6+(j+1)%6,k*6+(j+1)%6))
    ch.add(np.array(v),f)
def rod(a,b,t):
    t=t*KS; a,b=np.array(a,float)*KS+C,np.array(b,float)*KS+C; d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); v=[p+t*(u*math.cos(TAU*k/6)+w*math.sin(TAU*k/6)) for p in(a,b) for k in range(6)]; ch.add(np.array(v),[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)])
for (R,z,t,n) in((52,0,1.7,32),(34,17,1.4,22),(17,31,1.1,12)):
    ring(R,z,t); ring(R*.94,z-3.4,t*.5)
    for k in range(n):
        a=TAU*k/n; p=[R*math.cos(a),R*math.sin(a),z]; rod(p,[p[0]*1.05,p[1]*1.05,z+3.2],.55); q=C+KS*np.array([p[0]*1.05,p[1]*1.05,z+3.2]); rod([p[0]*1.05,p[1]*1.05,z+3.2],[p[0]*1.05,p[1]*1.05,z+8],.8)
        if g.random()<.20: s=1.5; t2=q+[0,0,9.6]; fl.add(np.array([t2+[-s,0,0],t2+[0,-s,0],t2+[s,0,0],t2+[0,s,0],t2+[0,0,s*2.8],t2+[0,0,-s]]),[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
    for k in range(8): a=TAU*k/8; rod([R*math.cos(a),R*math.sin(a),z],[4*math.cos(a),4*math.sin(a),z+13],.6)
for k in range(8): a=TAU*k/8; rod([50*math.cos(a),50*math.sin(a),2],[3*math.cos(a),3*math.sin(a),62],.45)
rod([0,0,-14],[0,0,62],3.0); rod([0,0,62],[0,0,140],1.7); ring(3.4,-14,2.2,24)
for z in(40,8,-10): ring(5.4,z,1.6,24)
ch.obj('chand',mat('chand',(.42,.28,.11),.4)); fl.obj('chfl',mat('chfl',(.1,.05,.02),emit=(1,.62,.27),strength=60))
# picture
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); sc.camera=co; cam.type='PANO'; cam.panorama_type='EQUIRECTANGULAR'; E0,E1=-34,54; cam.latitude_min=math.radians(E0); cam.latitude_max=math.radians(E1); cam.longitude_min=-math.pi; cam.longitude_max=math.pi; co.rotation_euler=(math.pi/2,0,0); cam.clip_end=3000
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.0015,.002,.003,1)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=12 if Q else 26; cy.max_bounces=3; cy.use_light_tree=True; cy.sample_clamp_indirect=3; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; X=1536 if Q else 4608; sc.render.resolution_x=X; sc.render.resolution_y=round(X*(E1-E0)/360); sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Raw'; sc.render.filepath='/tmp/claude-0/s/826179941894/scratchpad/city.exr'
print('houses',cnt,flush=True); bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; a=np.array(im.pixels[:],'f4').reshape(im.size[1],im.size[0],-1)[::-1,:,:3]
from PIL import Image
b=np.sqrt(np.clip(a/4.,0,1)); b=b+(np.random.default_rng(1).random(b.shape)-.5)/255; Image.fromarray(np.round(np.clip(b,0,1)*255).astype('u1')).save(OUT+'city.webp',quality=84,method=6); print('mean',a.mean(),'max',a.max(),os.path.getsize(OUT+'city.webp')//1024,'KB')
