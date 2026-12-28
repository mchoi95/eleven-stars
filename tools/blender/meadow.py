"""On top of the sky. Grass, evening, and twelve holes in the ground."""
from lib import *
Q='quick' in sys.argv; r=Room('meadow'); G=rng(4); RX=12.6
H=lambda x,y:-(x*x+y*y)/95.+.10*math.sin(x*.35+1)*math.sin(y*.31)+.05*math.sin(x*.9)*math.cos(y*.8+2)
def up(x,y): e=.05; n=np.array([(H(x-e,y)-H(x+e,y))/(2*e),(H(x,y-e)-H(x,y+e))/(2*e),1.]); return n/np.linalg.norm(n)
def tilt(n,a=0): z=n; x=np.cross([0,1,0.],z); x/=np.linalg.norm(x); y=np.cross(z,x); return np.stack([x,y,z],1)@rotz(a)
EL=[1.02,.80,.66,.92,.74,1.05,.70,.86,.64,.96,.55,.86]; TH=[math.pi/2+TAU*k/12 for k in range(12)]
P=[(RX*math.cos(a)*math.cos(e),RX*math.sin(a)*math.cos(e)) for a,e in zip(TH,EL)]
# the hill: rings of ground, finer near the middle, open at the twelve holes (they are dark discs laid on top)
R=np.concatenate([np.linspace(0,13,44),np.linspace(13.6,46,26)]); n=120; v=[]; f=[]
for q in R:
    for k in range(n): x,y=q*math.cos(TAU*k/n),q*math.sin(TAU*k/n); v.append((x,y,H(x,y)))
for i in range(len(R)-1):
    for k in range(n): j=(k+1)%n; a,b,c,d=i*n+k,i*n+j,(i+1)*n+j,(i+1)*n+k; f.append((a,d,c,b)) if i else f.append((a,d,c))
g=Part(v,f,None,'turf',True,'vc'); r.add(g); m=60; v2=[(x,y,H(x,y)) for x in np.linspace(-15,15,m) for y in np.linspace(-15,15,m)]; f2=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(m-1) for j in range(m-1)]; r.collide(Part(v2,f2),'ground')
for k in range(40): a=TAU*(k+.5)/40; x,y=13.4*math.cos(a),13.4*math.sin(a); r.colbox((x,y,H(x,y)+1),(.3,2.2,5),'ground',rotz(a),who='move')
# ---- the edge of each hole: iron, torn upward by the shot, rusted where the weather gets it
for k,(x,y) in enumerate(P):
    n_=up(x,y); B=tilt(n_,k); rr=.46 if k==11 else .34; z=H(x,y)
    ring=[]; N=15
    for i in range(N):
        a0,a1=TAU*i/N,TAU*(i+.93)/N; am=(a0+a1)/2; L=.10+.17*G.random(); w=.0; c=lambda a,q,h:(q*math.cos(a),q*math.sin(a),h)
        v=[c(a0,rr*1.02,.0),c(a1,rr*1.02,.0),c(am+.10*G.normal(),rr*1.04+L*.75,.05+L*.9),c(a0,rr*1.55,-.05),c(a1,rr*1.55,-.05)]; ring.append(Part(v,[(0,1,2),(2,1,0),(0,3,4,1),(1,4,3,0)],None,'shell' if k==11 else 'ironrib',False,'vc').xf(B,(x,y,z+.02)))
    ring.append(lathe([(rr*1.62,-.06),(rr*1.5,.02),(rr*1.25,.05),(rr*1.02,.035),(rr*1.0,-.12)],28,'ironrib').xf(B,(x,y,z))); r.add(ring); r.colcyl((x,y,z-.2),rr*.96,.22,'metal',12,who='move')
r.mark('holes',[(x,y,H(x,y)) for x,y in P]); r.mark('norms',[tuple(up(x,y)) for x,y in P])
# ---- what they have made their homes out of
def put(name,x,y,rot=0,size=None,tris=1400,default='planks',dz=0.,sc=None):
    m_,_=ph_model(name,maxtris=tris,default=default); hi=np.max([np.asarray(z.v).max(0) for z in m_],0); lo=np.min([np.asarray(z.v).min(0) for z in m_],0); s=sc or (size/max(hi-lo) if size else 1.); r.add(m_,t=(x,y,H(x,y)+dz),R=tilt(up(x,y),rot),sc=[s]*3); return hi*s
def beside(k,out=.95,side=0.): x,y=P[k]; a=math.atan2(y,x); return x+math.cos(a)*out-math.sin(a)*side,y+math.sin(a)*out+math.cos(a)*side,a
for k,name in((0,'painted_wooden_chair_01'),(2,'painted_wooden_stool'),(4,'painted_wooden_bench'),(5,'wooden_stool_01'),(7,'GreenChair_01'),(9,'painted_wooden_stool')):
    x,y,a=beside(k,1.05,.35 if k%2 else -.45); put(name,x,y,a+math.pi/2,tris=900); r.colcyl((x,y,H(x,y)-.1),.42,1.1,'wood',8,who='move')
for k,name,s in((0,'vintage_oil_lamp',.34),(1,'vintage_binocular',.24),(2,'tea_set_01',.42),(3,'wooden_bucket_01',.36),(5,'brass_vase_01',.34),(6,'wicker_basket_01',.48),(7,'book_encyclopedia_set_01',.34),(8,'brass_pot_01',.34),(9,'wooden_lantern_01',.36),(10,'wicker_basket_01',.50)):
    x,y,a=beside(k,.55,.62 if k%2 else .68); put(name,x,y,k,s,700,'brass')
# the way back in: a round iron door in the middle, with nothing on it to hold. everybody has tried.
z=H(0,0); r.add(lathe([(1.55,-.12),(1.55,.05),(1.42,.09),(1.30,.09),(1.27,.05),(1.2,.06),(.62,.12),(.58,.15),(.50,.16),(0,.17)],48,'shell').xf(None,(0,0,z))); r.add([rivet((1.42*math.cos(t),1.42*math.sin(t),z+.10),(0,0,1),.05) for t in np.linspace(0,TAU,25)[:-1]]+[rivet((.9*math.cos(t),.9*math.sin(t),z+.10),(0,0,1),.035) for t in np.linspace(0,TAU,13)[:-1]]); r.colcyl((0,0,z-.2),1.5,.36,'metal',20)
r.add([box((0,0,0),(.30+.25*G.random(),.02,.006),'steel',R=rotz(G.normal(0,.5)+(1.57 if i%2 else 0))).xf(None,(1.05*math.cos(i*.7)+G.normal(0,.08),1.05*math.sin(i*.7)+G.normal(0,.08),z+.092)) for i in range(14)])
put('crowbar_01',1.05,-1.25,.6,.75,500,'steel',.03); put('rusted_spade_01',-1.5,.9,2.2,1.0,500,'steel',.05); r.add([tube([(-.4+.06*i,.1+.05*math.sin(i*2.),z+.18),(-.3+.05*i,.32+.03*i,z+.20)],.006,4,'turf') for i in range(6)])
# washing on a line, with the sun behind it
A_,B_=np.array([-10.6,3.4]),np.array([-7.6,7.6]); 
for q in(A_,B_): r.add(tube([(q[0],q[1],H(*q)-.1),(q[0]+.05,q[1],H(*q)+2.15)],.035,7,'planks')); r.colcyl((q[0],q[1],H(*q)-.1),.08,2.2,'wood',6)
za=H(*A_)+2.08; zb=H(*B_)+2.08; line=lambda t:np.array([*(A_+(B_-A_)*t),za+(zb-za)*t-.22*math.sin(t*math.pi)]); r.add(tube([line(t) for t in np.linspace(0,1,14)],.007,4,'linen')); d=(B_-A_)/np.linalg.norm(B_-A_)
for t0,w,h,mt in((.08,.62,.95,'linen'),(.27,.40,.62,'redwool'),(.42,.95,1.15,'linen'),(.68,.36,.55,'ochre'),(.80,.50,.85,'linen')):
    p0=line(t0+w/2/np.linalg.norm(B_-A_)); nu,nv=8,8; v=[(( i/nu-.5)*w,.03*math.sin(i*1.9)*(j/nv),-h*j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; r.instance('wash%d'%int(t0*100),Part(v,f,None,mt,True,'vc'),p0,rotz(math.atan2(d[1],d[0])))
r.mark('hatch',(0,0,z)); r.mark('sheet',tuple(line(.5)))
r.build(lm=64,spp=32,vcspp=96,quick=Q,ambient=(.34,.44,.60),bounds=((-13,-13,-1.5),(13,13,3)))
