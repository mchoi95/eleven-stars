"""Right under the lid of the world. Twelve places round a well; eleven of them have a star."""
from lib import *
Q='quick' in sys.argv; r=Room('sky'); G=rng(9); RX,RZ,CZ=12.6,10.8,-2.2; W0,W1=3.7,9.7
el=lambda a,e:np.array([RX*math.cos(a)*math.cos(e),RX*math.sin(a)*math.cos(e),CZ+RZ*math.sin(e)])
def en(a,e): p=el(a,e); n=-np.array([p[0]/RX**2,p[1]/RX**2,(p[2]-CZ)/RZ**2]); return n/np.linalg.norm(n)
E0,E1=-.16,1.42; dome=lambda u,v:el(TAU*u+TAU/48,E0+(E1-E0)*v); dn=lambda u,v:en(TAU*u+TAU/48,E0+(E1-E0)*v)
r.add(plates(dome,dn,24,8,(2,3),mat='shell',rs=.06,seed=21)); r.collide(surface(dome,48,14),'shell'); r.add(surface(lambda u,v:dome(u,v)-dn(u,v)*.14,48,10,'black',True,'none'))
r.add(lathe([(0,-.55),(.25,-.55),(.4,-.35),(1.1,-.22),(1.9,-.05),(1.95,.10)],36,'gilt'),t=(0,0,CZ+RZ*math.sin(E1)-.02)); r.colcyl((0,0,CZ+RZ*math.sin(E1)-.2),2.0,.6,'metal',16); r.mark('apex',(0,0,CZ+RZ*math.sin(E1)-.5))
for k in range(12):   # great ribs between the places
    a=TAU*(k+.5)/12+math.pi/2; vs=np.linspace(E0,1.36,18); r.add(sweep(np.array([(-.20,0),(-.20,.07),(-.05,.10),(-.05,.42),(-.17,.45),(-.17,.52),(.17,.52),(.17,.45),(.05,.42),(.05,.10),(.20,.07),(.20,0)]),[el(a,e)+en(a,e)*.02 for e in vs],mat='ironrib',up=en(a,.6)))
    r.add([rivet(el(a+s*.012,e)+en(a,e)*.10,en(a,e),.045) for e in np.linspace(0,1.3,16) for s in(-1,1)])
for e,rr in((.02,.10),(.62,.09),(1.05,.08)): r.add(tube([el(a,e)+en(a,e)*.30 for a in np.linspace(0,TAU,73)[:-1]],rr,8,'copper',True))
# ---- the ring to walk on: grating over beams
def grate(x0,x1,step,wd,dp):
    o=[]; n=int(W1/step)
    for i in range(-n,n+1):
        y=i*step; w=math.sqrt(max(0,W1*W1-y*y)); i0=math.sqrt(max(0,W0*W0-y*y)) if abs(y)<W0 else 0
        if w<.2: continue
        if i0>0: o+=[box((s*(i0+w)/2,y,-dp/2),(w-i0,wd,dp),'ironrib',light='vc') for s in(-1,1)]
        else: o.append(box((0,y,-dp/2),(2*w,wd,dp),'ironrib',light='vc'))
    return o
r.add(grate(0,0,.135,.034,.07)); cr=lambda rad,z,n=60:[(rad*math.cos(TAU*k/n),rad*math.sin(TAU*k/n),z) for k in range(n)]
for rad in(W0+.05,6.7,W1-.05): r.add(sweep(np.array([(-.14,.02),(.14,.02),(.14,-.05),(.04,-.09),(.04,-.40),(.14,-.44),(-.14,-.44),(-.04,-.40),(-.04,-.09),(-.14,-.05)][::-1]),cr(rad,0),True,'copper' if rad!=6.7 else 'ironrib'))
for k in range(12): a=TAU*(k+.5)/12+math.pi/2; R_=rotz(a); r.add(box((0,0,0),(W1-W0+2.6,.22,.34),'ironrib').xf(R_,R_@np.array([(W0+W1)/2+1.2,0,-.24])))
for rad,n,hh in((W0+.12,24,.92),(W1-.12,60,1.05)):
    r.add([tube(cr(rad,hh),.045,8,'brass',True),tube(cr(rad,hh*.58),.018,6,'brass',True)]+[baluster(hh-.03,.032,'brass').xf(None,(rad*math.cos(TAU*k/n),rad*math.sin(TAU*k/n),0)) for k in range(n)])
    for k in range(n): a=TAU*(k+.5)/n; r.colbox((rad*math.cos(a),rad*math.sin(a),.8),(.12,2*rad*math.tan(math.pi/n)+.04,1.6),'metal',rotz(a),who='move')
f=[]; v=[]; n=60
for k in range(n): a=TAU*k/n; v+=[((W0-.1)*math.cos(a),(W0-.1)*math.sin(a),0),((W1+.1)*math.cos(a),(W1+.1)*math.sin(a),0)]
for k in range(n): j=(k+1)%n; f.append((2*k,2*k+1,2*j+1,2*j))
r.collide(Part(v,f),'metal','move'); r.collide(Part([(x,y,-.03) for x,y,z in v],f),'metal','shot')
# ---- twelve places
NAMES=['LINNET','OTTO','MAEVE','PIP','OLD SAL','JUN','ROSA','IDRIS','TAM','WREN','O.','']; EL=[1.02,.80,.66,.92,.74,1.05,.70,.86,.64,.96,.55,.86]; TH=[math.pi/2+TAU*k/12 for k in range(12)]
KEEP=[None,'vintage_binocular','tea_set_01','painted_wooden_stool','mantel_clock_01','brass_vase_01','wicker_basket_01','book_encyclopedia_set_01','brass_pot_01','wooden_bucket_01','crowbar_01',None]
stars=[]; shr=[]
for k in range(12):
    a=TH[k]; B=rotz(a-math.pi/2); c=B@np.array([0,W1-.62,0]); at=lambda x,y,z:B@np.array([x,y,z])+c; p=el(a,EL[k]); q=en(a,EL[k]); stars.append(p+q*.06); shr.append(tuple(c))
    r.add([box((0,0,0),(.92,.42,.05),'mahogany',.015).xf(B,at(0,0,.92)),box((0,0,0),(.78,.30,.80),'copper',.03).xf(B,at(0,.03,.48)),box((0,0,0),(.96,.46,.08),'copper',.02).xf(B,at(0,0,.05))]); r.colbox(at(0,0,.5),(.92,.44,1.0),'wood',B)
    fr=[at(x,.16,z) for x,z in arch(0,.95,.86,.46,10)]; r.add(tube(fr,.022,6,'gilt')); r.add(poly_extrude(arch(0,.95,.84,.45,10),[],.03,'nightblue').xf(B,at(0,.185,0)))
    if NAMES[k]:
        t,w=text(NAMES[k],.105,'gilt',.12,k); r.add(t.xf(B@np.eye(3),at(-w/2,.135,1.44)))
        r.add(star(.10,.042,5,.03).xf(B,at(0,.15,1.70))); r.add([lathe([(.028,0),(.042,.02),(.046,.09),(.040,.09),(.036,.02),(0,.01)],10,'copper').xf(None,at(.30,-.02,.945)),candle(.09,.026,seed=k).xf(None,at(.30,-.02,.955))]); r.flame(at(.30,-.02,1.11),1.0,30)
        for j in range(3): h=.05+.08*G.random(); x=.20-.09*j; r.add(candle(h,.018,seed=k*7+j).xf(None,at(x,.06,.945)))
        if KEEP[k]:
            try:
                m,_=ph_model(KEEP[k],maxtris=600,default='brass'); lo=np.min([np.asarray(z.v).min(0) for z in m],0); hi=np.max([np.asarray(z.v).max(0) for z in m],0); s_=.34/max(hi-lo); r.add(m,t=at(-.17,0,.945),R=B@rotz(.5+k),sc=[s_]*3)
            except Exception as e: print('keep',KEEP[k],e)
        if k==0:   # a paper bird, and a crayon
            w_=.13; vv=[(0,-.09,0),(0,.07,.01),(w_,-.01,.05),(-w_,-.01,.05),(0,.13,.03),(0,0,-.03)]; ff=[(0,2,1),(0,1,3),(0,5,2),(0,3,5)]; r.add(Part(vv,ff+[x[::-1] for x in ff],None,'linen',False,'vc').xf(B@rotz(.6),at(-.16,-.02,.99))); r.add(tube([at(-.05,-.10,.955),at(.05,-.12,.955)],.008,6,'velvet'))
    # collar of rivets round each star
    if k<11:
        z=np.cross(q,[0,0,1.]); z/=np.linalg.norm(z); y=np.cross(z,q); r.add(tube([p+q*.05+.62*(z*math.cos(t)+y*math.sin(t)) for t in np.linspace(0,TAU,25)[:-1]],.035,6,'gilt',True)); r.add([rivet(p+q*.05+.50*(z*math.cos(t)+y*math.sin(t)),q,.035) for t in np.linspace(0,TAU,13)[:-1]])
r.mark('stars',[tuple(x) for x in stars]); r.mark('norms',[tuple(en(TH[k],EL[k])) for k in range(12)]); r.mark('shr',shr)
# hanging lamps on the ribs, a few chains into the dark
for k in range(12):
    if k%2: continue
    a=TAU*(k+.5)/12+math.pi/2; p=el(a,.50)+en(a,.5)*.6; r.add([tube([p+[0,0,1.2],p+[0,0,.30]],.012,5,'brass'),lathe([(0,.32),(.13,.26),(.17,.03),(.15,0),(.03,-.02)],12,'brass').xf(None,p)]); r.flame(p+[0,0,.07],1.5,95)
for k in range(6): a=TAU*(k+.25)/6; r.light((11*math.cos(a),11*math.sin(a),2.6),16,(1,.62,.32),.5); r.light((8.2*math.cos(a+.5),8.2*math.sin(a+.5),5.6),12,(.55,.70,1.0),.6)
r.mark('start',(0,-6.6,0)); r.build(lm=1536,spp=96,vcspp=32,quick=Q,ambient=(.0026,.0032,.0044),gain=2.6,bounds=((-10,-10,.1),(10,10,7.5)))
