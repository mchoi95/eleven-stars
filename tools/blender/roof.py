"""The roof where Hanne and Teo live, high over the city of Tallow."""
from lib import *
Q='quick' in sys.argv; r=Room('roof'); G=rng(5)
X,Y=4.6,4.0   # half size of the deck; +y looks over the city
# ---- the deck and the building under it
r.add([box((x,0,-.04),(.265,2*Y,.08),'planks',.006) for x in np.arange(-X+.14,X,.275)]); r.colbox((0,0,-.1),(2*X+.6,2*Y+.6,.2),'wood')
r.add(surface(lambda u,v:np.array([X+.3 if False else -X-.3+(2*X+.6)*u,Y+.42,-14+14*v]),10,14,'brick',False)); 
for sx in(-1,1): r.add(surface(lambda u,v:np.array([sx*(X+.42),-Y-.3+(2*Y+.6)*u,-14+14*v]),10,14,'brick',False))
# parapet, with a gap of low railing on the city side so you can see down
def para(a,b,h=.72,th=.34):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); an=math.atan2(d[1],d[0]); m=(a+b)/2; R=rotz(an)
    r.add(box((0,0,h/2-.1),(L,th,h+.2),'brick').xf(R,(*m,0))); r.add(box((0,0,h+.045),(L+.06,th+.14,.09),'peel',.02).xf(R,(*m,0))); r.colbox((*m,.6),(L,th+.1,2.6),'stone',R)
para((-X-.2,Y+.2),(-1.9,Y+.2)); para((1.9,Y+.2),(X+.2,Y+.2)); para((-X-.2,-Y-.2),(-X-.2,Y+.2)); para((X+.2,.4),(X+.2,Y+.2)); r.colbox((0,Y+.3,.6),(4.2,.3,2.6),'metal')
r.add([tube([(-1.9,Y+.2,z),(1.9,Y+.2,z)],.026 if z<.9 else .036,8,'brass' if z>.9 else 'ironrib') for z in(.32,.66,1.0)]+[tube([(x,Y+.2,-.1),(x,Y+.2,1.02)],.022,6,'ironrib') for x in np.linspace(-1.9,1.9,9)]+[lathe([(0,0),(.05,.02),(.06,.07),(.03,.12),(0,.13)],10,'brass').xf(None,(x,Y+.2,1.0)) for x in(-1.9,1.9)])
# ---- the attic hut: home. a crooked slate roof, a round window with a lamp behind it
hx,hy=-2.6,-Y-1.0
r.add(poly_extrude([(-2.2,0),(2.2,0),(2.2,2.5),(0,4.3),(-2.2,2.5)],[arch(.95,.0,2.05,1.0,10),[(-.95+.42*math.cos(a),1.75+.42*math.sin(a)) for a in np.linspace(0,TAU,17)[:-1]]],.3,'plaster'),t=(hx,hy+.7,0)); r.colbox((hx,hy+.8,1.8),(4.4,.4,3.6),'stone')
r.add(box((hx+.95,hy+.86,1.02),(.98,.06,2.04),'teal',.01)); r.add([box((hx+.95+x,hy+.91,z),(.36,.03,.7),'teal',.02) for x in(-.22,.22) for z in(.5,1.45)]); r.add(lathe([(0,0),(.03,.0),(.04,.03),(.02,.06),(0,.06)],8,'brass').xf(rotx(-math.pi/2),(hx+1.3,hy+.93,1.02)))
r.add(sweep(np.array([(-.07,-.02),(.07,-.02),(.07,.08),(-.07,.08)]),[(hx+p[0],hy+1.0,p[1]) for p in arch(.95,0,2.12,1.12,10)],mat='mahogany',light='vc',up=(0,1,0)))
r.add(tube([(hx-.95+.46*math.cos(a),hy+1.0,1.75+.46*math.sin(a)) for a in np.linspace(0,TAU,25)[:-1]],.045,6,'mahogany',True)); r.add(lathe([(0,0),(.43,0)],20,'glow',light='none').xf(rotx(-math.pi/2),(hx-.95,hy+.80,1.75))); r.add([box((hx-.95,hy+.93,1.75),(.03,.03,.86),'mahogany'),box((hx-.95,hy+.93,1.75),(.86,.03,.03),'mahogany')]); r.light((hx-.95,hy+1.5,1.75),34,(1,.60,.26),.3)
for sx in(-1,1):
    L=3.05; an=math.atan2(1.8,2.2); c=np.array([hx+sx*1.12,hy-1.1,3.47]); r.add(box((0,0,0),(L,4.3,.10),'slate').xf(roty(sx*an),c+[0,.0,0]))
    for k in range(11): r.add(box((0,2.12,0),(.29,.16,.13),'slate',.01).xf(roty(sx*an),c+np.array(roty(sx*an)@np.array([-L/2+.14+k*.275,0,.03]))))
r.add(tube([(hx,hy-3.2,4.42),(hx,hy+1.12,4.42)],.07,8,'copper'))
# ---- the big chimney, with Teo's tally on it
cx,cy=3.6,-3.4
r.add([box((cx,cy,1.9),(2.0,1.3,3.9),'brick'),box((cx,cy,.18),(2.2,1.5,.36),'peel',.03),box((cx,cy,3.86),(2.25,1.55,.16),'peel',.03),box((cx,cy,4.02),(2.1,1.4,.16),'brick')]); r.colbox((cx,cy,2),(2.1,1.4,4.4),'stone')
for k,x in enumerate((-.72,-.24,.24,.72)): r.add(lathe([(.17,0),(.19,.05),(.15,.12),(.14,.55+.12*(k%2)),(.18,.60+.12*(k%2)),(.17,.66+.12*(k%2)),(.12,.66+.12*(k%2)),(.11,.2)],14,'copper' if k==1 else 'darkbrick').xf(None,(cx+x,cy,4.1)))
def chalk(a,b): 
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); r.add(box((0,0,0),(L,.012,.028),'linen').xf(roty(-math.atan2(d[1],d[0])),(cx+(a[0]+b[0])/2,cy+.66,(a[1]+b[1])/2)))
n=0
for q in range(3):
    for k in range(4 if q<2 else 1): x=-.62+q*.52+k*.085+G.normal()*.008; chalk((x,1.12+G.normal()*.012),(x+G.normal()*.015,1.42+G.normal()*.012)); n+=1
    if q<2: chalk((-.62+q*.52-.05,1.17),(-.62+q*.52+.31,1.38)); n+=1
assert n==11
# ---- washing, strung across the left side: sheets that glow when a lamp is behind them
for (x0,x1,y) in((-4.3,-1.7,.9),(-4.35,-2.2,-.7)):
    r.add(tube([(x0-.1,y,2.35),((x0+x1)/2,y,2.24),(x1+.1,y,2.35)],.008,4,'linen',light='none')); r.add([tube([(x,y,0),(x,y,2.5)],.035,7,'planks') for x in(x0-.12,x1+.12)])
r.add(curtain([(x,.9+.03*math.sin(x*4),0) for x in np.linspace(-4.1,-2.9,9)],.55,2.28,.045,.36,'linen',3,flare=.1)); r.add(curtain([(x,.9+.03*math.sin(x*5),0) for x in np.linspace(-2.75,-1.85,8)],.95,2.27,.04,.3,'linen',4,flare=.1)); r.add(curtain([(x,-.7+.03*math.sin(x*5),0) for x in np.linspace(-4.1,-3.2,8)],.8,2.28,.05,.3,'damask',5,flare=.1))
r.colbox((-3.2,.9,1.3),(2.6,.1,2.4),'cloth',who='shot')
# ---- things they own
def pm(n,t,a=0,sc=1.,mp=None,mx=1400,df='planks',col=None):
    p,s=ph_model(n,mp or {},maxtris=mx,default=df); r.add(p,t=t,R=rotz(a),sc=[sc]*3)
    if col: r.colcyl((t[0],t[1],t[2]),max(s[0],s[1])*sc*.46,s[2]*sc,col,8)
    return s
pm('ArmChair_01',(2.5,1.3,0),2.5,1.0,{'':'leather'},2600,'leather','wood'); pm('wooden_crate_01',(-.1,2.9,0),.1,1.35,None,500,'planks','wood'); pm('wooden_crate_01',(3.9,3.2,0),.7,1.4,None,500,'planks','wood'); pm('wine_barrel_01',(-4.0,3.3,0),.3,1.0,None,900,'planks','wood'); pm('wicker_basket_01',(-2.6,-.1,0),.4,1.2,None,900,'planks'); pm('wooden_bucket_01',(4.0,.3,0),.2,1.1,None,700,'planks'); pm('wooden_stool_01',(1.3,2.9,0),.4,1.0,None,600,'planks','wood'); pm('vintage_suitcase',(1.9,-2.6,0),.35,1.1,{'':'leather'},900,'leather'); pm('book_encyclopedia_set_01',(3.75,3.25,.56),.8,.9,{'':'leather'},500,'leather')
# hatch and ladder down to the street: the way out
r.add([box((1.05,-3.3,.10),(1.25,1.25,.2),'mahogany',.02),box((1.05,-3.3,.19),(.95,.95,.06),'black',light='none')]); 
r.add([tube([(.75,-3.0,-.5),(.75,-3.0,1.25)],.028,7,'ironrib'),tube([(1.35,-3.0,-.5),(1.35,-3.0,1.25)],.028,7,'ironrib')]+[tube([(.75,-3.0,z),(1.35,-3.0,z)],.02,6,'ironrib') for z in(.35,.7,1.05)]); r.mark('hatch',(1.05,-3.1,0)); r.colbox((1.05,-3.6,.4),(1.3,.6,1.4),'wood')
# ---- lamps: jars and lanterns
def jar(p,h=.12,pw=9):
    p=np.array(p,float); r.add([lathe([(.0,.0),(.055,.0),(.06,.02),(.06,.03),(.02,.035)],10,'brass').xf(None,p),candle(h,.024,seed=int(abs(p[0]*31+p[1]*7))).xf(None,p+[0,0,.03])]); r.flame(p+[0,0,h+.07],.95,pw)
for (x,y,z,h) in((-3.4,Y+.2,.82,.14),(-3.1,Y+.18,.82,.09),(2.7,Y+.2,.82,.12),(4.2,Y+.22,.82,.16),(4.4,Y+.1,.82,.08),(-X-.2,2.2,.82,.13),(-X-.2,-1.6,.82,.10),(X+.2,2.0,.82,.13),(3.0,-2.45,0,.18),(3.22,-2.5,0,.11),(2.0,-2.2,.0,.12),(-1.1,-3.6,0,.15),(-.95,-3.75,0,.09)): jar((x,y,z),h,11)
def lantern(p,hook=None,pw=30):
    p=np.array(p,float); r.add([lathe([(0,0),(.085,0),(.09,.02),(.07,.03),(.0,.03)],8,'brass'),lathe([(.085,.23),(.095,.25),(.05,.31),(.02,.33),(0,.34)],8,'brass'),*[tube([(.075*math.cos(a),.075*math.sin(a),.02),(.075*math.cos(a),.075*math.sin(a),.24)],.006,4,'brass') for a in np.arange(4)*TAU/4+.4],candle(.09,.022).xf(None,(0,0,.03))],t=p); r.flame(p+[0,0,.155],1.1,pw)
    if hook is not None: r.add(tube([p+[0,0,.33],hook],.006,4,'ironrib'))
r.add(tube([(X+.2,-.2,0),(X+.2,-.2,3.0),(X+.1,-.2,3.25),(X-.3,-.2,3.3),(X-.6,-.2,3.12)],.035,7,'ironrib')); lantern((X-.6,-.2,2.62),(X-.6,-.2,3.12),46); lantern((hx+1.75,hy+1.35,2.15),(hx+1.75,hy+1.35,2.7),40); r.add(tube([(hx+1.75,hy+1.35,2.7),(hx+1.75,hy+.95,2.74)],.014,5,'ironrib')); lantern((-4.45,.92,2.0),(-4.45,.92,2.5),30); lantern((2.5,2.15,0),None,20)
# ---- the Chandler's horn, one on every roof
r.add([tube([(-X+.1,Y-.2,0),(-X+.1,Y-.2,3.7)],.05,8,'ironrib'),lathe([(.03,0),(.04,.2),(.07,.42),(.15,.62),(.29,.76),(.33,.79),(.31,.80),(.13,.62),(.05,.4)],20,'brass').xf(rotz(-.75)@rotx(-1.45),(-X+.12,Y-.22,3.62)),lathe([(0,-.08),(.07,-.06),(.08,.03),(.05,.06),(0,.06)],10,'copper').xf(rotx(-1.45),(-X+.12,Y-.2,3.62))]); r.mark('horn',(-X+.3,Y-.4,3.6))
# ---- neighbours: the roofs around ours
def house(x,y,z,w,d,h,rh,ang,lit=.4,seed=0,chim=1):
    g=rng(seed+90); R=rotz(ang); T=np.array([x,y,z]); ps=[]
    for (nx,ny,L,D) in((0,1,w,d),(0,-1,w,d),(1,0,d,w),(-1,0,d,w)):
        nu,nv=max(2,int(L)),5; ps.append(surface(lambda u,v:np.array([(2*u-1)*w,ny*d,-9+(h+9)*v]) if nx==0 else np.array([nx*w,(2*u-1)*d,-9+(h+9)*v]),nu,nv,'plaster' if seed%3 else 'brick',False,'vc'))
        if nx==0: ps.append(Part([(-w,ny*d,h),(w,ny*d,h),(0,ny*d,h+rh)],[(0,1,2)],None,'plaster' if seed%3 else 'brick',False,'vc'))
        for z0 in np.arange(-6,h-1.0,2.9):
            for k in range(max(1,int(2*L/2.1))):
                u=-L+(k+.5)*2*L/max(1,int(2*L/2.1)); on=g.random()<lit; m='glow' if on else 'black'
                b=box((u,0,z0+.75),(.8,.06,1.3),m,light='none') ; f=[box((u,.05,z0+.75+q*.68),(.98,.10,.09),'peel',light='vc') for q in(-1,1)]+[box((u+q*.44,.04,z0+.75),(.07,.08,1.36),'mahogany',light='vc') for q in(-1,0,1)]+[box((u,.04,z0+.75),(.86,.06,.05),'mahogany',light='vc')]
                RR=rotz({(0,1):0,(0,-1):math.pi,(1,0):-math.pi/2,(-1,0):math.pi/2}[(nx,ny)]); ps+=[p.xf(RR,(nx*(w+.0),ny*(d+.0),0)) for p in [b]+f]
                if on: r.light(R@(RR@np.array([u,.7,z0+.7])+np.array([nx*w,ny*d,0]))+T,16,(1,.56,.22),.3)
    L=math.hypot(w,rh)+.35; an=math.atan2(rh,w)
    for sx in(-1,1):
        n=6; ps.append(surface(lambda u,v:np.array([sx*(w+.3)*(1-u),(2*v-1)*(d+.3),h-.12+(rh+.24)*u]),n,6,'slate',False,'vc')); ps.append(surface(lambda u,v:np.array([sx*(w+.3)*(1-u),(2*v-1)*(d+.3),h-.26+(rh+.24)*u]),2,2,'slate',False,'vc',flip=True))
    ps.append(tube([(0,-d-.3,h+rh+.14),(0,d+.3,h+rh+.14)],.09,6,'copper'))
    for k in range(chim):
        cx=(g.random()-.5)*w; cy=(g.random()-.5)*d*1.4; ps+=[box((cx,cy,h+rh*.5+1.1),(.8,.6,rh+2.2),'brick',light='vc'),box((cx,cy,h+rh+2.2),(.95,.75,.14),'peel',light='vc')]+[lathe([(.12,0),(.10,.4),(.13,.45),(.08,.45)],8,'darkbrick').xf(None,(cx+q*.22,cy,h+rh+2.25)) for q in(-1,1)]
    r.add([p.xf(R,T) for p in ps])
H=[(-9.5,13,-5.5,3.4,4.2,4.2,3.0,.2,.45),(-1.5,16.5,-10.5,4.2,4.0,5.0,3.4,-.1,.5),(8.0,13.5,-6.8,3.6,4.6,4.4,3.2,-.25,.4),(16,8,-4.0,3.6,5,4.2,3.0,.1,.4),(-15,4.5,-3.6,3.6,4.8,4.0,3.2,-.1,.45),(11.5,-2.5,-3.2,3.0,4.2,3.8,2.7,.05,.35),(-10.8,-5.2,-2.4,3.0,4.0,3.6,2.8,.12,.4),(3.5,26,-12.5,4.4,4.2,6.0,3.6,.3,.5),(-13,25,-9.5,4,4.6,5.4,3.4,-.3,.5),(16.5,24,-9.5,4.2,4.8,5.5,3.6,.2,.5),(7,-12,-1.5,4,3.6,4.6,3.2,.1,.4),(-3,-13,-1.0,4.2,3.4,4.8,3.4,-.05,.4),(26,14,-6,4,5,5.6,3.4,.3,.5),(-25,13,-6,4,5,5.8,3.4,-.25,.5)]
for i,h in enumerate(H): house(*h,seed=i,chim=1+i%2)
r.mark('start',(1.1,-2.2,0)); r.mark('teo',(-.75,2.75,0)); r.mark('gun',(3.9,3.0,.60)); r.mark('crate',(-.1,2.9,.57)); r.mark('hangers',[(-3.4,.9,2.3)])
r.build(lm=1024,spp=96,vcspp=48,quick=Q,ambient=(.012,.0085,.006),gain=2.3,probe=1.1,bounds=((-5.6,-5.6,-.5),(5.6,5.4,4.5)))
