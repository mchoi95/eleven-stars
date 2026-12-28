"""The hoist: a round grating you can see down through, ringed with the great chandelier's candles."""
from lib import *
Q='quick' in sys.argv; r=Room('ascent'); G=rng(6); R=4.6
bars=[]
for i in range(-37,38):
    y=i*.122; w=math.sqrt(max(0,(R-.12)**2-y*y))
    if w>.1: bars.append(box((0,y,-.035),(2*w,.030,.07),'ironrib',light='vc'))
for i in range(-5,6): x=i*.82; w=math.sqrt(max(0,(R-.12)**2-x*x)); bars.append(box((x,0,-.045),(.06,2*w,.09),'steel',light='vc'))
r.add(bars)
circ=lambda rad,z,n=48:[(rad*math.cos(TAU*k/n),rad*math.sin(TAU*k/n),z) for k in range(n)]
r.add(sweep(np.array([(-.12,.03),(.16,.03),(.22,-.05),(.22,-.42),(.14,-.50),(-.02,-.50),(-.02,-.10),(-.12,-.06)]),circ(R,0),True,'copper')); r.add([tube(circ(R+.20,z),.035,8,'gilt',True) for z in(-.05,-.45)])
for k in range(6): a=TAU*k/6; r.add(box((0,0,0),(R*2-.2 if k<3 else .2,.16,.26),'ironrib').xf(rotz(a),(0,0,-.24)) if k<3 else [])
for k in range(24): a=TAU*k/24; r.add(star(.13,.055,5,.04).xf(rotz(a-math.pi/2+math.pi),((R+.24)*math.cos(a),(R+.24)*math.sin(a),-.25)))
# rail
RR=R-.22; r.add([tube(circ(RR,1.05),.045,8,'brass',True),tube(circ(RR,.62),.018,6,'brass',True)]); r.add([baluster(1.0,.035,'brass').xf(None,(RR*math.cos(TAU*(k+.5)/24),RR*math.sin(TAU*(k+.5)/24),0)) for k in range(24)])
for k in range(24): a=TAU*(k+.5)/24; r.colbox((RR*math.cos(a),RR*math.sin(a),.8),(.12,2*RR*math.tan(math.pi/24)+.05,1.7),'metal',rotz(a),who='move')
r.collide(Part([(0,0,0)]+[(5.2*math.cos(TAU*k/32),5.2*math.sin(TAU*k/32),0) for k in range(32)],[(0,1+k,1+(k+1)%32) for k in range(32)]),'metal','move')
# the great candles
for k in range(12):
    a=TAU*(k+.5)/12; p=np.array([(R+.62)*math.cos(a),(R+.62)*math.sin(a),-.30]); h=1.5+.5*G.random(); r.add([lathe([(0,-.10),(.10,-.12),(.26,-.02),(.30,.06),(.22,.05),(.19,.16),(0,.16)],16,'gilt').xf(None,p),tube([(R*math.cos(a)*1.03,R*math.sin(a)*1.03,-.35),p+[0,0,-.06]],.05,6,'gilt'),candle(h,.135,seed=k,seg=14).xf(None,p+[0,0,.14])]); r.flame(p+[0,0,h+.24],2.6,70); r.colcyl(p,.16,h+.2,'wax',8,who='shot')
# chains to the ring above
def chain(a,b,s=.13):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); n=int(L/(s*1.55)); d/=L; x=np.cross(d,[0,0,1.]) if abs(d[2])<.95 else np.cross(d,[1.,0,0]); x/=np.linalg.norm(x); y=np.cross(d,x); M=np.stack([x,d,y],1); o=[]
    for i in range(n): o.append(tube([(.38*s*math.cos(t),s*math.sin(t),0) for t in np.linspace(0,TAU,9)[:-1]],s*.13,4,'steel',True).xf(M@(roty(math.pi/2) if i%2 else np.eye(3)),a+d*(i+.5)*s*1.55))
    return o
for k in range(4): a=TAU*k/4+math.pi/4; r.add(chain((R*math.cos(a),R*math.sin(a),0),(.7*math.cos(a),.7*math.sin(a),9.0))); r.add(lathe([(0,0),(.14,0),(.16,.05),(.08,.14),(0,.16)],10,'brass').xf(None,(R*math.cos(a),R*math.sin(a),.02)))
r.add(tube(circ(.75,9.05,20),.07,8,'brass',True)); r.add(chain((0,0,9.0),(0,0,34),.22)); r.add([tube([(.75*math.cos(TAU*k/4),.75*math.sin(TAU*k/4),9.05),(0,0,9.9)],.04,6,'brass') for k in range(4)])
# the winding post
r.add([lathe([(.46,0),(.46,.10),(.36,.16),(.32,.80),(.38,.86),(.38,.94),(0,.94)],20,'copper',light='vc'),lathe([(.47,.02),(.50,.06),(.47,.10)],20,'gilt'),lathe([(.0,.94),(.22,.94),(.22,.98),(.05,1.0),(.05,1.18),(0,1.18)],16,'brass')]); r.colcyl((0,0,0),.46,1.0,'metal',10); r.instance('lever',[tube([(0,0,0),(0,-.30,.34)],.024,7,'steel'),lathe([(0,-.07),(.05,-.05),(.065,0),(.05,.05),(0,.07)],12,'brass').xf(None,(0,-.32,.37))],(0,0,1.10)); r.mark('lever',(0,-.2,1.3))
# her case
cx,cy=2.35,1.7; RC=rotz(-.62)
for b,m in((box((0,0,.05),(1.55,.52,.10),'mahogany',.02),0),(box((0,.24,.20),(1.55,.05,.36),'mahogany',.01),0),(box((0,-.24,.20),(1.55,.05,.36),'mahogany',.01),0),(box((.755,0,.20),(.05,.50,.36),'mahogany',.01),0),(box((-.755,0,.20),(.05,.50,.36),'mahogany',.01),0),(box((0,0,.13),(1.44,.42,.06),'velvet',.02),0)): r.add(b.xf(RC,(cx,cy,0)))
lid=[box((0,-.26,.03),(1.58,.54,.07),'mahogany',.02,light='vc')]; tx_,w_=text('O. NOT A TOY',.15,'linen',.11,2); lid.append(tx_.xf(rotz(math.pi)@rotx(-math.pi/2)@np.diag([1,1,1.]),(w_/2,-.20,.075)) if 0 else tx_.xf(rotx(-math.pi/2),(-w_/2,-.34,.072))); lid+=[box((dx,-.26,.035),(.05,.56,.085),'brass',.01,light='vc') for dx in(-.62,.62)]
r.instance('lid',[merge([p for p in lid if p.mat==m]) for m in('mahogany','linen','brass')],tuple(RC@np.array([0,.26,.38])+np.array([cx,cy,0])),RC); r.colbox((cx,cy,.22),(1.6,.56,.44),'wood',RC); r.mark('case',tuple(RC@np.array([0,0,.24])+np.array([cx,cy,0]))); r.mark('case2',tuple(RC@np.array([1.,0,.24])+np.array([cx,cy,0])))
# spare candles, a crate and a barrel to get behind
cr,_=ph_model('wooden_crate_01',maxtris=600,default='planks'); r.add(cr,t=(-2.55,1.9,0),R=rotz(.4),sc=[1.0]*3); r.colbox((-2.55,1.9,.4),(.9,.7,.8),'wood',rotz(.4)); br,_=ph_model('wine_barrel_01',maxtris=900,default='planks'); r.add(br,t=(-2.2,-2.35,0)); r.colcyl((-2.2,-2.35,0),.38,1.0,'wood',10)
for j in range(6): r.add(candle(1.3,.10,seed=30+j,seg=10,drip=False).xf(rotz(.3)@roty(math.pi/2),(2.15,-2.5+.0+.21*(j%3)+(.10 if j>2 else 0),.10+(.18 if j>2 else 0))))
r.colbox((2.8,-2.15,.2),(1.4,.8,.42),'wax',rotz(.3))
# walls you cannot see but bullets and wax can: the storeys go past, this stays
r.collide(surface(lambda u,v:np.array([7.0*math.cos(TAU*u),7.0*math.sin(TAU*u),-60+130*v]),32,1),'shell')
r.light((0,0,3.2),60,(1,.62,.32),.5); r.mark('start',(0,-3.2,0)); r.build(lm=1024,spp=96,vcspp=48,quick=Q,ambient=(.0030,.0032,.0040),gain=2.4,bounds=((-6.5,-6.5,-.5),(6.5,6.5,7)))
