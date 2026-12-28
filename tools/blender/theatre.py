"""The theatre: a stage, a curtain, and an audience made of wax. The vault is the iron sky, so every hole is a spotlight."""
from lib import *
Q='quick' in sys.argv; r=Room('theatre'); G=rng(7); SZ=1.2; W=10.0; L=32.5
# ---- iron: the back wall behind the stage, the vault, the far wall
P,C=vault(W,6.5,6.2,-.2,L+.1,9,9,ribs=[9.6,13.4,17.2,21.0,24.8,28.6,32.2],ribmat='brass'); r.add(P); r.collide(C,'shell')
def plane(y,sg,x0,x1,z0,z1,nu,nv,**k):
    P=plates(lambda u,v:np.array([x0+(x1-x0)*u,y,z0+(z1-z0)*v]),lambda u,v:np.array([0,sg,0.]),nu,nv,(1,1),mat='shell',rs=.055,**k); r.add(P)
plane(0,1,-W,W,0,12.8,7,5); r.colbox((0,-.3,6.4),(2*W,.6,13),'shell')
plane(L,-1,-W,W,0,12.8,7,5,skip=lambda i,j:i==3 and j==0); r.colbox((0,L+.3,6.4),(2*W,.6,13),'shell')
# ---- stage
r.add([box((0,4.6,SZ-.06),(2*W,9.6,.12),'stage'),box((0,9.86,SZ/2-.02),(12.8,.08,SZ-.04),'panel'),box((0,9.88,SZ-.04),(12.9,.20,.10),'gilt',.02,light='vc')]); r.colbox((0,4.9,SZ/2),(2*W,9.9,SZ),'wood')
# trap she rides up through
r.add([box((-2.6,3.6,SZ+.01),(1.7,1.7,.03),'planks',.01),*[box((-2.6+dx,3.6+dy,SZ+.02),(sx,sy,.05),'brass',.01,light='vc') for dx,dy,sx,sy in((-.9,0,.07,1.87),(.9,0,.07,1.87),(0,-.9,1.87,.07),(0,.9,1.87,.07))]])
# proscenium
arc=[(-6,SZ),(6,SZ)]+[(6*math.cos(t),6.6+1.9*math.sin(t)) for t in np.linspace(0,math.pi,21)]
def pros(y,d,out,mat): r.add(poly_extrude([(-W,0),(W,0),(W,12.7),(-W,12.7)],[out],d,mat),t=(0,y,0))
pros(9.0,.5,arc[::1],'damask')
for sx in(-1,1): r.colbox((sx*8.05,8.75,6.4),(4.1,.55,12.8),'plaster')
r.colbox((0,8.75,10.9),(12.4,.55,4.6),'plaster')
fr=[np.array([6.02,9.02,SZ])]+[np.array([6.02*math.cos(t),9.02,6.6+1.92*math.sin(t)]) for t in np.linspace(0,math.pi,25)]+[np.array([-6.02,9.02,SZ])]
for w,o in((.42,0),(.16,.52)): r.add(sweep(np.array([(-w/2,0),(-w/2*.7,.10),(0,.15),(w/2*.7,.10),(w/2,0)]),[p*np.array([1+o/6.02*(1 if i not in(0,26) or True else 0),1,1])+np.array([0,0,o if p[2]>6.5 else 0]) for i,p in enumerate(fr)],mat='gilt',light='vc',up=(0,1,0)))
r.add(star(.62,.27,5,.14),t=(0,9.26,8.62)); 
for sx in(-1,1):
    for k in range(3): r.add(star(.20-.03*k,.09-.012*k,5,.06),t=(sx*(1.15+.75*k),9.2,8.50-.12*k-.10*k*k))
    r.add(column(6.9,.36,'gilt',18),t=(sx*7.1,9.45,0)); r.colcyl((sx*7.1,9.45,0),.5,6.8,'plaster',8); r.add(column(6.9,.30,'gilt',16),t=(sx*8.5,9.4,0)); r.colcyl((sx*8.5,9.4,0),.42,6.8,'plaster',8)
r.add(sweep(moulding('crown',2.2),[(W-.05,9.05,6.85),(6.6,9.05,6.85)],mat='gilt',light='vc')); r.add(sweep(moulding('crown',2.2),[(-6.6,9.05,6.85),(-W+.05,9.05,6.85)],mat='gilt',light='vc'))
# footlights: brass shells with a flame in each
for k in range(13):
    x=-5.7+11.4*k/12; r.add(lathe([(.02,0),(.10,.02),(.17,.10),(.20,.22),(.19,.22),(.15,.10),(.02,.03)],12,'brass',a0=math.pi*1.05,a1=math.pi*1.95).xf(None,(x,9.62,SZ))); r.add(lathe([(.02,0),(.02,.08),(0,.08)],6,'candle').xf(None,(x,9.52,SZ))); r.flame((x,9.50,SZ+.12),.8,15 if k%2==0 else None,(1,.62,.28))
# ---- the painted cloth, flats and hung stars
r.add(surface(lambda u,v:np.array([-6.9+13.8*u,1.35+.05*math.sin(u*23)*(1-v),SZ+.12+7.6*v]),14,8,'canvas',True,'lm',flip=True,uvscale=1)); r.parts[-1].uv=None
cv=r.parts[-1]; cv.uv=np.array([( (cv.v[i][0]+6.9)/13.8,(cv.v[i][2]-SZ-.12)/7.6) for f in cv.f for i in f]); r.colbox((0,1.35,SZ+3.9),(13.8,.06,7.6),'cloth',who='shot'); r.colbox((0,1.0,SZ+3.9),(18,.5,7.6),'cloth',who='move')
r.add([tube([(-7,1.35,SZ+7.75),(7,1.35,SZ+7.75)],.05,8,'planks'),tube([(-7,1.35,SZ+.1),(7,1.35,SZ+.1)],.05,8,'planks')]+[tube([(x,1.35,SZ+7.75),(x,1.35,12.2)],.012,4,'linen') for x in(-5,0,5)])
def flat(out,x,y,ang,seed):
    R=rotz(ang); p=poly_extrude(out,[],.05,'scenery'); r.add(p,R=R,t=(x,y,SZ)); r.add([box((bx,-.10,1.2),(.07,.07,2.4),'planks') for bx in(-.8,.8)]+[tube([(bx,-.12,1.7),(bx,-1.0,.03)],.03,5,'planks') for bx in(-.8,.8)],R=R,t=(x,y,SZ)); zs=max(p[1] for p in out); xs=[p[0] for p in out]; r.collide(box((0,-.02,zs*.46),(max(xs)-min(xs)-.2,.12,zs*.92)).xf(R,(x,y,SZ)),'wood')
def cloud(w,h,seed):
    g=rng(seed); top=[]; n=5
    for k in range(n):
        cx=-w/2+w*(k+.5)/n; rr=w/n*.62; hz=h*(.55+.45*math.sin(math.pi*(k+.5)/n))+g.normal()*.08
        for t in np.linspace(math.pi*.86,math.pi*.14,6): top.append((cx+rr*math.cos(t),hz-rr+rr*math.sin(t)*1.0))
    return [(-w/2,0),(w/2,0)]+[(min(w/2,max(-w/2,x)),z) for x,z in top[::-1]]
def roofs(w,h,seed):
    g=rng(seed); o=[(-w/2,0),(w/2,0)]; x=w/2
    while x>-w/2+.05:
        d=min(.7+g.random()*.5,x+w/2); hh=h*(.55+.45*g.random()); o+=[(x,hh),(x-d/2,hh+.45),(x-d+.001,hh)]; x-=d
    return o
flat(cloud(3.2,3.0,1),-6.7,5.4,.18,1); flat(cloud(3.0,2.7,2),6.6,6.2,-.22,2); flat(roofs(3.0,2.2,3),-6.9,2.9,.08,3); flat(roofs(3.4,2.6,4),6.5,3.0,-.06,4)
S_=[(0,5.3,.62),(-2.2,6.3,.36),(1.9,6.7,.38),(-.9,7.3,.3),(3.4,5.0,.34),(-3.9,4.9,.34),(1.0,4.2,.30),(-1.9,3.9,.36),(2.8,3.3,.28),(-4.6,6.8,.3),(-.2,2.7,.42)]
for i,(x,z,s) in enumerate(S_): r.add(star(s,s*.43,5,.07,'gilt').xf(rotz((G.random()-.5)*.5)),t=(x,2.5+(i%3)*.55,SZ+z)); r.add(tube([(x,2.5+(i%3)*.55,SZ+z+s),(x,2.5+(i%3)*.55,12)],.007,4,'linen'))
# a prop ladder that goes nowhere, up to the biggest star
a,b=np.array([1.55,4.3,SZ]),np.array([.25,2.7,SZ+4.7]); d=(b-a); s_=np.array([.24,0,0])
r.add([tube([a+k*s_,b+k*s_],.035,6,'planks') for k in(-1,1)]+[tube([a+d*t-s_,a+d*t+s_],.022,5,'planks') for t in np.linspace(.05,.97,15)])
# prop table with the colander on it; Mum's chalk on the crate behind
r.add([box((4.1,4.4,SZ+.82),(1.5,.8,.06),'mahogany',.015)]+[box((4.1+sx*.65,4.4+sy*.32,SZ+.4),(.07,.07,.8),'mahogany',.01) for sx in(-1,1) for sy in(-1,1)]); r.colbox((4.1,4.4,SZ+.42),(1.5,.8,.84),'wood'); r.mark('gun',(4.0,4.4,SZ+.92))
ch,w=text('MIND THE AUDIENCE',.17,'linen',.11,3); c2,w2=text('- O.',.17,'linen',.11,4)
r.add(box((4.15,3.35,SZ+.85),(2.7,.5,1.7),'planks',.02)); r.colbox((4.15,3.35,SZ+.85),(2.7,.5,1.7),'wood'); r.add([ch.xf(rotz(math.pi),(4.15+w/2,3.62,SZ+1.28)),c2.xf(rotz(math.pi),(4.15-w/2+w2+.1,3.62,SZ+1.0))]); r.light((4.1,4.6,SZ+2.2),26,(1,.62,.3),.1)
def cl(c,n,seed,sp=.14,pw=11):
    g=rng(seed)
    for k in range(n): a=k*2.4+g.random(); d_=sp*math.sqrt(k); h=.10+.18*g.random(); q=np.array(c,float)+[d_*math.cos(a),d_*math.sin(a),0]; r.add(candle(h,.024+.014*g.random(),seed=seed*17+k),t=q); r.flame(q+[0,0,h+.05],.85+.3*g.random(),pw if k%2==0 else None)
cl((4.62,4.4,SZ+.85),4,1); cl((-4.6,7.3,SZ),7,2,.17); cl((5.0,7.7,SZ),6,3,.16); cl((-5.4,2.3,SZ),5,4); cl((-1.2,2.0,SZ),4,9); cl((2.7,1.9,SZ),4,10)
tr,_=ph_model('treasure_chest',maxtris=900,default='planks'); r.add(tr,t=(-4.9,3.9,SZ),R=rotz(.6),sc=[1.0]*3); r.colbox((-4.9,3.9,SZ+.3),(.9,.7,.6),'wood',rotz(.6)); hs,_=ph_model('horse_statue_01',maxtris=2200,default='brass')
r.add(hs,t=(-3.9,6.6,SZ),R=rotz(2.4),sc=[2.6]*3)
# ---- house curtain: two halves that the game draws apart; fixed legs and swags
for sx,k in((-1,'curtL'),(1,'curtR')):
    c=curtain([(sx*x,.0) for x in np.linspace(0,6.25,26)],0,7.3,.20,.60,'velvet',3+sx,nz=7,flare=.10); r.instance(k,c,(-sx*6.25,8.45,SZ+.04))
    r.add(curtain([(sx*x,8.62+.02*x) for x in np.linspace(4.9,6.15,8)],SZ+.05,8.0,.13,.40,'velvet',9+sx,nz=8,flare=.1))
for k in range(5):
    x0=-6+k*2.4; vs=[]; n=10; m=6
    def sw(u,v,x0=x0): return np.array([x0+2.4*u,8.80+.16*math.sin(v*math.pi*3.2)*(.5+.5*math.sin(math.pi*u)),7.95+.55*math.sin(math.pi*(k+u)/5)-.10-(.16+.95*math.sin(math.pi*u))*v])
    r.add(surface(sw,n,m,'velvet',True,'lm')); r.add(surface(lambda u,v,f=sw:f(u,1)+np.array([0,.03,-.13*v]),n,1,'gilt',True,'vc')); r.add(surface(lambda u,v,f=sw:f(u,1)+np.array([0,.03,-.13*v]),n,1,'gilt',True,'vc',flip=True))
# ---- the house: floor, aisle, steps
r.add(box((0,(9.8+L)/2,-.1),(2*W,L-9.8,.2),'parquet')); r.colbox((0,(9.8+L)/2,-.1),(2*W+1,L-9.6,.2),'wood'); r.add(box((0,(10.4+L)/2,.008),(1.9,L-10.4,.02),'velvet')); r.add([box((s*1.0,(10.4+L)/2,.012),(.09,L-10.4,.02),'gilt',light='vc') for s in(-1,1)])
for sx in(-1,1):
    for k in range(5): r.add(box((sx*5.4,10.05+.36*k,(SZ-.24*(k+.0))/2-.12*0),(1.7,.38,SZ-.24*k),'panel',.01))
    r.collide(Part([(sx*5.4-.85,12.0,0),(sx*5.4+.85,12.0,0),(sx*5.4+.85,9.75,SZ+.01),(sx*5.4-.85,9.75,SZ+.01)],[(0,1,2,3)]),'wood','move')
# seats
def seat():
    b=[]; n=9
    pr=[(.25*math.cos(t),.62+.32*math.sin(t)) for t in np.linspace(math.pi,0,n)]; bk=poly_extrude([(-.25,.40),(.25,.40)]+pr[::-1],[],.07,'velvet',light='vc'); b.append(bk.xf(rotx(-.10),(0,-.22,.0))); b.append(sweep(np.array([(-.02,-.03),(.02,-.03),(.02,.05),(-.02,.05)]),[np.array([p[0]*1.04,-.215-.10*(p[1]-.4)-.03,p[1]+.02]) for p in pr],mat='gilt',light='vc',up=(0,1,0))); b.append(box((0,.03,.42),(.50,.46,.12),'velvet',.03,light='vc'))
    for sx in(-1,1): b+= [box((sx*.29,.0,.62),(.06,.44,.05),'mahogany',light='vc'),box((sx*.29,.02,.31),(.05,.40,.62),'ironrib',light='vc')]
    d={}; [d.setdefault(p.mat,[]).append(p) for p in b]; return [merge(v) for v in d.values()]
st=seat(); seats=[]; RY=[13.4+1.5*i for i in range(9)]
for y in RY:
    for sx in(-1,1):
        for k in range(9): x=sx*(1.65+.62*k); r.instance('seat',st,(x,y,0),rotz(math.pi)); seats.append((x,y,0))
        r.colbox((sx*4.13,y+.05,.42),(5.62,.62,.84),'wood')
r.mark('seats',seats)
# ---- side walls: arcade, a tier of boxes, gilt fronts
bays=[12.6,16.5,20.4,24.3,28.2]
for sx in(-1,1):
    hol=[arch(y,.0,2.0,1.5,10) for y in bays]+[arch(y,3.35,2.7,1.5,12) for y in bays]
    w=poly_extrude([(9.6,0),(L,0),(L,6.7),(9.6,6.7)],hol,.35,'damask'); r.add(w,R=rotz(math.pi/2),t=(sx*W+(.0 if sx<0 else .35),0,0))
    # collision with the box openings left open to bullets
    r.colbox((sx*(W+.2),(9.6+L)/2,3.4),(.4,L-9.6,6.8),'plaster')
    r.add(box((sx*(W+1.2),(9.6+L)/2,3.3),(.1,L-9.6,6.8),'wallpaper')); r.add(box((sx*(W+.7),(9.6+L)/2,3.22),(1.1,L-9.6,.12),'planks'))
    for i,y in enumerate(bays):
        a=np.linspace(-1.5,1.5,13); f=[np.array([sx*(W-.10-.55*math.cos(t/1.5*math.pi/2)**.8),y+t,0]) for t in a]
        r.add(surface(lambda u,v,f=f:f[min(12,int(round(u*12)))]+np.array([0,0,3.05+.95*v]),12,3,'velvet',True,'vc',flip=sx<0)); r.add(surface(lambda u,v,f=f:f[min(12,int(round(u*12)))]+np.array([0,0,3.05+.95*v]),12,3,'velvet',True,'vc',flip=sx>0))
        for z,rr in((4.02,.055),(3.05,.07),(3.55,.025)): r.add(tube([p+[0,0,z] for p in f],rr,6,'gilt'))
        r.add(surface(lambda u,v,f=f:np.array([sx*W+(f[min(12,int(round(u*12)))][0]-sx*W)*v,f[min(12,int(round(u*12)))][1],3.04]),12,1,'gilt',False,'vc')); r.add(surface(lambda u,v,f=f:np.array([sx*W+(f[min(12,int(round(u*12)))][0]-sx*W)*v,f[min(12,int(round(u*12)))][1],3.04]),12,1,'gilt',False,'vc',flip=True))
        for q in(3,6,9): r.add(star(.15,.065,5,.03).xf(rotz(-sx*math.pi/2),f[q]+[-sx*.03,0,3.78]))
        for q in(-1,1): r.add(curtain([(sx*(W+.12),y+q*t) for t in(.75,1.0,1.3)],3.4,6.0,.05,.2,'velvet',int(y)+q,nz=5,light='vc'))
        for zz in(0,3.35): r.add(sweep(np.array([(-.09,-.02),(.09,-.02),(.06,.07),(-.06,.07)]),[np.array([sx*(W-.0),p[0],p[1]]) for p in arch(y,zz,2.1 if zz==0 else 2.8,1.5,12)],mat='gilt',light='vc',up=(-sx,0,0)))
        r.light((sx*(W+.6),y,4.9),13,(1,.52,.22),.2)
    for y in [10.7,14.55,18.45,22.35,26.25,30.2]:
        r.add([box((sx*(W-.10),y,3.3),(.24,.50,6.6),'panel',.03),box((sx*(W-.13),y,6.35),(.32,.62,.34),'gilt',.05,light='vc'),box((sx*(W-.13),y,.2),(.32,.62,.4),'mahogany',.03)]); r.colbox((sx*(W-.1),y,3.3),(.26,.54,6.6),'plaster')
        q=np.array([sx*(W-.55),y,2.35]); r.add([tube([q+[sx*.32,0,-.1],q+[sx*.12,0,-.2],q],.022,6,'brass'),lathe([(0,0),(.05,.0),(.09,.05),(.1,.09),(.05,.03),(0,.03)],10,'brass').xf(None,q),candle(.22,.03,seed=int(y)).xf(None,q+[0,0,.03])]); r.flame(q+[0,0,.29],1.05,24)
    r.add(sweep(moulding('crown',2.0),[(sx*(W-.02),9.6,6.5),(sx*(W-.02),L,6.5)][::int(-sx)],mat='gilt',light='vc'))
r.mark('sc',[(sx*(W-.55),y,2.6) for sx in(-1,1) for y in [10.7,14.55,18.45,22.35,26.25,30.2]]); r.mark('boxes',[(sx*(W+.45),y,3.3) for sx in(-1,1) for y in bays])
# ---- chandeliers
for i,y in enumerate((15.6,23.8)): ringlight(r,(0,y,8.2),[(1.7,0,18),(1.1,.62,11),(.55,1.15,6)],60,'brass',i+1,12.6)
r.mark('ch',[(0,15.6,8.4),(0,23.8,8.4)])
# ---- the doors out, under the Chandler's own box
r.add([box((sx*.68,L-.16,1.55),(1.32,.14,3.1),'mahogany',.02) for sx in(-1,1)]+[box((sx*.68+dx,L-.25,z),(.44,.06,h),'mahogany',.03) for sx in(-1,1) for dx in(-.3,.3) for z,h in((.75,1.0),(2.1,1.35))]+[lathe([(0,0),(.05,.01),(.06,.05),(.03,.08),(0,.08)],10,'brass').xf(rotx(math.pi/2),(sx*.12,L-.25,1.25)) for sx in(-1,1)]); r.colbox((0,L-.2,1.6),(2.7,.3,3.2),'wood')
r.add([box((sx*1.62,L-.22,1.75),(.42,.36,3.5),'gilt',.05,light='vc') for sx in(-1,1)]+[box((0,L-.24,3.42),(3.9,.42,.34),'gilt',.05,light='vc')]); r.mark('door',(0,L-1.2,0))
bx=[np.array([2.6*math.cos(t),L-1.55*math.sin(t),0]) for t in np.linspace(math.pi,0,15)]
for z,rr in((4.25,.09),(5.2,.06)): r.add(tube([p+[0,0,z] for p in bx],rr,7,'gilt'))
r.add(surface(lambda u,v:bx[int(round(u*14))]+np.array([0,0,4.25+.95*v]),14,2,'velvet',True,'vc')); r.add(surface(lambda u,v:bx[int(round(u*14))]*np.array([1-v,1,1])+np.array([0,(L-bx[int(round(u*14))][1])*v*0,4.22]),14,1,'gilt',False,'vc')); r.colbox((0,L-.7,4.7),(4.6,1.4,1.0),'wood')
r.add(curtain([(x,L-.2) for x in(-2.4,-1.9,-1.4)],4.3,8.0,.09,.3,'velvet',21)); r.add(curtain([(x,L-.2) for x in(1.4,1.9,2.4)],4.3,8.0,.09,.3,'velvet',22)); r.add(star(.5,.22,5,.1),t=(0,L-.5,8.1)); r.add([box((0,L-.6,8.0-.0),(5.2,.9,.16),'gilt',.03,light='vc')])
hn,_=ph_model('Megaphone_01',maxtris=1500,default='brass'); r.mark('horn',(0,L-.9,5.6)); r.light((0,L-1.0,6.6),22,(1,.55,.25),.2)
r.add(lathe([(.04,0),(.05,.2),(.09,.42),(.18,.62),(.34,.76),(.38,.79),(.36,.80),(.16,.62),(.06,.4)],22,'brass').xf(rotx(1.75),(0,L-.45,5.75)))
r.light((0,L-2.6,2.6),30,(1,.6,.28),.3)
for x in(-5.2,-2.6,0,2.6,5.2): r.light((x,2.5,SZ+.35),42,(1,.66,.34),.15); r.light((x,2.6,SZ+8.4),34,(1,.66,.34),.2)
r.mark('start',(-2.6,3.6,SZ)); r.build(lm=1536,spp=64,vcspp=32,quick=Q,ambient=(.0032,.0030,.0040),gain=3.0,bounds=((-10,.2,0),(10,32.4,11.5)))
