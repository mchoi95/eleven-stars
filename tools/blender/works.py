"""The Candleworks: where Tallow's light is made. One long vaulted hall built against the iron shell."""
from lib import *
Q='quick' in sys.argv
r=Room('works'); W=8.0; L=44.0; G=rng(11)
# ---- the shell: right wall curving over to become the roof
Z1=3.6; ZL=9.2; ZT=12.6
def prof(v):
    # straight wall for the first part, then a leaning ellipse over to the brick side
    k=.16
    if v<k: return np.array([W,0,Z1*v/k])
    t=(v-k)/(1-k)*math.pi*.80; a=W+.0
    x=a*math.cos(t)*1.0; z=Z1+(ZT-Z1)*math.sin(t)
    x=x if t<math.pi/2 else x*(1/abs(math.cos(math.pi*.80)))*1.0
    return np.array([max(x,-W),0,z])
def shell(u,v): p=prof(v); return np.array([p[0],u*L,p[2]])
def shelln(u,v):
    a,b=prof(max(v-.004,0)),prof(min(v+.004,1)); t=b-a; n=np.array([t[2]*-1,0,t[0]]); n/=np.linalg.norm(n)+1e-9
    c=np.array([0,0,3.5])-prof(v); return n if np.dot(n,c)>0 else -n
r.add(plates(shell,shelln,12,10,(2,3),mat='shell',thick=.05,rs=.055))
back=surface(shell,1,40,'black',True,'none'); r.parts.append(back.xf(None,(.12,0,.12)))
r.collide(surface(shell,1,30),'shell')
rib=[(-.16,0),(-.16,-.05),(-.04,-.07),(-.04,-.30),(-.18,-.32),(-.18,-.38),(.18,-.38),(.18,-.32),(.04,-.30),(.04,-.07),(.16,-.05),(.16,0)]
vs=np.concatenate([[0,.08],np.linspace(.16,1,26)])
for y in np.arange(0,L+.1,4.4):
    path=[prof(v)+[0,y,0]+shelln(0,v)*.02 for v in vs]
    p=np.array(path); 
    # build the I-beam ring by hand so it leans into the room
    vv=[];ff=[]
    for i,q in enumerate(p):
        n=shelln(0,vs[i])
        for (a,b) in rib: vv.append(q+np.array([0,a,0])-n*b*1.0)
    m=len(rib)
    for i in range(len(p)-1):
        for j in range(m): k=(j+1)%m; ff.append((i*m+j,(i+1)*m+j,(i+1)*m+k,i*m+k))
    r.add(Part(vv,ff,None,'ironrib',False,'lm'))
    r.add(merge([rivet(prof(v)+[0,y+s,0]+shelln(0,v)*.40,shelln(0,v),.05) for v in np.linspace(.02,.98,34) for s in(-.12,.12)]))
# ---- far wall of plates with a great round boss: the builders' seal
def fw(u,v): return np.array([-W+2*W*u,L,12.8*v])
r.add(plates(fw,lambda u,v:np.array([0,-1.,0]),5,5,(1,1),mat='shell',rs=.06)); r.colbox((0,L+.3,6.5),(16.4,.6,13),'shell')
Rf=rotx(math.pi/2)
r.add([lathe([(2.6,0),(2.6,.22),(2.35,.30),(2.25,.24),(2.2,.10),(1.5,.10),(1.45,.22),(1.2,.26),(1.15,.12),(.35,.10),(.3,.35),(0,.38)],40,'ironrib',light='vc')],R=Rf,t=(0,L-.03,6.4))
r.add(merge([rivet(np.array([2.45*math.cos(a),L-.33,6.4+2.45*math.sin(a)]),(0,-1,0),.07,'brass') for a in np.linspace(0,TAU,25)[:-1]]))
for k in range(8):
    a=TAU*k/8; r.add(box((1.85*math.cos(a),L-.16,6.4+1.85*math.sin(a)),(.16,.1,.75),'brass',.02,R=roty(-a+math.pi/2),light='vc'))
# ---- brick side: pilasters, arched niches, a gallery above
bays=np.arange(2.2,L,4.4); hol=[arch(y,.55,2.7,1.7,12) for y in bays]
wall=poly_extrude([(0,0),(L,0),(L,9.6),(0,9.6)],hol,.55,'brick'); r.add(wall,R=rotz(math.pi/2),t=(-W+.0,0,0),col=None)
r.colbox((-W-.28,L/2,4.8),(.56,L,9.6),'stone')
r.add(box((-W-.62,L/2,2),(.1,L,4),'darkbrick'))
for y in bays:
    r.add(sweep(np.array([(0,0),(.12,0),(.12,.1),(0,.1)]),[np.array([-W+.02,p[0],p[1]]) for p in arch(y,.55,2.95,1.7,12)],mat='darkbrick',light='vc',up=(1,0,0)))
for i,y in enumerate(np.arange(0,L+.1,4.4)):
    r.add([box((-W+.14,y,4.1),(.42,.72,8.2),'darkbrick',.03),box((-W+.18,y,.2),(.56,.9,.4),'peel',.04),box((-W+.18,y,4.05),(.58,.92,.22),'peel',.04)]); r.colbox((-W+.15,y,4),(.44,.74,8),'stone')
# gallery
r.add([box((-W+.85,L/2,4.35),(1.9,L,.10),'planks',.01),sweep(moulding('sq',1.6),[(-W+1.75,0,4.2),(-W+1.75,L,4.2)],mat='ironrib'),tube([(-W+1.7,0,5.35),(-W+1.7,L,5.35)],.035,8,'brass'),tube([(-W+1.7,0,4.9),(-W+1.7,L,4.9)],.018,6,'ironrib')]); r.colbox((-W+.85,L/2,4.35),(1.9,L,.12),'wood')
r.add(merge([tube([(-W+1.7,y,4.4),(-W+1.7,y,5.35)],.022,6,'ironrib') for y in np.arange(.55,L,1.1)]))
for y in np.arange(0,L+.1,4.4):
    a=np.linspace(0,math.pi/2,7); r.add(sweep(np.array([(-.05,-.04),(.05,-.04),(.05,.04),(-.05,.04)]),[(-W+.36+1.25*math.sin(t),y,3.1+1.15*(1-math.cos(t))) for t in a],mat='ironrib',light='vc',up=(0,1,0)))
r.add(sweep(moulding('crown',1.8),[(-W+.02,L,9.0),(-W+.02,0,9.0)],mat='peel'))
# ---- near wall with the arched way in, and the lobby before it
r.add(poly_extrude([(-W-.5,0),(W+.5,0),(W+.5,13),(-W-.5,13)],[arch(0,0.0,2.6,2.2,14)] if False else [],.0001,'brick') if False else poly_extrude([(-W-.5,0),(-1.3,0)]+arch(0,0,2.6,2.2,14)[1:-1]+[(1.3,0),(W+.5,0),(W+.5,13),(-W-.5,13)],[],.6,'brick'),t=(0,-.6,0))
for sx in(-1,1): r.colbox((sx*(W/2+.9),-.3,6.5),(W-.5,.6,13),'stone')
r.colbox((0,-.3,8.3),(2.6,.6,9.6),'stone')
r.add(sweep(np.array([(-.16,-.05),(.16,-.05),(.16,.12),(-.16,.12)]),[(p[0],.02,p[1]) for p in arch(0,0,2.72,2.2,14)],mat='peel',light='vc',up=(0,-1,0)))
D=7.0
for sx in(-1,1):
    r.add(box((sx*1.75,-.6-D/2,1.7),(.3,D,3.4),'darkbrick')); r.colbox((sx*1.75,-.6-D/2,1.7),(.3,D,3.4))
    for y in(-2.4,-5.2): r.add([box((sx*1.52,y,1.6),(.2,.4,3.2),'peel',.03)])
a=np.linspace(0,math.pi,11)
r.add(surface(lambda u,v:np.array([-1.65*math.cos(math.pi*v),-.6-D*u,2.55+1.05*math.sin(math.pi*v)]),3,12,'darkbrick')); r.colbox((0,-.6-D/2,3.7),(3.4,D,.3))
r.add(box((0,-.7-D,1.8),(3.6,.2,3.8),'darkbrick')); r.colbox((0,-.7-D,1.8),(3.6,.2,3.6))
r.add([box((0,-.55-D,1.25),(1.3,.12,2.5),'mahogany',.02),*[box((x,-.47-D,z),(.42,.05,.8),'mahogany',.02) for x in(-.3,.3) for z in(.6,1.7)],box((0,-.52-D,2.56),(1.6,.18,.14),'mahogany',.02)])
# ---- floor
r.add(box((0,L/2,-.1),(2*W+.4,L,.2),'floor'),'stone'); r.add(box((0,-.6-D/2,-.1),(3.4,D+.6,.2),'floor'),'stone'); r.colbox((0,-.3,-.1),(3,.8,.2))
for x in(-.55,.55): r.add(sweep(np.array([(-.04,0),(.04,0),(.03,.05),(-.03,.05)]),[(x,-1,0),(x,39,0)],mat='ironrib'))
r.add(merge([box((0,y,.012),(1.7,.24,.03),'planks',.005) for y in np.arange(.5,39,.9)]))
# spilt tallow
def puddle(c,R,seed):
    g=rng(seed); n=22; a=np.linspace(0,TAU,n+1)[:-1]; k=1+.22*np.sin(a*3+g.random()*6)+.12*np.sin(a*5+g.random()*6)
    v=[[0,0,.035]]+[[R*.8*kk*math.cos(t),R*.8*kk*math.sin(t),.03] for t,kk in zip(a,k)]+[[R*kk*math.cos(t),R*kk*math.sin(t),.002] for t,kk in zip(a,k)]
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]
    return Part(v,f,None,'tallow',True,'vc').xf(None,c)
# ---- vats
vats=[(-3.3,9.5),(3.5,15.5),(-3.3,22.5),(3.5,29.5)]
for i,(x,y) in enumerate(vats):
    c=np.array([x,y,0]); R=1.75
    r.add([lathe([(R+.42,0),(R+.42,.34),(R+.30,.42),(R+.06,.42)],28,'darkbrick',light='vc',uvs=(1,1))],t=c)
    r.add([lathe([(R-.02,.40),(R+.06,.7),(R+.08,1.0),(R+.05,1.28),(R+.13,1.32),(R+.16,1.38),(R+.12,1.44),(R+.02,1.44),(R-.05,1.38),(R-.07,1.1)],36,'copper',light='vc'),lathe([(R-.05,1.24),(R*.6,1.23),(R*.2,1.24),(0,1.245)],36,'tallow',light='none')],t=c)
    r.add(merge([rivet(c+[math.cos(a)*(R+.085),math.sin(a)*(R+.085),z],(math.cos(a),math.sin(a),0),.035,'brass') for a in np.linspace(0,TAU,29)[:-1] for z in(.62,1.2)]))
    for k in range(6):
        a=TAU*(k+.5)/6; d=np.array([math.cos(a),math.sin(a),0]); r.add(box(c+d*(R+.40)+[0,0,.19],(.10,.46,.17),'ember',R=rotz(a))); r.light(c+d*(R+.62)+[0,0,.2],7,(1,.30,.06),.08)
    r.light(c+[0,0,2.0],14,(1,.66,.34),.5)
    r.colcyl(c,R+.40,.4,'stone',14); r.colcyl(c,R+.1,1.42,'metal',14)
    for k in range(3): a=G.random()*TAU; r.add(puddle(c+np.array([math.cos(a),math.sin(a),0])*(R+.75),.35+.3*G.random(),i*7+k))
    r.add([tube([c+[0,0,12.2],c+[0,0,4.6]],.03,6,'ironrib')])
r.mark('vats',[list(v)+[1.2] for v in vats])
# rotating dipping wheels (spun by the game)
def carousel():
    ps={'ironrib':[],'candle':[]}
    for R in(1.45,.92): ps['ironrib'].append(tube([(R*math.cos(a),R*math.sin(a),0) for a in np.linspace(0,TAU,29)[:-1]],.035,6,'ironrib',True))
    for k in range(6): a=TAU*k/6; ps['ironrib'].append(tube([(0,0,.05),(1.5*math.cos(a),1.5*math.sin(a),0)],.028,6,'ironrib'))
    ps['ironrib'].append(lathe([(0,.5),(.06,.5),(.08,.2),(.2,.1),(.2,-.08),(0,-.14)],12,'ironrib'))
    for R,n in((1.45,26),(.92,16)):
        for k in range(n):
            a=TAU*k/n; ps['candle'].append(lathe([(0,-.86),(.030,-.84),(.034,-.6),(.026,-.12),(.006,-.08),(.005,0)],6,'candle').xf(None,(R*math.cos(a),R*math.sin(a),0)))
    return [merge(v) for v in ps.values()]
for x,y in vats: r.instance('carousel',carousel(),(x,y,3.5))
# ---- a forest of drying candles overhead
dip=lathe([(0,-.62),(.026,-.60),(.030,-.4),(.022,-.10),(.004,-.06),(.004,.0)],6,'candle')
for y in np.arange(5.2,41,1.55):
    z=5.4+.9*math.sin(y*.6)+.3*G.random(); r.add(box((0.4,y,z),(11.4,.05,.07),'planks',light='vc'))
    for x in(-4.5,5.3): r.add(tube([(x,y,z),(x,y,z+4.6 if x<5 else z+3.2)],.012,4,'ironrib'))
    for x in np.arange(-5.1,6.0,.30):
        if G.random()<.10: continue
        r.instance('dip',dip,(x+G.normal()*.02,y+G.normal()*.012,z),rotz(G.random()*6),.85+.4*G.random())
# ---- niches: shelves of finished candles, or little furnaces
bundle=merge([lathe([(.016,0),(.016,.26),(.004,.27),(0,.29)],5,'candle').xf(None,(.036*i+.018*(j%2),.032*j,0)) for i in range(6) for j in range(3)]).xf(None,(-.1,-.03,0))
for i,y in enumerate(bays):
    x=-W-.3
    if i%3==1:
        r.add([box((x-.15,y,1.0),(.35,2.4,.9),'darkbrick',.03),box((x+.04,y,.98),(.06,.9,.5),'ember')]); r.light((x+.45,y,1.0),16,(1,.32,.07),.2)
    else:
        for z in(1.05,1.75,2.45):
            r.add(box((x,y,z),(.42,2.5-(.5 if z>2.2 else 0),.05),'planks',.008,light='vc'))
            for yy in np.arange(-1.05,1.06,.26):
                if G.random()<.78 and abs(yy)<(1.1 if z<2.2 else .8): r.instance('bundle',bundle,(x+.02+G.normal()*.02,y+yy,z+.025),rotz(math.pi/2+G.normal()*.1),1)
# sconces on every other pilaster: these are the lamps the Snuffer puts out
lamps=[]
def sconce(p,n):
    n=np.array(n,float); q=np.array(p,float); e=q+n*.42
    r.add([lathe([(0,-.02),(.11,-.02),(.13,0),(.10,.03),(0,.04)],12,'brass').xf(roty(math.pi/2*n[0]),q),tube([q,q+n*.2+[0,0,-.14],q+n*.40+[0,0,-.08],e+[0,0,.02]],.02,6,'brass'),lathe([(0,0),(.05,.0),(.10,.05),(.11,.09),(.095,.09),(.05,.03),(0,.03)],12,'brass').xf(None,e)])
    r.add(candle(.26,.036,seed=int(abs(q[1]*7))),t=e+[0,0,.03]); r.flame(e+[0,0,.31],1.25,26); lamps.append(list(e+[0,0,.35]))
for y in np.arange(4.4,L-1,4.4): sconce((-W+.36,y,2.75),(1,0,0))
r.mark('lamps',lamps); lamps=[]
for y in(4.4,8.8,17.6,26.4,35.2): sconce((W-.42,y,2.9),(-1,0,0))
r.mark('lampsR',lamps)
for y in(6.6,13.2,22,30.8): r.light((W-1.6,y,.35),26,(1,.60,.28),.25)
# ---- work clutter
def table(c,l=2.4,ang=0):
    R=rotz(ang); ps=[box((0,0,.86),(l,.85,.08),'planks',.015),box((0,.3,.35),(l-.3,.06,.12),'planks',.01)]+[box((sx*(l/2-.12),sy*.32,.41),(.1,.1,.82),'planks',.012) for sx in(-1,1) for sy in(-1,1)]
    r.add(ps,R=R,t=c); r.collide(box((0,0,.45),(l,.85,.9)).xf(R,c),'wood')
table((5.6,6.2,0),2.6,math.pi/2); table((-5.6,15.8,0),2.2,math.pi/2); table((5.4,22.4,0),2.6,1.45); table((-5.4,30.5,0),2.4,1.7)
def cluster(c,n,seed,sp=.16,pw=9):
    g=rng(seed)
    for k in range(n):
        a=g.random()*TAU; d=sp*math.sqrt(k); h=.1+.22*g.random(); q=np.array(c)+[d*math.cos(a*3+k*2.4),d*math.sin(a*3+k*2.4),0]; r.add(candle(h,.025+.018*g.random(),seed=seed*31+k),t=q); r.flame(q+[0,0,h+.05],.8+.4*g.random(),pw if k%3==0 else None)
cluster((5.6,6.6,.9),6,1); cluster((-5.6,15.4,.9),5,2); cluster((5.5,22.9,.9),7,3); cluster((-5.4,30.0,.9),5,4)
bar,_=ph_model('wine_barrel_01',{'':'planks'},maxtris=900,default='planks'); cr,_=ph_model('wooden_crate_01',maxtris=500,default='planks'); bk,_=ph_model('wooden_bucket_01',maxtris=700,default='planks'); ld,_=ph_model('wooden_ladder',maxtris=700,default='planks')
for (x,y,s) in((6.9,3.2,1.15),(6.7,4.1,1.1),(7.1,11.5,1.15),(-6.7,26.3,1.15),(6.9,34.6,1.2),(6.2,35.4,1.1),(-6.8,35.5,1.15)): r.add(bar,t=(x,y,0),R=rotz(x*y),sc=[s]*3); r.colcyl((x,y,0),.42*s,.9*s,'wood',8)
for (x,y,z,a) in((-6.2,3.0,0,.2),(-6.3,3.0,.42,.5),(6.4,18.6,0,1.4),(6.5,19.6,0,1.7),(6.45,19.1,.42,1.5),(-6.4,38.5,0,1.5)): r.add(cr,t=(x,y,z),R=rotz(a),sc=[1.2]*3); r.colbox((x,y,z+.21),(1.0,.52,.42),'wood',rotz(a))
for (x,y) in((-5.0,7.2),(5.3,12.6),(1.8,31.5),(-1.8,20.2)): r.add(bk,t=(x,y,0),sc=[1.15]*3)
r.add(ld,t=(-6.3,19.4,0),R=rotz(1.2),sc=[1.6]*3)
r.mark('gunrack',(5.4,5.6,.95))
# ---- the far platform and the candle lift out
r.add([box((0,41.3,.45),(2*W,5.2,.9),'planks',.02),*[box((0,38.45-.32*k,.375-.3*k+.0),(5.0,.36,.75-.6*k*.5),'planks',.015) for k in range(2)]]); r.colbox((0,41.3,.45),(2*W,5.2,.9),'wood')
r.collide(Part([(-2.5,37.4,0),(2.5,37.4,0),(2.5,38.7,.9),(-2.5,38.7,.9)],[(0,1,2,3)]),'wood','move')
for sx in(-1,1):
    r.add([tube([(sx*2.6,38.75,1.95),(sx*7.6,38.75,1.95)],.035,8,'brass'),*[baluster(1.05,.045,'ironrib').xf(None,(sx*xx,38.75,.9)) for xx in np.arange(2.6,7.7,.45)]]); r.colbox((sx*5.1,38.75,1.45),(5.1,.12,1.2),'metal','' and None or None)
LX=-4.6; LY=42.4
for sx in(-1,1):
    for sy in(-1,1): r.add(box((LX+sx*1.15,LY+sy*1.15,3.2),(.14,.14,4.6),'brass',.02,light='vc'))
r.add([box((LX,LY,.95),(2.3,2.3,.1),'planks',.01),box((LX,LY,5.5),(2.6,2.6,.16),'brass',.03),lathe([(1.3,0),(1.1,.35),(.5,.7),(.12,.85),(.12,1.0),(0,1.02)],4,'brass',a0=math.pi/4,a1=TAU+math.pi/4,smooth=False).xf(None,(LX,LY,5.58)),tube([(LX,LY,6.5),(LX,LY,12.4)],.04,6,'ironrib')])
for k in range(9):
    z=1.05+4.3*k/8; r.add([tube([(LX-1.15,LY+1.15,z),(LX-1.15,LY-1.15,z)],.018,5,'brass'),tube([(LX-1.15,LY+1.15,z),(LX+1.15,LY+1.15,z)],.018,5,'brass')])
r.flame((LX,LY+.6,4.6),1.2,30); r.mark('lift',(LX,LY,.95)); r.colbox((LX-1.15,LY,3),(.1,2.3,4),'metal'); r.colbox((LX,LY+1.15,3),(2.3,.1,4),'metal')
cluster((3.4,42.6,.9),9,7,.18,12); cluster((-1.6,42.9,.9),5,8,.15,10)
# lobby lantern and candles by the door
r.flame((0,-3.6,2.95),1.2,26); r.add([lathe([(.0,.0),(.12,.0),(.13,.03),(.02,.05),(.02,.1),(0,.1)],10,'brass').xf(None,(0,-3.6,2.84)),tube([(0,-3.6,3.05),(0,-3.6,3.6)],.01,4,'ironrib')])
cluster((1.35,-6.6,0),6,21,.13,8); cluster((-1.3,-1.4,0),4,22,.12,8)
lc,_=ph_model('lantern_chandelier_01',{'glass':None,'lamp':'glow','':'brass'},maxtris=1600,default='brass')
for (x,y,z) in((.6,6.5,6.6),(-.4,17.5,7.2),(.8,26.5,6.9),(0,36.2,7.4)):
    r.add(lc,t=(x,y,z),sc=[1.25]*3); r.add(tube([(x,y,z+1.5),(x,y,12.3)],.02,5,'ironrib')); r.light((x,y,z+.55),70,(1,.60,.27),.12); r.light((x,y,z-.3),45,(1,.60,.27),.2)
r.mark('start',(0,-6.4,0)); r.mark('spawnA',[(-5.2,20,0),(5.4,26.2,0),(-5.4,34,0),(0,36.5,0),(6,31.6,0)])
r.build(lm=1536,spp=64,vcspp=32,quick=Q,ambient=(.0022,.0030,.0042),gain=2.6)
