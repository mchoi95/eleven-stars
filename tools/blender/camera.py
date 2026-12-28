"""Linnet's bedroom. White, round, kept just as it was. A pinhole in the shutter; the picture falls on the east wall."""
from lib import *
Q='quick' in sys.argv; r=Room('camera'); G=rng(3); R=5.4; H=3.3
def cyl(a,z,rad=R): return np.array([rad*math.cos(a),rad*math.sin(a),z])
AD=math.radians(6.2)   # half angle of the doors
# wall with two doorways (south in, east out) and the round shutter to the west
def wall(a0,a1,z0,z1,n,nz=3): r.add(surface(lambda u,v:cyl(a0+(a1-a0)*u,z0+(z1-z0)*v),n,nz,'plaster',True,'lm',flip=True))
S0=-math.pi/2; E0=0.0; dh=2.25
wall(S0+AD,E0-AD,0,H,12); wall(E0+AD,S0+TAU-AD,0,H,44); wall(S0-AD,S0+AD,dh,H,2,2); wall(E0-AD,E0+AD,dh,H,2,2)
r.add(surface(lambda u,v:np.array([R*math.cos(TAU*u)*math.cos(v*math.pi/2),R*math.sin(TAU*u)*math.cos(v*math.pi/2),H+2.0*math.sin(v*math.pi/2)]),48,10,'plaster',True,'lm',flip=True))
r.collide(surface(lambda u,v:cyl(TAU*u,-.1+(H+.2)*v),40,1),'plaster'); r.collide(surface(lambda u,v:np.array([R*math.cos(TAU*u)*math.cos(v*math.pi/2),R*math.sin(TAU*u)*math.cos(v*math.pi/2),H+2.0*math.sin(v*math.pi/2)]),24,6),'plaster')
v=[(0,0,0)]+[(R*1.02*math.cos(TAU*k/48),R*1.02*math.sin(TAU*k/48),0) for k in range(48)]; r.add(Part(v,[(0,1+k,1+(k+1)%48) for k in range(48)],[(x/2.2,y/2.2) for f in [(0,1+k,1+(k+1)%48) for k in range(48)] for x,y,_ in [v[i] for i in f]],'planks',False,'lm')); r.colbox((0,0,-.15),(12,12,.3),'wood')
def ringrun(z,prof,mat,a0,a1,n=40,light='lm'): r.add(sweep(prof,[cyl(a,z,R-.005) for a in np.linspace(a0,a1,n)],mat=mat,light=light))
gapless=[(S0+AD+.02,E0-AD-.02,14),(E0+AD+.02,S0+TAU-AD-.02,48)]
for a0,a1,n in gapless:
    ringrun(0,np.array([(0,0),(0,.20),(.02,.22),(.05,.20),(.05,0)]),'plaster',a0,a1,n); ringrun(1.02,np.array([(0,-.05),(0,.05),(.03,.05),(.055,.02),(.03,-.04)]),'plaster',a0,a1,n)
    m=int((a1-a0)/.105)
    for k in range(m+1): a=a0+(a1-a0)*k/m; r.add(box((0,0,0),(.05,.03,.80),'plaster',.008).xf(rotz(a-math.pi/2),cyl(a,.61,R-.012)))
ringrun(H,np.array([(0,-.10),(0,.10),(.05,.12),(.10,.06),(.06,.0),(.05,-.08)]),'plaster',0,TAU-.001,64)
for k in range(24): a=TAU*(k+.5)/24; r.add(star(.10,.045,5,.02,'gilt').xf(rotz(a-math.pi/2),cyl(a,H-.32,R-.02)))
# doors
def door(a,mat,kn,key=None):
    B=rotz(a-math.pi/2); w=2*R*math.sin(AD)-.02; ps=[box((0,0,dh/2),(w,.06,dh-.02),mat,.01)]+[box((dx,-.035,z),(w*.36,.02,hh),mat,.02) for dx in(-w*.23,w*.23) for z,hh in((.62,.85),(1.62,.9))]
    c=cyl(a,0,R*math.cos(AD)+.02)
    if key: r.instance(key,[merge([p.set(light='vc') for p in ps] if hasattr(ps[0],'set') else ps),lathe([(0,0),(.03,.0),(.035,.03),(.012,.05),(0,.05)],10,'brass').xf(rotx(math.pi/2),(-w*.42,-.04,1.05))],tuple(c),B)
    else: r.add([p.xf(B,c) for p in ps]); r.add(lathe([(0,0),(.03,.0),(.035,.03),(.012,.05),(0,.05)],10,'brass').xf(B@rotx(math.pi/2),B@np.array([-w*.42,-.04,1.05])+c))
    f=[(-w/2-.06,0),(-w/2-.06,dh+.05),(w/2+.06,dh+.05),(w/2+.06,0)]
    r.add([box((sx*(w/2+.05),-.02,dh/2),(.10,.10,dh),'plaster',.015).xf(B,c) for sx in(-1,1)]+[box((0,-.03,dh+.05),(w+.26,.14,.12),'plaster',.02).xf(B,c)])
door(S0,'mahogany',1); door(E0,'plaster',1,'jib')
r.mark('exit',(R-.8,0,0)); r.add([box((R+1.4,0,1.2),(.1,3,2.6),'black'),box((R+.8,-.75,1.2),(1.4,.1,2.6),'black'),box((R+.8,.75,1.2),(1.4,.1,2.6),'black'),box((R+.8,0,-.02),(1.6,1.6,.04),'planks'),box((R+.8,0,2.45),(1.6,1.6,.1),'black')])
# the shutter, and the hole somebody made with a nail
hz=1.72; X=-R+.10; WB=rotz(math.pi/2); disc=lambda rr,x,mat,n=36:Part([(x,rr*math.cos(TAU*k/n),hz+rr*math.sin(TAU*k/n)) for k in range(n)],[tuple(range(n))],[(.5+.35*math.cos(TAU*k/n),.5+.35*math.sin(TAU*k/n)) for k in range(n)],mat,False,'lm')
r.add(disc(.86,X,'shellblue')); r.collide(box((X-.02,0,hz),(.1,1.7,1.7)),'metal','shot'); r.add([tube([(X+.01,rr*math.cos(t),hz+rr*math.sin(t)) for t in np.linspace(0,TAU,41)[:-1]],w,8,mat,True) for rr,w,mat in((.90,.07,'gilt'),(.98,.035,'gilt'),(.60,.012,'ironrib'))])
r.add([rivet(np.array([X+.01,.76*math.cos(TAU*k/16),hz+.76*math.sin(TAU*k/16)]),np.array([1.,0,0]),.032) for k in range(16)]+[box((X+.02,0,hz),(.03,.05,1.5),'ironrib',.005),box((X+.02,0,hz),(.03,1.5,.05),'ironrib',.005)]+[lathe([(.018,0),(.034,.004),(.040,.018),(.022,.012)],14,'brass').xf(roty(math.pi/2),(X+.035,.16,hz+.18))]); r.mark('hole',(X+.05,.16,hz+.18))
# window seat, steps and her spyglass
r.add([box((X+.42,0,.22),(.80,2.3,.44),'plaster',.03),box((X+.42,0,.49),(.76,2.2,.12),'damask',.05)]); r.colbox((X+.42,0,.28),(.80,2.3,.56),'wood')
for y,m in((-.82,'velvet'),(.86,'wool')): r.add(box((0,0,0),(.16,.44,.40),m,.07).xf(roty(-.35),(X+.20,y,.76)))
sp=lathe([(.022,0),(.026,.0),(.026,.20),(.032,.205),(.032,.42),(.040,.425),(.040,.62),(.034,.62),(.034,.60)],16,'brass').xf(roty(-math.pi/2)@np.eye(3)); r.add(sp,t=(X+1.22,.16,1.62),R=roty(-.16)); r.add([tube([(X+.98,.16,1.58),(X+.98+.42*math.cos(a),.16+.42*math.sin(a),.0)],.016,6,'mahogany') for a in(.5,2.6,4.7)]+[lathe([(0,0),(.05,0),(.04,.05),(.02,.09),(0,.09)],10,'brass').xf(None,(X+.98,.16,1.53))]); r.colcyl((X+.98,.16,0),.22,1.5,'wood',8)
# what she wrote, over the bed, in crayon
def bend(t,w,z,a0): t.v=np.array([cyl(a0-(p[0]-w/2)/(R-.03),z+p[2],R-.025+p[1]*.5) for p in np.asarray(t.v)]); return t
for s,z,hh in(("YOU HAVE TO PUT OUT",2.42,.23),("THE LIGHT TO SEE IT",2.04,.23)): t,w=text(s,hh,'redwool',.10,int(z*10),light='lm'); r.add(bend(t,w,z,.86))
# ---- bed
bx,by=0,R-1.62; ps=[]
for sy,h in((1,1.28),(-1,.86)):
    y=by+sy*1.02; ps+=[tube([(sx*.62,y,0),(sx*.62,y,h)],.028,8,'brass') for sx in(-1,1)]+[tube([(-.62,y,h-.05)]+[(.62*math.sin(t),y,h-.05+.22*math.cos(t)) for t in np.linspace(-math.pi/2,math.pi/2,11)]+[(.62,y,h-.05)],.022,8,'brass'),tube([(-.62,y,.42),(.62,y,.42)],.018,6,'brass')]+[tube([(x,y,.42),(x,y,h-.05+.22*math.sqrt(max(0,1-(x/.62)**2)))],.011,5,'brass') for x in(-.4,-.2,0,.2,.4)]+[lathe([(0,0),(.045,.03),(.05,.06),(.03,.09),(0,.11)],10,'brass').xf(None,(sx*.62,y,h)) for sx in(-1,1)]
r.add(ps); r.add([box((0,by,.40),(1.18,2.0,.20),'linen',.05),box((0,by+.72,.58),(.74,.40,.14),'linen',.065)])
qm=['wool','damask','velvet','linen','leather','wallpaper']; 
def qs(u,v): x=-.70+1.4*u; y=by-1.06+1.45*v; d=max(0,abs(x)-.56); e=max(0,(by-.98)-y); return np.array([math.copysign(min(abs(x),.62),x),max(y,by-1.03),.545+.018*math.sin(x*9+y*4)*math.sin(y*7)-2.2*d-1.5*e])
for i in range(7):
    for j in range(7): r.add(surface(lambda u,v,i=i,j=j:qs((i+u)/7,(j+v)/7),2,2,qm[(i*2+j*3+(i*j)%2)%6],True,'lm'))
r.colbox((0,by,.35),(1.3,2.15,.7),'cloth')
r.add([tube([(.42*math.cos(t),by+.30+.42*math.sin(t),3.05) for t in np.linspace(0,TAU,17)[:-1]],.018,6,'brass',True),tube([(0,by+.3,3.05+.0),(0,by+.3,5.0)],.008,4,'brass')]+[tube([(0,by+.3,3.35),(.42*math.cos(a),by+.3+.42*math.sin(a),3.05)],.006,4,'brass') for a in np.linspace(0,TAU,5)[:-1]])
for sx in(-1,1):
    def cn(u,v,sx=sx):
        t=math.pi/2-sx*(.10+u*2.0); k=v**.8; ro=.42; top=np.array([ro*math.cos(t)*1.0,ro*math.sin(t)]); f=.05*math.sin(u*40)*(.35+k); bot=np.array([sx*(.74+.10*math.sin(u*5)+f),1.15-1.9*u*.62]); p=top*(1-k)+bot*k; return np.array([p[0]+f*.4,by+.30+p[1]-.35*k*0,3.05-2.95*v])
    r.add(surface(cn,34,10,'linen',True,'lm')); r.add(surface(lambda u,v,cn=cn:cn(u,v)+np.array([0,0,0]),34,10,'linen',True,'lm',flip=True))
# ---- small table with the one candle
tx,ty=1.35,1.25; r.add([lathe([(0,.66),(.46,.66),(.47,.68),(.46,.70),(0,.70)],28,'mahogany'),lathe([(.03,0),(.05,.05),(.03,.14),(.045,.34),(.03,.60),(.06,.66)],12,'mahogany'),*[tube([(0,0,.12),(.18*math.cos(a),.18*math.sin(a),.08),(.30*math.cos(a),.30*math.sin(a),.01)],.022,6,'mahogany') for a in(.3,2.4,4.5)]],t=(tx,ty,0)); r.colcyl((tx,ty,0),.44,.8,'wood',10)
r.add([lathe([(0,0),(.10,0),(.12,.02),(.115,.03),(.04,.02),(.03,.05),(.022,.06),(0,.06)],14,'brass').xf(None,(tx,ty,.70)),tube([(tx+.10,ty,.72),(tx+.16,ty,.74),(tx+.16,ty,.78),(tx+.10,ty,.75)],.007,5,'brass'),candle(.17,.022,seed=5).xf(None,(tx,ty,.745))]); r.flame((tx,ty,.965),1.25,None); r.light((tx,ty,1.02),190,(1,.70,.42),.035); r.mark('candle',(tx,ty,.9))
ts,_=ph_model('tea_set_01',maxtris=1600,default='plaster'); r.add(ts,t=(tx-.22,ty-.12,.70),R=rotz(1.1))
for a,d in((2.6,.86),(5.0,.90)): c,_=ph_model('painted_wooden_stool',maxtris=700,default='planks'); r.add(c,t=(tx+d*math.cos(a),ty+d*math.sin(a),0),R=rotz(a)); r.colcyl((tx+d*math.cos(a),ty+d*math.sin(a),0),.2,.45,'wood',8)
# ---- toys: a horse on rockers, a doll's city under a lid, trunk, shelf
hs,_=ph_model('horse_statue_01',maxtris=2600,default='linen'); 
for p in hs: p.mat='linen'
hx,hy=-2.35,2.35; HR=rotz(2.2); r.add(hs,t=(hx,hy,.20),R=HR,sc=[4.3]*3); r.add([sweep(np.array([(-.03,-.035),(.03,-.035),(.03,.035),(-.03,.035)]),[HR@np.array([sx*.17,.62*math.sin(t),.62-.60*math.cos(t)*1.0])+np.array([hx,hy,0]) for t in np.linspace(-1.0,1.0,13)],mat='mahogany',light='vc',up=(0,0,1)) for sx in(-1,1)]+[tube([HR@np.array([-.17,y,.10])+[hx,hy,0],HR@np.array([.17,y,.10])+[hx,hy,0]],.018,6,'mahogany') for y in(-.25,.25)]); r.colcyl((hx,hy,0),.42,.9,'wood',8)
dx,dy=2.75,-2.35; r.add([box((dx,dy,.30),(1.25,.95,.60),'mahogany',.02),box((dx,dy,.62),(1.32,1.02,.05),'planks',.01)]); r.colbox((dx,dy,.5),(1.3,1.0,1.0),'wood')
g=rng(6)
for k in range(46):
    a=g.random()*TAU; q=.36*math.sqrt(g.random()); x,y=dx+q*math.cos(a)*1.15,dy+q*math.sin(a)*1.0; w,d,h=.045+.03*g.random(),.045+.03*g.random(),.06+.11*g.random()*(1.2-q); r.add(box((x,y,.645+h/2),(w,d,h),['brick','slate','plaster','darkbrick'][k%4],light='vc')); r.add(poly_extrude([(-w*.56,0),(w*.56,0),(0,.035)],[],d*1.06,'slate',light='vc').xf(None,(x,y-d*.53,.645+h)))
for k in range(8): r.add(tube([(dx+.50*math.cos(TAU*k/8)*math.cos(t),dy+.42*math.sin(TAU*k/8)*math.cos(t),.65+.44*math.sin(t)) for t in np.linspace(0,math.pi/2,9)],.006,4,'brass'))
for z,c in((0,1),(.45,.89),(.9,.62)): r.add(tube([(dx+.50*c*math.cos(t),dy+.42*c*math.sin(t),.65+.44*math.sqrt(1-c*c)) for t in np.linspace(0,TAU,25)[:-1]],.006 if z else .012,4,'brass',True))
tr,_=ph_model('treasure_chest',maxtris=900,default='planks'); r.add(tr,t=(-1.35,4.35,0),R=rotz(-.25)); r.colbox((-1.35,4.35,.3),(.9,.6,.6),'wood',rotz(-.25))
sh,_=ph_model('wooden_bookshelf_worn',maxtris=1500,default='planks'); a=2.18*math.pi/1.5-.0; a=-2.35; r.add(sh,t=cyl(a,0,R-.30),R=rotz(a+math.pi/2+math.pi)); bk,_=ph_model('book_encyclopedia_set_01',maxtris=900,default='leather'); BR=rotz(a+math.pi/2+math.pi)
for z,dx_,s_ in((.30,-.12,1.0),(.94,.14,.95),(1.27,-.20,.9)): r.add([p for p in [q.xf(BR,cyl(a,z,R-.30)+BR@np.array([dx_,0,0]),[s_]*3) for q in ph_model('book_encyclopedia_set_01',maxtris=700,default='leather')[0]]])
r.colbox(tuple(cyl(a,.9,R-.30)),(1.1,.5,1.8),'wood',rotz(a+math.pi/2))
ck,_=ph_model('mantel_clock_01',maxtris=1200,default='mahogany'); r.add(ck,t=(1.45,R-1.25,.76),R=rotz(-.3)); r.add([box((1.45,R-1.25,.73),(.62,.42,.05),'mahogany',.01)]+[box((1.45+sx*.26,R-1.25+sy*.16,.36),(.04,.04,.71),'mahogany') for sx in(-1,1) for sy in(-1,1)]); r.colbox((1.45,R-1.25,.4),(.62,.42,.8),'wood')
ch,_=ph_model('painted_wooden_chair_01',maxtris=900,default='planks'); r.add(ch,t=(-3.3,-2.3,0),R=rotz(-.9)); r.colbox((-3.3,-2.3,.4),(.5,.5,.9),'wood')
# rug
def rug(rr0,rr1,m,z): v=[]; n=40; r.add(lathe([(rr0,z),(rr1,z)],n,m,light='lm')) if rr0>0 else r.add(Part([(0,0,z)]+[(rr1*math.cos(TAU*k/n),rr1*math.sin(TAU*k/n),z) for k in range(n)],[(0,1+k,1+(k+1)%n) for k in range(n)],None,m,False,'lm'))
rug(0,1.35,'velvet',.012); 
r.add(tube([(1.36*math.cos(t),1.36*math.sin(t),.014) for t in np.linspace(0,TAU,41)[:-1]],.03,6,'gilt',True)); r.add([star(.55,.24,5,.012,'gilt').xf(rotx(-math.pi/2),(0,0,.022))])
# ---- drawings pinned up
def pic(i,a,z,s,tilt):
    u0,v0=(i%3)/3,1-(i//3+1)/2; e=.004; B=rotz(a-math.pi/2)@roty(tilt); c=cyl(a,z,R-.03); q=[(-s/2,0,-s/2),(s/2,0,-s/2),(s/2,0,s/2),(-s/2,0,s/2)]; r.add(Part([B@np.array(p)+c for p in q],[(0,1,2,3)],[(u0+e,v0+e),(u0+1/3-e,v0+e),(u0+1/3-e,v0+.5-e),(u0+e,v0+.5-e)],'print',False,'lm')); r.add(lathe([(0,0),(.012,.0),(.008,.012),(0,.014)],7,'brass').xf(B@rotx(math.pi/2),c+B@np.array([0,-.005,s/2-.025])))
for i,a,z,s,t in((0,2.50,1.72,.62,.04),(1,2.36,1.90,.56,-.05),(5,2.24,1.62,.50,.03),(4,3.74,1.70,.60,-.03),(2,-1.98,1.66,.56,.05),(3,3.90,1.88,.54,.06),(1,-1.20,1.75,.50,-.04),(0,-1.08,1.52,.44,.06)): pic(i,a,z,s,t)
# ---- a mobile of folded birds: nobody here has ever seen one
def bird(s):
    w=.24*s; L=.16*s; v=[(0,-L,0),(0,L*.8,.02),(w,-.02,.09*s),(-w,-.02,.09*s),(0,L*1.5,.05),(.06*s,L*1.35,.02),(-.06*s,L*1.35,.02),(0,0,-.05*s)]; f=[(0,2,1),(0,1,3),(0,7,2),(0,3,7),(1,2,7),(1,7,3),(1,5,4),(1,4,6)]; p=Part(v,f+[tuple(q[::-1]) for q in f],None,'linen',False,'vc'); return p
mx,my,mz=-.6,-.75,4.35; r.add([tube([(mx,my,mz),(mx,my,5.3)],.006,4,'brass')])
for k in range(11):
    a=TAU*k/11*1.0; rr=.35+.55*((k*5)%11)/11; L=.55+.9*((k*7)%11)/11; r.add(tube([(mx,my,mz),(mx+rr*math.cos(a),my+rr*math.sin(a),mz-.06)],.005,4,'brass')); r.instance('bird',[bird(.8).xf(None,(0,0,-L)),tube([(0,0,0),(0,0,-L+.03)],.0022,3,'linen')],(mx+rr*math.cos(a),my+rr*math.sin(a),mz-.06),rotz(a+math.pi*.5))
r.mark('start',(0,-R+1.0,0)); r.build(lm=1536,spp=128,vcspp=48,quick=Q,ambient=(.0030,.0032,.0042),gain=2.6,bounds=((-R,-R,.1),(R,R,5.2)))
