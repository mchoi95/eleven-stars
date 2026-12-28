"""The ballroom: a round room, ankle deep in black water, that has been dancing for sixty years. Mirrors throw daylight back."""
from lib import *
Q='quick' in sys.argv; r=Room('ballroom'); G=rng(11); R=13.0; N=16; da=TAU/N; bw=2*R*math.tan(da/2)
A=lambda k:math.pi/2+da*k   # bay 0 is the way out, bay 8 the way in
WIN=(2,6,10,14); DOOR=(0,8)
def bay(k): return rotz(A(k)-math.pi/2)
arcn=16
for k in range(N):
    B=bay(k); at=lambda x,y,z:tuple(B@np.array([x,R+y,z])); door=k in DOOR; win=k in WIN
    if door: h=arch(0,0,3.0,3.1,arcn)
    elif win: h=arch(0,.75,3.0,3.7,arcn)
    else: h=arch(0,.70,3.1,3.7,arcn)
    r.add(poly_extrude([(-bw/2,0),(bw/2,0),(bw/2,6.7),(-bw/2,6.7)],[h],.30,'teal').xf(B,at(0,.28,0)))
    # collision: wall round the opening
    w=3.0 if (door or win) else 3.1; top=(h and max(p[1] for p in h)); z0=min(p[1] for p in h)
    for sx in(-1,1): r.colbox(at(sx*(w/2+(bw/2-w/2)/2+.05),.2,3.35),(bw/2-w/2+.1,.4,6.7),'plaster',B)
    r.colbox(at(0,.2,(top+6.7)/2-.2),(w,.4,6.7-top+.4),'plaster',B)
    if z0>.1: r.colbox(at(0,.2,z0/2),(w,.4,z0),'plaster',B)
    # frame
    fp=[np.array(at(x,-.03,z)) for x,z in arch(0,z0 if not door else .02,w+.12,3.7 if not door else 3.1,arcn)]
    pf=np.array([(-.14,-.02),(-.14,.05),(-.07,.10),(0,.07),(.07,.13),(.14,.08),(.14,-.02)])
    r.add(sweep(pf,fp+([] if door else [fp[0]]),mat='gilt',light='vc',up=B@np.array([0,-1,0])))
    if win:   # a tall window, plated over with iron the night they closed the sky
        fn=lambda u,v:B@np.array([(-1.62+3.24*u),R+.16,.6+4.8*v]); r.add(plates(fn,lambda u,v:B@np.array([0,-1.,0]),3,4,(1,1),mat='shellblue',rs=.05,seed=k)); r.colbox(at(0,.30,3.0),(3.3,.2,5.2),'shell',B)
        for sx in(-1,1): r.add(curtain([tuple((B@np.array([sx*x,R-.12-.02*i,0]))[:2]) for i,x in enumerate((1.25,1.55,1.85))],.17,6.1,.07,.24,'velvet',k*2+sx,nz=9))
        r.add(tube([at(-2.1,-.14,6.12),at(2.1,-.14,6.12)],.04,8,'brass'))
    elif not door:
        o=arch(0,.70,3.1,3.7,arcn); c=np.array([0,2.6]); n=len(o); v=[at(x,.10,z) for x,z in o]; r.add(Part(v,[tuple(range(n))[::-1]],[(o[i][0]/3+.5,o[i][1]/5) for i in range(n)][::-1],'mirror',False,'lm')); r.colbox(at(0,.22,2.95),(3.2,.2,4.9),'mirror',B)
        r.add(star(.26,.11,5,.07).xf(B,at(0,-.12,6.12))); 
        # low marble shelf, with whatever was left on it that night
        r.add(box((0,0,0),(3.5,.46,.09),'plaster',.02).xf(B,at(0,-.18,.66))); r.add([box((0,0,0),(.30,.34,.60),'plaster',.03).xf(B,at(sx*1.45,-.14,.31)) for sx in(-1,1)]); r.colbox(at(0,-.18,.45),(3.5,.5,.9),'stone',B)
        g=rng(40+k)
        for j in range(5):
            x=-1.2+.6*j+g.normal()*.07; y=-.22+g.normal()*.05
            if g.random()<.55: hh=.12+.2*g.random(); r.add(candle(hh,.028,seed=k*9+j).xf(None,at(x,y,.705))); r.flame(at(x,y,.76+hh),1.0,16 if j%2==0 else None)
            else: r.add(lathe([(0,0),(.035,.0),(.012,.02),(.010,.09),(.034,.13),(.040,.19),(.036,.19),(.028,.13),(0,.11)],10,'glassy' if 0 else 'brass').xf(None,at(x,y,.705)))
    else:
        r.add([box((0,0,0),(3.6,.5,.34),'gilt',.05,light='vc').xf(B,at(0,-.02,4.95)),star(.5,.22,5,.12).xf(B,at(0,-.34,5.45))])
        for sx in(-1,1):
            r.add([box((0,0,0),(1.46,.12,4.6),'mahogany',.02).xf(B,at(sx*.74,.24,2.3))] if k==8 else [])
        if k==8:
            r.add([box((0,0,0),(.46,.06,hz),'mahogany',.03).xf(B,at(sx*.74+dx,.17,z)) for sx in(-1,1) for dx in(-.32,.32) for z,hz in((.9,1.1),(2.5,1.7))]); r.colbox(at(0,.2,2.3),(3.0,.2,4.6),'wood',B)
    # gilt column between bays
    q=rotz(A(k)+da/2-math.pi/2)@np.array([0,R/math.cos(da/2)-.52,0]); r.add(column(6.55,.27,'gilt',18),t=q); r.colcyl(q,.36,6.5,'plaster',8)
    if k%2==0:
        n=-q/np.linalg.norm(q); p=q+n*.52+np.array([0,0,2.75]); r.add([tube([q+n*.2+np.array([0,0,2.45]),q+n*.40+np.array([0,0,2.4]),p],.022,6,'brass')]); s=np.array([-n[1],n[0],0])
        for e in(-.26,0,.26): r.add([tube([p-np.array([0,0,.05]),p+s*e*.6-np.array([0,0,.09]),p+s*e],.014,5,'brass'),lathe([(0,0),(.05,.0),(.075,.04),(.05,.03),(0,.03)],8,'brass').xf(None,p+s*e),candle(.2,.026,seed=k+int(e*9)).xf(None,p+s*e+[0,0,.03])]); r.flame(p+s*e+[0,0,.27],1.05,18 if e==0 else None)
# cornice and a ring of little lights where the wall meets the sky
ring=lambda rad,z,n=N:[rotz(A(0)+da/2+da*k*N/n)@np.array([rad,0,z]) for k in range(n)]
r.add(sweep(moulding('crown',2.6),ring(R/math.cos(da/2)-.02,6.62)[::-1],True,'gilt',light='vc'))
r.add(sweep(np.array([(0,0),(.55,0),(.55,.10),(0,.10)]),ring(R/math.cos(da/2)+.02,6.98)[::-1],True,'plaster'))
for k in range(64):
    a=TAU*(k+.5)/64; p=(12.55*math.cos(a),12.55*math.sin(a),7.08); r.add(lathe([(.02,0),(.02,.12),(0,.12)],6,'candle').xf(None,p)); r.flame((p[0],p[1],7.26),.9,30 if k%4==0 else None)
# ---- the dome: painted like a night sky, plated, riveted
ZS=6.95; HD=7.4; RD=R+.35
dome=lambda u,v:np.array([RD*math.cos(TAU*u+da/2)*math.cos(v*1.40),RD*math.sin(TAU*u+da/2)*math.cos(v*1.40),ZS+HD*math.sin(v*1.40)/math.sin(1.40)])
def dn(u,v): p=dome(u,v); n=np.array([-p[0]/RD**2,-p[1]/RD**2,-(p[2]-ZS)/HD**2]); return n/np.linalg.norm(n)
r.add(plates(dome,dn,N,6,(3,2),mat='shellblue',rs=.055,seed=5)); r.collide(surface(dome,32,10),'shell'); r.add(surface(lambda u,v:dome(u,v)-dn(u,v)*.13,32,10,'black',True,'none'))
r.add(lathe([(2.45,0),(2.45,-.16),(2.2,-.2),(1.2,-.12),(.4,-.3),(.18,-.55),(0,-.6)][::-1],32,'gilt'),t=(0,0,ZS+HD+.05)); r.colcyl((0,0,ZS+HD-.1),2.5,.6,'metal',16)
for k in range(N):   # gilt ribs
    vs=np.linspace(.0,.985,14); r.add(sweep(np.array([(-.10,0),(-.07,.10),(0,.13),(.07,.10),(.10,0)]),[dome(k/N,v)+dn(k/N,v)*.02 for v in vs],mat='gilt',light='vc',up=dn(k/N,.4)))
gs=rng(5)
for k in range(110):   # gilt stars nailed to it
    u,v=gs.random(),.04+.80*gs.random()**1.2; u=(math.floor(u*N)+.12+.76*(u*N%1))/N; n=dn(u,v); p=dome(u,v)+n*.05; s=.10+.20*gs.random()**2; z=np.array([0,0,1.]); t=np.cross(z,n); t/=np.linalg.norm(t); b=np.cross(n,t); M=np.stack([t,-n,b],1); r.add(star(s,s*.42,5,.03,'glow' if k%3==0 else 'gilt').xf(M,p+n*.03))
for (a,b) in ((3,4),(4,5),(5,6)): pass
# ---- the water, and what is in it
wn=64; v=[(0,0,.16)]; f=[]; rings_=[1.6,4,6.5,9,11.2,13.3]
for i,rr in enumerate(rings_):
    for k in range(wn): v.append((rr*math.cos(TAU*k/wn),rr*math.sin(TAU*k/wn),.16))
for k in range(wn): f.append((0,1+k,1+(k+1)%wn))
for i in range(len(rings_)-1):
    for k in range(wn): a,b=1+i*wn+k,1+i*wn+(k+1)%wn; f.append((a,a+wn,b+wn,b))
r.add(Part(v,f,None,'water',False,'lm')); r.collide(surface(lambda u,v:np.array([-13.5+27*u,-13.5+27*v,.16]),1,1),'water','shot'); r.colbox((0,0,-.2),(28,28,.4),'stone',who='move')
fl=rng(8)
for k in range(26):   # little wax boats, still burning
    a=TAU*(k+fl.random()*.8)/26; rr=10.6+1.5*fl.random() if k%3 else 3.2+.8*fl.random(); p=(rr*math.cos(a),rr*math.sin(a),.155)
    if abs(p[0])<1.5 and rr>6: continue
    r.add([lathe([(0,.0),(.09,.0),(.14,.045),(.155,.05),(.13,.03),(.0,.022)],12,'brass').xf(None,p),lathe([(.05,.02),(.047,.09),(0,.095)],8,'candle').xf(None,p)]); r.flame((p[0],p[1],p[2]+.16),.95,9 if k%2==0 else None)
def chair(m,p,Rz,tilt=None):
    q,_=ph_model(m,maxtris=900,default='gilt'); r.add(q,t=p,R=Rz if tilt is None else Rz@tilt)
for k,(rr,a,t) in enumerate([(11.4,.62,None),(11.2,1.15,1),(11.5,2.05,None),(11.3,2.62,None),(11.5,3.62,1),(11.2,4.0,None),(11.4,5.55,None),(11.3,5.86,1),(11.5,4.32,None)]):
    p=(rr*math.cos(a),rr*math.sin(a),.02 if t is None else .30); chair('dining_chair_02',p,rotz(a-math.pi/2+fl.normal()*.4),None if t is None else rotx(1.45)); r.colbox((p[0],p[1],.45),(.6,.6,.9),'wood')
for a in(.98,2.16,4.12,5.30): p=(9.6*math.cos(a)*1.12,9.6*math.sin(a)*1.12,0); r.add([box((0,0,.55),(.62,.62,1.1),'plaster',.05),box((0,0,1.13),(.72,.72,.08),'plaster',.02)],t=p); b,_=ph_model('marble_bust_01',maxtris=1800,default='plaster'); r.add(b,t=(p[0],p[1],1.17),R=rotz(a-math.pi/2+math.pi),sc=[1.5]*3); r.colbox((p[0],p[1],.9),(.7,.7,1.8),'stone')
# ---- the music box
r.add([lathe([(2.05,.0),(2.05,.30),(1.95,.36),(1.70,.36),(1.70,.62),(1.62,.70),(1.45,.70),(1.45,.78),(0,.78)],40,'plaster',light='lm')]); r.add(lathe([(1.76,.34),(1.80,.40),(1.76,.46)],40,'gilt')); r.add(lathe([(1.47,.70),(1.52,.75),(1.47,.80)],40,'gilt')); r.colcyl((0,0,0),1.75,.78,'stone',16); r.colcyl((0,0,0),1.15,2.5,'metal',12)
drum=[lathe([(.0,.80),(.98,.80),(1.0,.84),(1.0,1.52),(.98,1.56),(0,1.56)],36,'brass'),*[lathe([(1.0,z),(1.03,z+.02),(1.0,z+.04)],36,'gilt') for z in(.82,1.48)]]; gp=rng(3); pins=[]
for i in range(150): a=TAU*gp.random(); z=.90+.56*gp.integers(0,14)/14; pins.append(box((0,0,0),(.035,.05,.012),'steel',light='vc').xf(rotz(a-math.pi/2),(1.015*math.cos(a),1.015*math.sin(a),z)))
r.instance('drum',[merge([d for d in drum if d.mat=='brass']),merge([d for d in drum if d.mat=='gilt']),merge(pins)],(0,0,0))
cb=[box((0,-1.16-.0,1.18),(.72,.20,.84),'mahogany',.03),box((0,-1.12,1.18),(.60,.22,.74),'steel',.01,light='vc')]+[box((0,-1.04,.88+.044*i),(.50-.012*i,.16,.026),'steel',light='vc') for i in range(15)]; r.add(cb)
topd=[lathe([(0,1.58),(.80,1.58),(.86,1.62),(.86,1.68),(.80,1.72),(0,1.72)],36,'gilt')]+[tube([(0,0,1.7),(0,0,3.15)],.03,8,'brass')]
for k in range(4): a=TAU*k/4; topd.append(tube([(0,0,3.0),(.35*math.cos(a),.35*math.sin(a),2.96),(.70*math.cos(a),.70*math.sin(a),2.80)],.014,5,'brass')); topd.append(star(.12,.05,5,.03).xf(rotz(a),(.70*math.cos(a),.70*math.sin(a),2.62))); topd.append(tube([(.70*math.cos(a),.70*math.sin(a),2.80),(.70*math.cos(a),.70*math.sin(a),2.72)],.005,4,'brass'))
cres=[(.26*math.cos(t),.26*math.sin(t)) for t in np.linspace(.7,TAU-.7,18)]+[(.10+.20*math.cos(t),.20*math.sin(t)) for t in np.linspace(TAU-1.0,1.0,14)]; topd.append(poly_extrude(cres,[],.05,'gilt',light='vc').xf(None,(0,0,3.42)))
def dancer(x,y,ang,m): return [lathe([(.17,0),(.15,.12),(.09,.30),(.05,.42),(.075,.52),(.06,.60),(.025,.63),(.045,.68),(.045,.73),(0,.77)],12,m).xf(rotz(ang),(x,y,1.72)),tube([(x,y,2.27),(x*.1,y*.1+.10,2.36)],.018,5,m)]
topd+=dancer(-.13,0,0,'plaster')+dancer(.13,0,0,'linen'); d={}; [d.setdefault(p.mat,[]).append(p) for p in topd]; r.instance('topper',[merge(x) for x in d.values()],(0,0,0))
r.instance('lever',[tube([(0,0,0),(0,-.02,.62)],.022,7,'steel'),lathe([(0,-.06),(.045,-.045),(.06,0),(.045,.045),(0,.06)],12,'brass').xf(None,(0,-.02,.66))],(.62,-1.30,.92)); r.add([box((.62,-1.30,.84),(.22,.34,.16),'brass',.02,light='vc')]); r.mark('lever',(.62,-1.36,1.35))
for a in(.6,2.2,3.7,5.3): r.add(lathe([(0,0),(.06,0),(.09,.05),(.05,.04),(0,.04)],9,'brass').xf(None,(1.55*math.cos(a),1.55*math.sin(a),.78))); r.add(candle(.24,.035,seed=int(a*9)).xf(None,(1.55*math.cos(a),1.55*math.sin(a),.80))); r.flame((1.55*math.cos(a),1.55*math.sin(a),1.09),1.15,26)
# the chain from the music box to the lock over the door
cz=lambda t:np.array([0,1.0+11.4*t,2.9*(1-t)+5.9*t-1.1*math.sin(math.pi*t)*(1-.3*t)+.6]); cpts=[cz(t) for t in np.linspace(0,1,64)]
r.add(tube([(0,0,3.4),(0,1.0,3.5)],.03,6,'brass')); lk=[]
for i in range(len(cpts)-1): c=(cpts[i]+cpts[i+1])/2; dv=cpts[i+1]-cpts[i]; L=np.linalg.norm(dv); ph=math.atan2(dv[2],dv[1]); lk.append(tube([(.035*math.cos(t),.115*math.sin(t),0) for t in np.linspace(0,TAU,9)[:-1]],.012,4,'brass',True).xf(rotx(ph)@(roty(math.pi/2) if i%2 else np.eye(3)),c))
r.add(lk)
def gear(R_,n,d,mat='brass'):
    o=[]
    for i in range(n):
        a=TAU*i/n
        for da_,rr in((-.30,.90),(-.18,1.06),(.18,1.06),(.30,.90)): o.append((R_*rr*math.cos(a+da_*TAU/n),R_*rr*math.sin(a+da_*TAU/n)))
    hol=[[(R_*.55*math.cos(TAU*i/5+t)*1.0+R_*.0,R_*.55*math.sin(TAU*i/5+t)) for t in(-.38,-.13,.13,.38)]+[(R_*.26*math.cos(TAU*i/5+t),R_*.26*math.sin(TAU*i/5+t)) for t in(.40,-.40)] for i in range(5)]
    return poly_extrude(o,hol,d,mat,light='vc').xf(None,(0,-d/2,0))
for i,(x,z,Rg,n) in enumerate([(0,6.05,.62,20),(-.98,5.9,.40,13),(.94,6.1,.36,12)]): r.instance('gear%d'%i,gear(Rg,n,.10),(x,R-.34,z))
for s in(-1,1): r.instance('door'+('L' if s<0 else 'R'),[merge([box((-s*.74,0,2.3),(1.46,.12,4.55),'mahogany',.02,light='vc')]),merge([box((-s*(.74+dx),-.07,z),(.42,.05,h),'gilt',.02,light='vc') for dx in(-.32,.32) for z,h in((.95,.05),(1.6,.05),(3.3,.05))]+[star(.16,.07,5,.04).xf(None,(-s*.74,-.09,2.45)),lathe([(0,0),(.05,.01),(.06,.05),(0,.08)],10,'gilt').xf(rotx(math.pi/2),(-s*1.34,-.07,1.2))])],(s*1.49,R+.12,.02))
r.mark('door',(0,R-1.1,0)); r.mark('gears',(0,R-.5,6))
for (c,s) in(((0,R+3.0,2.4),(4,.2,5)),((-1.7,R+1.6,2.4),(.2,3,5)),((1.7,R+1.6,2.4),(.2,3,5)),((0,R+1.6,4.9),(4,3,.2))): r.add(box(c,s,'plaster'))
r.add(box((0,R+1.6,.02),(4,3,.04),'plaster')); r.light((0,R+1.7,3.6),46,(1,.62,.30),.3)
up_,w_=text('UP. - O.',.34,'linen',.2,6); r.add(up_.xf(None,(-w_/2,R+2.86,1.6)))
# ---- the great chandelier
ringlight(r,(0,0,8.6),[(3.4,0,36),(2.35,.75,24),(1.35,1.45,14),(.6,2.1,7)],58,'gilt',4,ZS+HD-.4,1.25,3); r.mark('ch',(0,0,9.2))
pr=rng(9); drops=[]
for R_,z,n in((3.4,0,48),(2.35,.75,34),(1.35,1.45,20)):
    for k in range(n): a=TAU*k/n; l=.10+.05*pr.random(); drops.append(lathe([(0,-l*2),(.022,-l),(.012,-l*.3),(0,0)],5,'steel').xf(None,(R_*math.cos(a),R_*math.sin(a),8.6+z-.05)))
r.add(drops)
for k in range(6): a=TAU*k/6; r.add(tube([(3.4*math.cos(a),3.4*math.sin(a),8.6),(1.3*math.cos(a),1.3*math.sin(a),11.6),(0,0,12.6)],.012,4,'brass'))
r.light((0,0,7.2),260,(1,.66,.34),.8); r.light((0,0,10.9),70,(.55,.66,1.0),.8)
r.mark('start',(0,-11.4,0)); r.build(lm=1536,spp=64,vcspp=32,quick=Q,ambient=(.0030,.0036,.0056),gain=3.3,bounds=((-13,-13,.2),(13,13,14)))
