"""One storey of the tower the great candles are hauled up. It repeats, so it is baked with the lamps of the storeys above and below."""
from lib import *
Q='quick' in sys.argv; r=Room('shaft'); G=rng(4); R=7.0; H=12.0; N=16
P=plates(lambda u,v:np.array([R*math.cos(TAU*(u-.5/N)),R*math.sin(TAU*(u-.5/N)),H*v]),lambda u,v:np.array([-math.cos(TAU*(u-.5/N)),-math.sin(TAU*(u-.5/N)),0.]),N,4,(3,2),mat='shell',rs=.055,skip=lambda i,j:i%4==0 and j==1,seed=9); r.add(P)
r.add(surface(lambda u,v:np.array([(R+.16)*math.cos(TAU*(u-.5/N)),(R+.16)*math.sin(TAU*(u-.5/N)),H*v]),64,4,'black',True,'none',flip=True))
circ=lambda rad,z,n=64:[(rad*math.cos(TAU*k/n),rad*math.sin(TAU*k/n),z) for k in range(n)]
for z in(0.0,3.0,6.02,9.0):
    big=z in(3.0,6.02); r.add(sweep(np.array([(0,-.10),(0,.10),(-.30,.10),(-.30,.05),(-.08,.03),(-.08,-.03),(-.30,-.05),(-.30,-.10)][::-1])*(1.1 if big else 1),circ(R-.02,max(z,.12))[::1],True,'ironrib'))
for k in range(4):   # the lit niches the lamp-men come out of
    B=rotz(k*math.pi/2-math.pi/2); at=lambda x,y,z:B@np.array([x,R+y,z]); w=2.72
    r.add([box((0,0,0),(w+.1,.1,3.2),'darkbrick').xf(B,at(0,1.7,4.5)),box((0,0,0),(.1,1.8,3.2),'darkbrick').xf(B,at(-w/2,.85,4.5)),box((0,0,0),(.1,1.8,3.2),'darkbrick').xf(B,at(w/2,.85,4.5)),box((0,0,0),(w,1.9,.1),'planks').xf(B,at(0,.82,3.03)),box((0,0,0),(w,1.9,.1),'darkbrick').xf(B,at(0,.85,6.0))])
    a_=arch(0,3.08,2.3,1.35,12); r.add(poly_extrude([(-w/2-.05,3.02),(w/2+.05,3.02),(w/2+.05,6.03),(-w/2-.05,6.03)],[a_],.10,'copper').xf(B,at(0,.05,0))); r.add(sweep(np.array([(-.09,-.02),(-.06,.07),(.06,.07),(.09,-.02)]),[at(x,-.06,z) for x,z in arch(0,3.08,2.4,1.35,14)],mat='gilt',light='vc',up=B@np.array([0,-1.,0])))
    for sx in(-1,1): r.add(curtain([tuple(at(sx*x,.38,0)[:2]) for x in(.78,1.0,1.2)],3.1,5.75,.05,.2,'velvet',k*2+sx+3,nz=5,light='vc'))
    c=at(0,1.15,4.95); r.add([tube([c+[0,0,1.0],c+[0,0,.22]],.012,5,'brass'),lathe([(.0,.24),(.10,.20),(.13,.02),(.12,0),(.02,-.02)],12,'brass').xf(None,c)]); r.flame(c+[0,0,.06],1.4,60)
    # a round-shouldered balcony rail
    pts=[at(x,-.42*math.sqrt(max(0,1-(x/1.35)**2))-.02,3.06) for x in np.linspace(-1.35,1.35,11)]; r.add([tube([p+[0,0,h] for p in pts],rr,6,'brass') for h,rr in((0,.05),)])
    # shelves of little candles between: one for every household
    A0=k*math.pi/2+math.pi/4
    for s_,z in enumerate((1.05,1.62,7.35,7.92)):
        arcp=[np.array([(R-.17)*math.cos(A0+t),(R-.17)*math.sin(A0+t),z]) for t in np.linspace(-.36,.36,9)]; r.add(sweep(np.array([(-.15,-.025),(.15,-.025),(.15,.025),(-.15,.025)]),arcp,mat='mahogany',light='vc'))
        for j in range(11):
            t=-.33+.066*j+G.normal()*.008; p=np.array([(R-.20)*math.cos(A0+t),(R-.20)*math.sin(A0+t),z+.025]); hh=.05+.17*G.random(); r.add(lathe([(.026,0),(.026,hh),(0,hh+.004)],6,'candle').xf(None,p))
            if G.random()<.62: r.flame(p+[0,0,hh+.045],.85+.2*G.random(),13 if j%3==0 else None)
    for da in(-.60,.60):   # rails with a rack cut in them
        a=A0+da*.98; B2=rotz(a-math.pi/2); r.add([box((0,0,0),(.24,.10,H),'ironrib').xf(B2,B2@np.array([0,R-.12,H/2])),box((0,0,0),(.07,.16,H),'steel',light='vc').xf(B2,B2@np.array([0,R-.24,H/2]))]+[box((0,0,0),(.10,.07,.10),'steel',light='vc').xf(B2,B2@np.array([0,R-.35,.1+.2*i])) for i in range(60)])
    for dx,rr in((-.42,.07),(-.24,.05),(.38,.06)): a=A0+dx*.9; r.add(tube([((R-.14)*math.cos(a),(R-.14)*math.sin(a),z) for z in(0,3,5.9)],rr,8,'copper')); r.add([lathe([(rr+.035,0),(rr+.035,.09),(rr,.09)],10,'brass').xf(None,((R-.14)*math.cos(a),(R-.14)*math.sin(a),z)) for z in(2.5,5.2)])
def gear(R_,n,d):
    o=[]
    for i in range(n):
        a=TAU*i/n
        for da_,rr in((-.30,.92),(-.17,1.05),(.17,1.05),(.30,.92)): o.append((R_*rr*math.cos(a+da_*TAU/n),R_*rr*math.sin(a+da_*TAU/n)))
    hol=[[(R_*.70*math.cos(TAU*i/6+t),R_*.70*math.sin(TAU*i/6+t)) for t in(-.38,-.13,.13,.38)]+[(R_*.30*math.cos(TAU*i/6+t),R_*.30*math.sin(TAU*i/6+t)) for t in(.36,-.36)] for i in range(6)]
    return [poly_extrude(o,hol,d,'brassp',light='vc').xf(None,(0,-d/2,0)),lathe([(0,-.16),(.12,-.16),(.12,.16),(0,.16)],12,'steel').xf(rotx(math.pi/2))]
for k in range(4): a=k*math.pi/2+math.pi/4; r.instance('cog',gear(1.12,22,.14),((R-.34)*math.cos(a),(R-.34)*math.sin(a),4.5),rotz(a-math.pi/2))
r.light((0,0,3),120,(1,.6,.3),.8); r.light((0,0,9),120,(1,.6,.3),.8)
own=list(r.lights)
for p,w,c,rr,g in own:
    for dz in(-H,H):
        if -7<p[2]+dz<H+7: r.lights.append((p+np.array([0,0,dz]),w,c,rr,g))
r.build(lm=1536,spp=96,vcspp=32,quick=Q,ambient=(.0020,.0024,.0032),gain=2.6,bounds=((-R,-R,0),(R,R,H)))
