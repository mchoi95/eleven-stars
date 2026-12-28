"""Eleven Stars: every sound effect. Synthesised (struck-metal modes, wax, air, water) and layered with public-domain recorded hits.
usage: sfx.py            (all)     sfx.py name [name...]"""
from band import *
import subprocess, json, zlib
from concurrent.futures import ThreadPoolExecutor
O='/home/user/eleven-stars/public/assets/sfx/'; TMP='/tmp/claude-0/s/826179941894/scratchpad/sfxw/'; os.makedirs(O,exist_ok=True); os.makedirs(TMP,exist_ok=True)
P=VS+'Percussion/'; V1=VS+'VSCO 1 Percussion/'; ID=VC+'Idiophones/Struck Idiophones/'; MB=VC+'Membranophones/Struck Membranophones/'
R=np.random.default_rng(11)
def T(d): return np.arange(int(d*SR))/SR
def nz(d): return R.standard_normal(int(d*SR)).astype('f8')
def flt(x,kind,f,o=2): return sosfilt(butter(o,np.clip(np.array(f,float)/(SR/2),1e-4,.99),kind,output='sos'),x)
def lp(x,f,o=2): return flt(x,'low',f,o)
def hp(x,f,o=2): return flt(x,'high',f,o)
def bp(x,a,b,o=2): return flt(x,'band',[a,b],o)
def ex(d,tau,a=.001): t=T(d); return np.exp(-t/tau)*np.minimum(1,t/a)
def sweep(d,f0,f1,tau): t=T(d); f=f1+(f0-f1)*np.exp(-t/tau); return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(d,f,tau,amp=None,bend=0,hard=1.): 
    t=T(d); y=np.zeros(len(t)); n=len(f)
    for i,q in enumerate(f):
        if q>SR*.45: continue
        a=(amp[i] if amp is not None else 1/(1+i*.35))*R.uniform(.7,1.2)*hard**i; tt=tau*(f[0]/q)**.55*R.uniform(.8,1.2); y+=a*np.sin(2*np.pi*q*(t+bend*tt*(1-np.exp(-t/tt)))+R.uniform(0,6.28))*np.exp(-t/tt)
    return y*np.minimum(1,t/.0006)
def plate(d,f,tau,n=14,spread=1.): k=np.sort(np.concatenate([[1],1+np.cumsum(R.uniform(.18,.72,n-1)*spread)])); return modes(d,f*k,tau,1/(1+.18*np.arange(n)))
def mix(d,*L):
    y=np.zeros((int(d*SR),2))
    for q in L:
        x,at,g=q[0],q[1],q[2]; pan=q[3] if len(q)>3 else 0; i=int(at*SR); x=np.asarray(x,'f8'); 
        if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
        n=min(len(x),len(y)-i)
        if n>200: k=int(min(n*.35,.09*SR)); x=x[:n].copy(); x[-k:]*=(np.linspace(1,0,k)**1.5)[:,None]
        if n>0: y[i:i+n]+=x[:n]*g
    return y
_S={}
def smp(g,rate=1,cut=9,v=None):
    if g not in _S: _S[g]=sorted(glob.glob(g,recursive=True)); assert _S[g],g
    f=_S[g][R.integers(len(_S[g]))]; x=wav(f).astype('f8'); x=x/(np.abs(x).max()+1e-9)
    if rate!=1: n=int(len(x)/rate); i=np.arange(n)*rate; x=np.stack([np.interp(i,np.arange(len(x)),x[:,k]) for k in(0,1)],1)
    n=int(cut*SR)
    if len(x)>n: x=x[:n].copy(); k=int(min(.25,cut*.4)*SR); x[-k:]*=np.linspace(1,0,k)[:,None]
    return x
def grains(d,n,make,t0=0,spread=.3,curve=2.,amp=(.2,1),pan=.7):
    y=np.zeros((int(d*SR),2))
    for i in range(n):
        at=t0+spread*R.uniform()**curve; x=make(); g=R.uniform(*amp)*(1-.6*(at-t0)/max(spread,1e-3)); y+=mix(d,(x,at,g,R.uniform(-pan,pan)))
    return y
def shard(lo,hi,tau=.03): f=R.uniform(lo,hi); return modes(.16,f*np.array([1,1.58,2.24,2.91]),tau*R.uniform(.5,1.4),[1,.6,.4,.25])
def wob(d,f,a): t=T(d); return 1+a*np.sin(2*np.pi*f*t+R.uniform(0,6.28))
def drift(d,rate,lo,hi): n=max(3,int(d*rate)+2); p=R.uniform(lo,hi,n); p[-1]=p[0]; x=np.linspace(0,n-1,int(d*SR)); i=np.minimum(x.astype(int),n-2); u=x-i; u=u*u*(3-2*u); return p[i]*(1-u)+p[i+1]*u
def drip(f=900,d=.18): t=T(d); fr=f*(1+1.2*t/d); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/(d*.22))*np.minimum(1,t/.002)
def wax(d,f=240,tau=.06): return modes(d,f*np.array([1,1.47,2.09,2.56,3.3]),tau,[1,.7,.45,.3,.2])
S={}
def snd(name,d,db=-14,var=1,peak=.92,fade=.03,br=None):
    def w(fn): S[name]=(fn,d,db,var,peak,fade,br); return fn
    return w
LOOPS={}
# ---------- guns
@snd('rivet',.55,-11,3)
def _(d): return mix(d,(sweep(.3,210,46,.028)*ex(.3,.075),0,1.0),(bp(nz(.05),900,5200)*ex(.05,.008),0,.5),(smp(P+'BrakeDrum1_Hammer_v3*.wav',1.5*R.uniform(.96,1.04),.16),.002,.45),(plate(.3,310*R.uniform(.97,1.03),.05,9),.004,.16),(hp(nz(.4),2600)*ex(.4,.07,.012),.03,.085),(smp(P+'Claves1_Hit_v3*.wav',.55,.12),.055,.16,.3),(smp(P+'BDrumNewhit_v7*.wav',1.6,.3),0,.55))
@snd('colander',1.1,-8.5)
def _(d): return mix(d,(sweep(.6,170,34,.045)*ex(.6,.16),0,1.2),(bp(nz(.16),400,6500)*ex(.16,.028),0,.8),(smp(P+'BDrumNewhit_v7*.wav',1.1,.7),0,.8),(plate(.9,196,.22,16,.9),.004,.30),(smp(P+'BrakeDrum1_Hammer_v3*.wav',.62,.5),.004,.5),(hp(nz(.7),1800)*ex(.7,.16,.02),.04,.12),(grains(.6,9,lambda:shard(1800,5200,.05),.01,.14,1,(.3,.8)),0,.18))
@snd('skylight',2.4,-7.5,fade=.6)
def _(d): return mix(d,(sweep(1.6,150,24,.09)*ex(1.6,.42),0,1.3),(bp(nz(.4),200,7000)*ex(.4,.05),0,.9),(smp(MB+'Bass Drum 1/*_v7_*.wav',.75,1.6),0,1.),(smp(P+'Anvil_Hit1_v3*.wav',.42,2),.006,.5),(plate(2.2,98,.7,18,.8),.006,.35),(hp(nz(1.6),1400)*ex(1.6,.35,.03),.05,.14),(modes(2.2,np.array([587,880,1175,1760,2349]),.9),.05,.10))
@snd('charge',.62,-17)
def _(d): t=T(d); f=130*2**(2.4*(t/d)**1.4); w=np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(2*np.pi*np.cumsum(f*2.01)/SR)+.2*np.sin(2*np.pi*np.cumsum(f*3.02)/SR); return mix(d,(w*(.12+.88*(t/d)**1.5)*(1+.25*np.sin(2*np.pi*np.cumsum(9+34*t/d)/SR)),0,.5),(bp(nz(d),1200,5000)*(t/d)**2.2,0,.22),(smp(P+'BrakeDrum1_Hammer_v1*.wav',1.9,.12),0,.3))
@snd('reload',.75,-17)
def _(d): return mix(d,(smp(P+'BrakeDrum1_Hammer_v1*.wav',1.35,.12),0,.6,-.2),(hp(nz(.2),2500)*ex(.2,.05,.01),.03,.22),(smp(P+'Claves1_Hit_v1*.wav',.42,.15),.22,.5,.2),(grains(.35,7,lambda:shard(2400,5000,.02),0,.26,1,(.4,.8),.3),.26,.3),(smp(P+'BrakeDrum1_Hammer_v1*.wav',1.1,.14),.56,.5))
@snd('reload_end',.4,-14)
def _(d): return mix(d,(smp(P+'BrakeDrum1_Hammer_v3*.wav',1.15,.2),0,.8),(sweep(.1,190,90,.03)*ex(.1,.03),0,.7),(modes(.35,np.array([1175,1760,2637]),.12),.02,.12),(smp(P+'Claves1_Hit_v2*.wav',.5,.12),.05,.3))
@snd('equip',.5,-17)
def _(d): return mix(d,(lp(nz(.2),1800)*ex(.2,.05,.03),0,.4),(smp(P+'BrakeDrum1_Hammer_v1*.wav',.9,.2),.12,.6),(plate(.3,520,.05,7),.13,.18),(smp(P+'Claves1_Hit_v1*.wav',.6,.1),.24,.3))
@snd('dry',.16,-20)
def _(d): return mix(d,(smp(P+'Claves1_Hit_v1*.wav',.7,.08),0,.6),(plate(.1,1400,.012,5),.012,.3))
@snd('tick',.14,-20)
def _(d): return mix(d,(modes(.13,np.array([1480,2960,4120]),.03,[1,.4,.3]),0,.6),(smp(P+'Claves1_Hit_v1*.wav',1.3,.05),0,.35))
# ---------- what bullets do
@snd('hole',1.0,-12.5,3)
def _(d): f=R.uniform(.94,1.06); return mix(d,(smp(P+'Anvil_Hit1_v3*.wav',.80*f,.7),0,.65),(plate(.9,232*f,.20,15,.85),0,.42),(bp(nz(.05),1500,7000)*ex(.05,.007),0,.55),(sweep(.2,240,72,.03)*ex(.2,.05),0,.7),(grains(.5,6,lambda:shard(2600,6000,.02),.05,.35,1.5,(.2,.6)),0,.18))
@snd('hole_big',2.6,-9,fade=.8)
def _(d): return mix(d,(smp(ID+'Gong 1/*.wav',.8,2.5),0,.5),(smp(P+'Anvil_Hit1_v3*.wav',.45,2),0,.7),(plate(2.3,112,.6,20,.8),0,.45),(bp(nz(.12),600,7000)*ex(.12,.02),0,.7),(sweep(.6,160,38,.05)*ex(.6,.15),0,1.),(grains(1.2,22,lambda:shard(1500,5200,.04),.06,.9,1.6,(.2,.7)),0,.28))
@snd('day',1.6,-21,fade=.6)
def _(d): 
    t=T(d); y=np.zeros(len(t))
    for f,a in((587.3,1),(880,.8),(1174.7,.55),(1760,.35),(2349,.2)): y+=a*np.sin(2*np.pi*f*t*(1+.0006*R.uniform(-1,1))+R.uniform(0,6))*(1+.15*np.sin(2*np.pi*R.uniform(4,6)*t))
    e=np.minimum(1,t/.09)*np.exp(-np.maximum(0,t-.15)/.45); return mix(d,(y*e,0,.4),(bp(nz(d),3000,9000)*e,0,.05))
@snd('plug',.9,-12)
def _(d): return mix(d,(lp(nz(.25),700)*ex(.25,.05,.004),0,1.),(sweep(.25,320,70,.05)*ex(.25,.07),0,.8),(wax(.3,190,.05),.01,.5),(hp(nz(.8),4200)*ex(.8,.2,.05)*np.abs(nz(.8)**2)*.4,.06,.10),(plate(.5,160,.09,8),.01,.2))
@snd('clang',.7,-14,3)
def _(d): return mix(d,(smp(P+'BrakeDrum1_Hammer_v2*.wav',R.uniform(.8,1.1),.5),0,.6),(plate(.6,R.uniform(380,520),.12,12),0,.4),(bp(nz(.03),2000,8000)*ex(.03,.005),0,.4))
@snd('chip',.3,-17,3)
def _(d): return mix(d,(bp(nz(.06),900,6000)*ex(.06,.011),0,.7),(grains(.25,7,lambda:bp(nz(.02),1800,7000)*ex(.02,.004),.01,.18,1.5,(.2,.7)),0,.5),(smp(P+'Claves1_Hit_v1*.wav',R.uniform(.6,.8),.06),0,.3))
@snd('wood',.4,-15,2)
def _(d): return mix(d,(smp(P+'LogDrumHi_MedM_v3*.wav',R.uniform(1.1,1.4),.2),0,.6),(bp(nz(.05),700,5000)*ex(.05,.01),0,.6),(grains(.3,8,lambda:bp(nz(.015),1500,5000)*ex(.015,.004),.01,.2,1.4,(.2,.6)),0,.5))
@snd('cloth',.28,-19)
def _(d): return mix(d,(lp(nz(.2),1500)*ex(.2,.035,.003),0,.8),(sweep(.1,150,70,.03)*ex(.1,.03),0,.5))
@snd('glass',.8,-15)
def _(d): return mix(d,(bp(nz(.04),2500,9000)*ex(.04,.008),0,.6),(grains(.7,26,lambda:shard(2200,7500,.05),0,.45,2,(.2,1)),0,.5))
@snd('splash',.6,-17)
def _(d): return mix(d,(bp(nz(.4),500,4200)*ex(.4,.07,.006),0,.6),(grains(.5,12,lambda:drip(R.uniform(500,1700),R.uniform(.05,.14)),.02,.35,1.3,(.2,.7)),0,.45),(sweep(.12,260,90,.04)*ex(.12,.035),0,.6))
# ---------- wax people
@snd('tink',.35,-15,4)
def _(d): f=R.uniform(1500,2100); return mix(d,(modes(.33,f*np.array([1,1.52,2.31,3.2]),.05,[1,.7,.5,.3]),0,.5),(smp(P+'Claves1_Hit_v3*.wav',R.uniform(1.1,1.4),.07),0,.45),(bp(nz(.02),3000,9000)*ex(.02,.004),0,.4),(wax(.15,420,.03),0,.4))
@snd('softhit',.45,-12.5,3)
def _(d): return mix(d,(sweep(.2,190*R.uniform(.9,1.1),58,.035)*ex(.2,.06),0,1.),(lp(nz(.12),1100)*ex(.12,.026),0,.9),(bp(nz(.2),1800,5500)*ex(.2,.035,.012)*(.6+.4*np.sign(np.sin(2*np.pi*95*T(.2)))),.012,.16),(drip(R.uniform(300,460),.12),.03,.4))
@snd('crack',.55,-11)
def _(d): return mix(d,(smp(P+'Claves1_Hit_v3*.wav',.62,.1),0,.7),(bp(nz(.05),800,7000)*ex(.05,.008),0,.9),(wax(.3,310,.05),0,.6),(grains(.5,16,lambda:shard(1200,4600,.02),.01,.32,1.7,(.2,.9)),0,.5),(sweep(.12,260,80,.03)*ex(.12,.03),0,.6))
@snd('shatter',1.2,-9.5,3,fade=.2)
def _(d): return mix(d,(bp(nz(.09),500,7500)*ex(.09,.014),0,1.),(sweep(.3,220,52,.045)*ex(.3,.09),0,1.),(wax(.5,170*R.uniform(.9,1.1),.08),0,.8),(grains(1.1,48,lambda:shard(700,5200,.028),0,.62,2.2,(.15,1)),0,.52),(grains(1.1,12,lambda:wax(.12,R.uniform(260,520),.025),.12,.7,1.2,(.3,.8)),0,.4),(smp(P+'LogDrumLo_MedM_v1*.wav',.8,.4),0,.35))
@snd('meltdown',2.2,-13,fade=.7)
def _(d): t=T(d); return mix(d,(lp(nz(d),900)*ex(d,.7,.25)*(1+.5*np.sin(2*np.pi*7*t)),0,.7),(hp(nz(d),3500)*ex(d,.8,.3)*np.minimum(4,nz(d)**2)*.4,0,.10),(grains(d,30,lambda:drip(R.uniform(180,620),R.uniform(.08,.22)),.05,1.5,1.1,(.3,1)),0,.5),(sweep(1.4,150,40,.5)*ex(1.4,.5,.1),0,.6))
@snd('sizzle',2.0,-21,fade=.6)
def _(d): return mix(d,(hp(nz(d),3000)*np.clip(nz(d)**2,0,6)*.3*ex(d,1.2,.15),0,.4),(grains(d,60,lambda:hp(nz(.012),2500)*ex(.012,.003),0,1.8,1,(.2,1)),0,.4))
@snd('splat',.4,-15)
def _(d): return mix(d,(lp(nz(.2),1400)*ex(.2,.035),0,.9),(sweep(.15,300,90,.04)*ex(.15,.04),0,.7),(grains(.35,7,lambda:drip(R.uniform(400,900),.07),.02,.2,1,(.3,.7)),0,.4))
@snd('rise',1.7,-13,fade=.3)
def _(d): t=T(d); return mix(d,(grains(d,34,lambda:drip(R.uniform(110,420),R.uniform(.1,.24)),0,1.1,1,(.4,1)),0,.7),(lp(nz(d),700)*np.sin(np.pi*np.minimum(1,t/1.5))**2,0,.7),(sweep(1.4,52,118,.7)*np.sin(np.pi*np.minimum(1,T(1.4)/1.4)),0,.7),(bp(nz(d),900,3000)*np.exp(-((t-1.15)/.12)**2),0,.4))
@snd('notice',.9,-14,fade=.2)
def _(d): return mix(d,(smp(P+'Guiro-Hit_v1*.wav',.42,.4),0,.45),(wax(.2,520,.03),.0,.4),(wax(.2,390,.03),.09,.4),(smp(P+'LogDrumLo_MedM_v1*.wav',.55,.6),.16,.6),(modes(.7,np.array([233,247,466,698]),.22),.16,.22))
@snd('wind',.75,-14,2,fade=.1)
def _(d): t=T(d); return mix(d,(grains(d,10,lambda:bp(nz(.02),700,3000)*ex(.02,.005),0,.5,1,(.3,.8)),0,.5),(bp(nz(d),160,700)*(t/d)**2*np.exp(-np.maximum(0,t-.6)/.03),0,.9),(sweep(d,70,160,.5)*(t/d)**2,0,.4))
@snd('swing',.45,-13,2,fade=.08)
def _(d): t=T(d); e=np.exp(-((t-.14)/.06)**2); n=nz(d); return mix(d,(bp(n,250,1100)*e,0,1.),(bp(n,1100,3600)*np.exp(-((t-.16)/.04)**2),0,.6),(bp(nz(d),80,220)*e,0,.8))
@snd('throw',.6,-13,fade=.1)
def _(d): t=T(d); return mix(d,(bp(nz(d),300,1600)*np.exp(-((t-.12)/.05)**2),0,1.),(bp(nz(d),900,3600)*(.5+.5*np.sin(2*np.pi*13*t))**2*np.exp(-t/.22),.05,.5),(wax(.2,300,.04),0,.4))
@snd('snuffout',1.2,-18,fade=.3)
def _(d): t=T(d); return mix(d,(hp(nz(d),2600)*ex(d,.12,.006),0,.7),(lp(nz(.2),500)*ex(.2,.04,.01),0,.8),(plate(.4,900,.05,6),0,.14),(bp(nz(d),2500,6500)*ex(d,.35,.12)*.4,.05,.3))
@snd('land',.5,-12)
def _(d): return mix(d,(sweep(.3,130,40,.05)*ex(.3,.09),0,1.1),(lp(nz(.15),900)*ex(.15,.03),0,.8),(wax(.2,170,.04),0,.6),(smp(P+'BDrumNewhit_v4*.wav',1.3,.4),0,.5))
@snd('screech',.8,-14,fade=.15)
def _(d): t=T(d); f=900+1500*np.exp(-((t-.2)/.16)**2)+60*np.sin(2*np.pi*31*t); y=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+np.sin(2*np.pi*np.cumsum(f*1.503)/SR)*.4; return mix(d,(bp(y,900,5200)*np.minimum(1,t/.03)*np.exp(-np.maximum(0,t-.25)/.15),0,.35),(hp(nz(d),3000)*ex(d,.2,.04),0,.3),(grains(d,12,lambda:shard(1800,4200,.02),0,.5,1,(.3,.8)),0,.3))
@snd('spit',.4,-13)
def _(d): return mix(d,(sweep(.2,520,140,.05)*ex(.2,.05,.004),0,.8),(bp(nz(.2),600,3800)*ex(.2,.04,.006),0,.7),(drip(420,.12),.02,.5))
@snd('skit',.12,-19)
def _(d): return mix(d,(smp(P+'Claves1_Hit_v1*.wav',1.5,.05),0,.6),(wax(.08,800,.012),0,.4))
@snd('sexton',2.0,-12,fade=.5)
def _(d): t=T(d); f=58+9*np.sin(2*np.pi*.7*t); y=np.tanh(2.5*np.sin(2*np.pi*np.cumsum(f)/SR)+1.2*np.sin(2*np.pi*np.cumsum(f*2.02)/SR)); return mix(d,(lp(y,900)*np.sin(np.pi*np.minimum(1,t/1.9))*(1+.4*np.sin(2*np.pi*17*t)),0,.7),(smp(P+'Guiro-Slow_v1*.wav',.35,1.6),.1,.4),(grains(d,16,lambda:wax(.14,R.uniform(180,420),.03),0,1.5,1,(.2,.7)),0,.4))
@snd('toll',3.6,-8,fade=1.2)
def _(d): f=98; return mix(d,(modes(d,f*np.array([.5,1,1.19,1.5,2,2.5,2.67,3,4,5.4,6.8]),1.3,[.7,1,.8,.55,.8,.35,.3,.3,.3,.2,.15]),0,.42),(smp(ID+'Tubular Bells 1/**/*.wav',.35,3),0,.3),(sweep(1.0,95,26,.1)*ex(1.0,.3),0,1.3),(bp(nz(.1),500,5000)*ex(.1,.015),0,.6),(lp(nz(1.2),300)*ex(1.2,.35,.02),0,.8))
@snd('bell_big',2.4,-12,fade=.8)
def _(d): f=147; return mix(d,(modes(d,f*np.array([.5,1,1.19,1.5,2,2.5,3,4,5.4,6.8]),.9,[.5,1,.8,.55,.8,.4,.35,.35,.25,.2]),0,.5),(smp(P+'Anvil_Hit1_v3*.wav',.6,1),0,.35),(bp(nz(.05),1500,7000)*ex(.05,.008),0,.4))
@snd('step_big',.7,-11)
def _(d): return mix(d,(sweep(.5,90,30,.06)*ex(.5,.14),0,1.2),(lp(nz(.2),600)*ex(.2,.05),0,.8),(wax(.3,120,.06),0,.5),(smp(MB+'Bass Drum 1/*_v5_*.wav',1.1,.5),0,.6))
# ---------- you
@snd('hurt',.6,-12)
def _(d): return mix(d,(sweep(.3,150,44,.04)*ex(.3,.09),0,1.1),(lp(nz(.2),1600)*ex(.2,.035),0,.8),(modes(.5,np.array([311,330,466]),.12),0,.25),(plate(.3,420,.05,8),.0,.3))
@snd('dash',.5,-15,fade=.1)
def _(d): t=T(d); n=nz(d); return mix(d,(bp(n,220,1500)*np.exp(-((t-.09)/.07)**2),0,1.),(bp(n,1500,5000)*np.exp(-((t-.07)/.05)**2),0,.35),(sweep(.15,120,60,.04)*ex(.15,.04),0,.5))
@snd('lit',1.1,-21,fade=.4)
def _(d): t=T(d); y=sum(a*np.sin(2*np.pi*f*t) for f,a in((440,1),(659.3,.7),(880,.5),(1318.5,.25))); return mix(d,(y*np.minimum(1,t/.12)*np.exp(-t/.38),0,.4),(bp(nz(d),2000,7000)*np.minimum(1,t/.1)*np.exp(-t/.25),0,.06))
@snd('killtick',.3,-17)
def _(d): return mix(d,(modes(.28,np.array([1760,2637,3520,5274]),.07,[1,.6,.4,.2]),0,.5),(modes(.28,np.array([2349,3520]),.07),.045,.35),(bp(nz(.02),3000,9000)*ex(.02,.003),0,.3))
@snd('use',.4,-18)
def _(d): return mix(d,(smp(P+'Claves1_Hit_v1*.wav',.45,.14),0,.6),(modes(.35,np.array([587,880,1175]),.09),.02,.25))
@snd('hood',.45,-16)
def _(d): return mix(d,(lp(nz(.16),2200)*ex(.16,.03,.01),0,.6),(smp(P+'BrakeDrum1_Hammer_v1*.wav',1.25,.14),.06,.45),(plate(.3,640,.06,7),.06,.22))
def step(kind):
    def f(d):
        j=R.uniform(.9,1.1); heel=(sweep(.12,115*j,55,.03)*ex(.12,.03),0,.8); scuff=.055*R.uniform(.8,1.2)
        if kind=='stone': return mix(d,heel,(bp(nz(.05),700,4500)*ex(.05,.009),0,.6),(bp(nz(.09),1500,5500)*ex(.09,.02,.01),scuff,.16),(smp(P+'Claves1_Hit_v1*.wav',.36*j,.06),0,.2))
        if kind=='wood': return mix(d,heel,(smp(P+'LogDrumLo_MedM_v1*.wav',1.05*j,.16),0,.7),(bp(nz(.05),500,3000)*ex(.05,.01),0,.4),(bp(nz(.06),900,3000)*ex(.06,.02,.01),scuff,.12))
        if kind=='metal': return mix(d,heel,(plate(.3,210*j,.06,10),0,.4),(bp(nz(.04),900,5000)*ex(.04,.008),0,.4),(smp(P+'BrakeDrum1_Hammer_v1*.wav',.55*j,.12),0,.25))
        if kind=='cloth': return mix(d,(sweep(.12,100*j,48,.03)*ex(.12,.035),0,1.),(lp(nz(.1),900)*ex(.1,.022,.004),0,.7),(lp(nz(.1),1800)*ex(.1,.03,.02),scuff,.12))
        if kind=='water': return mix(d,(bp(nz(.3),350,2600)*ex(.3,.06,.012),0,.7),(grains(.35,7,lambda:drip(R.uniform(350,1100),R.uniform(.05,.12)),.02,.2,1,(.3,.8)),0,.45),(sweep(.12,130,60,.03)*ex(.12,.035),0,.6),(bp(nz(.25),900,4200)*ex(.25,.06,.03),.12,.18))
        if kind=='grass': return mix(d,(sweep(.12,85*j,45,.03)*ex(.12,.03),0,.7),(bp(nz(.22),1800,7500)*ex(.22,.05,.02)*(.5+.5*np.abs(nz(.22))),0,.35),(grains(.22,9,lambda:bp(nz(.01),2500,8000)*ex(.01,.003),0,.15,1,(.2,.7)),0,.4))
        if kind=='wax': return mix(d,(wax(.16,260*j,.03),0,.7),(sweep(.1,120,60,.03)*ex(.1,.03),0,.6),(bp(nz(.04),700,3500)*ex(.04,.008),0,.4),(bp(nz(.05),1500,4500)*ex(.05,.012),.05,.12))
    return f
for k in('stone','wood','metal','water','grass','wax'): snd('step_'+k,.42,-16,4,fade=.08)(step(k))
snd('step_cloth',.32,-18,4,fade=.08)(step('cloth'))
# ---------- places
@snd('lift',5.0,-15,fade=1.5)
def _(d): t=T(d); return mix(d,(smp(P+'BrakeDrum1_Hammer_v3*.wav',.5,.8),0,.6),(sweep(.5,110,40,.08)*ex(.5,.15),0,.9),(grains(d,42,lambda:mix(.2,(plate(.18,R.uniform(420,700),.03,6),0,.8)).mean(1),.3,4.4,1,(.3,.8)),0,.4),(lp(nz(d),240)*np.minimum(1,t/.8),0,1.),((np.sin(2*np.pi*np.cumsum(70+22*np.minimum(1,t/2.5))/SR)+.5*np.sin(2*np.pi*np.cumsum(141+44*np.minimum(1,t/2.5))/SR))*np.minimum(1,t/1.2)*(1+.3*np.sin(2*np.pi*9*t)),.2,.22))
@snd('ladder',2.4,-17,fade=.5)
def _(d): return mix(d,*[(mix(.4,(plate(.38,R.uniform(230,300),.09,9),0,.6),(bp(nz(.05),700,3500)*ex(.05,.01),0,.5),(sweep(.1,110,55,.03)*ex(.1,.03),0,.7)),i*.4+R.uniform(-.03,.03),1-.1*i,R.uniform(-.3,.3)) for i in range(5)])
@snd('chain',1.4,-14,fade=.3)
def _(d): return mix(d,(grains(d,26,lambda:plate(.16,R.uniform(500,1300),.03,6),0,1.1,1,(.3,1)),0,.6),(smp(P+'BrakeDrum1_Hammer_v3*.wav',.7,.3),0,.5))
@snd('applause',5.0,-19,fade=1.8)
def _(d): t=T(d); return mix(d,(grains(d,260,lambda:mix(.09,(lp(bp(nz(.05),350,2100)*ex(.05,.012),2200),0,.8),(wax(.06,R.uniform(240,460),.012),0,.5)).mean(1),.1,4.6,1,(.2,1),.9),0,.5))
@snd('stand',2.6,-13,fade=.6)
def _(d): return mix(d,(grains(d,70,lambda:wax(.16,R.uniform(150,420),.03),0,1.6,1.3,(.2,1),.95),0,.55),(grains(d,16,lambda:smp(P+'Guiro-Hit_v1*.wav',R.uniform(.35,.6),.3).mean(1),0,1.5,1,(.2,.6),.9),0,.4),(lp(nz(d),400)*np.sin(np.pi*np.minimum(1,T(d)/2.2)),0,.5),(sweep(.6,80,34,.08)*ex(.6,.2),1.0,.9))
@snd('curtain',2.8,-16,fade=.8)
def _(d): t=T(d); return mix(d,(lp(nz(d),1400)*np.sin(np.pi*np.minimum(1,t/2.6))**.7*(1+.4*np.sin(2*np.pi*5*t)),0,.6),(grains(d,18,lambda:plate(.12,R.uniform(1100,2000),.02,5),.1,2.2,1,(.2,.6)),0,.35),(bp(nz(d),120,420)*np.sin(np.pi*np.minimum(1,t/2.6)),0,.6))
@snd('winddown',3.2,-14,fade=.8)
def _(d): t=T(d); f=440*np.exp(-t/1.5); y=np.sin(2*np.pi*np.cumsum(f)/SR)*.5+np.sin(2*np.pi*np.cumsum(f*2.76)/SR)*.25; am=.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(9*np.exp(-t/1.6)+.6)/SR)); return mix(d,(y*lp(am,60)*np.exp(-t/1.4),0,.6),(grains(d,24,lambda:shard(1500,3200,.03),0,2.4,.7,(.2,.6)),0,.35),(smp(P+'BrakeDrum1_Hammer_v2*.wav',.6,.4),2.5,.6),(sweep(.4,90,40,.06)*ex(.4,.12),2.5,.8))
@snd('passby',2.6,-20,fade=.8)
def _(d): t=T(d); return mix(d,(lp(nz(d),500)*np.exp(-((t-1.1)/.45)**2),0,.9),(np.sin(2*np.pi*(73.4)*t)*np.exp(-((t-1.1)/.5)**2),0,.35),(grains(d,14,lambda:bp(nz(.05),1500,6000)*ex(.05,.014,.008),.5,1.2,1,(.2,.6)),0,.25))
@snd('starout',2.2,-13,fade=.8)
def _(d): t=T(d); y=sum(a*np.sin(2*np.pi*np.cumsum(f*(1-.28*np.minimum(1,t/1.2)**1.5))/SR) for f,a in((1175,1),(1760,.6),(2349,.35))); return mix(d,(y*np.exp(-t/.7),0,.3),(lp(nz(.4),700)*ex(.4,.08,.01),.0,.8),(sweep(1.0,120,34,.2)*ex(1.0,.3),.02,.9),(hp(nz(1.2),3000)*ex(1.2,.3,.03),.05,.12))
@snd('collapse',4.6,-10,fade=1.6)
def _(d): return mix(d,(grains(d,130,lambda:shard(500,4200,.04),0,3.0,1.2,(.1,1),.9),0,.5),(grains(d,50,lambda:wax(.3,R.uniform(90,320),.07),0,3.0,1.1,(.3,1),.8),0,.6),(sweep(2.,110,24,.3)*ex(2.,.7),0,1.2),(lp(nz(d),360)*ex(d,1.4,.05),0,1.1),(smp(P+'Anvil_Hit1_v3*.wav',.4,2.4),.6,.4),(grains(d,22,lambda:plate(.5,R.uniform(160,500),.12,9),.2,3.2,1,(.2,.8)),0,.4))
@snd('bigslam',1.6,-8.5,fade=.5)
def _(d): return mix(d,(sweep(1.2,120,26,.08)*ex(1.2,.32),0,1.3),(smp(MB+'Bass Drum 1/*_v7_*.wav',.8,1.3),0,1.),(bp(nz(.15),300,4500)*ex(.15,.03),0,.8),(plate(1.2,88,.3,14),0,.45),(grains(1.4,24,lambda:shard(700,3500,.03),.03,.8,1.6,(.2,.9)),0,.35))
@snd('groan',2.6,-13,fade=.8)
def _(d): t=T(d); f=74*2**(.35*np.sin(np.pi*np.minimum(1,t/2.4))); s=2*((np.cumsum(f)/SR)%1)-1; y=bp(s,300,520)+.7*bp(s,780,1100)+.5*lp(s,220); return mix(d,(y*np.sin(np.pi*np.minimum(1,t/2.5))**.6*(1+.18*np.sin(2*np.pi*5.2*t)),0,.9),(smp(P+'Guiro-Slow_v1*.wav',.3,2),.0,.25),(lp(nz(d),700)*np.sin(np.pi*np.minimum(1,t/2.5)),0,.25))
@snd('doorbig',2.4,-12,fade=.7)
def _(d): t=T(d); return mix(d,(smp(P+'BrakeDrum1_Hammer_v3*.wav',.45,1),0,.6),(sweep(.6,120,34,.07)*ex(.6,.18),0,1.),(bp(nz(d),160,900)*np.exp(-((t-.9)/.6)**2)*(1+.6*np.sin(2*np.pi*23*t)),.1,.6),(plate(1.6,132,.3,12),0,.35))
@snd('flap',.5,-16,3,fade=.1)
def _(d): return mix(d,(lp(nz(.2),1500)*ex(.2,.03,.008),0,.8),(lp(nz(.2),1300)*ex(.2,.03,.008),.12,.6),(lp(nz(.2),1100)*ex(.2,.03,.008),.25,.4))
def bed(name,L,db,br='64k'):
    def w(fn): LOOPS[name]=(fn,L,db,br); return fn
    return w
def seam(x,L):  # fold the tail over the head
    n=int(L*SR); y=x[:n].copy(); k=min(len(x)-n,n); u=np.linspace(0,1,k)[:,None]; y[:k]=y[:k]*np.sqrt(u)+x[n:n+k]*np.sqrt(1-u); return y
def tone(d,f,a=1): return a*np.sin(2*np.pi*f*T(d)+R.uniform(0,6.28))
@bed('works_bed',19,-27)
def _(d): return mix(d,(lp(nz(d),170)*drift(d,.3,.6,1.),0,1.4,-.2),(lp(nz(d),170)*drift(d,.3,.6,1.),0,1.4,.4),(bp(nz(d),260,900)*drift(d,.5,.1,.5),0,.22),(tone(d,55,.12)*wob(d,.13,.5)+tone(d,82.6,.06)*wob(d,.21,.6),0,1.),*[(drip(R.uniform(420,980),.2),R.uniform(0,d-1),R.uniform(.1,.35),R.uniform(-.9,.9)) for _ in range(26)],*[(plate(1.2,R.uniform(120,210),.3,9),R.uniform(0,d-2),R.uniform(.03,.10),R.uniform(-.9,.9)) for _ in range(6)],*[(smp(P+'Claves1_Hit_v1*.wav',.8 if i%2 else .7,.06),i*.5,.035,.6) for i in range(int(d*2)-1)])
@bed('city',23,-28)
def _(d): return mix(d,(bp(nz(d),110,620)*drift(d,.35,.25,1.),0,1.1,-.5),(bp(nz(d),130,760)*drift(d,.3,.25,1.),0,1.0,.5),(bp(nz(d),900,2300)*drift(d,.4,.0,.35)**2,0,.5),(lp(nz(d),120),0,.9),*[(modes(2.6,R.choice([293.7,440,587.3])*np.array([1,2.0,2.76,4.1]),.8,[1,.3,.3,.1]),R.uniform(0,d-3),R.uniform(.012,.03),R.uniform(-.9,.9)) for _ in range(7)],*[(smp(P+'Guiro-Hit_v1*.wav',.4,.4),R.uniform(0,d-1),R.uniform(.02,.05),R.uniform(-.9,.9)) for _ in range(5)],*[(lp(smp(P+'Claves1_Hit_v1*.wav',.5,.08).mean(1),900),i*1.0,.05,-.5) for i in range(int(d)-1)])
@bed('theatre_bed',21,-29)
def _(d): return mix(d,(lp(nz(d),200)*drift(d,.3,.5,1.),0,1.2),(bp(nz(d),240,700)*drift(d,1.2,.2,.8),0,.35,-.6),(bp(nz(d),300,900)*drift(d,1.4,.2,.8),0,.3,.6),*[(smp(P+'Guiro-Hit_v1*.wav',R.uniform(.28,.5),.5),R.uniform(0,d-1),R.uniform(.04,.12),R.uniform(-.9,.9)) for _ in range(12)],*[(wax(.2,R.uniform(200,420),.03),R.uniform(0,d-1),R.uniform(.05,.14),R.uniform(-.9,.9)) for _ in range(20)])
@bed('ball_bed',21,-27)
def _(d): return mix(d,(lp(nz(d),160)*drift(d,.3,.5,1.),0,1.1),(bp(nz(d),380,1300)*drift(d,.9,.05,.7)**2,0,.40,-.5),(bp(nz(d),420,1500)*drift(d,.8,.05,.7)**2,0,.36,.5),*[(drip(R.uniform(500,1500),R.uniform(.12,.26)),R.uniform(0,d-1),R.uniform(.05,.30),R.uniform(-.9,.9)) for _ in range(40)],(tone(d,73.4,.05)*wob(d,.17,.6),0,1.))
@bed('camera_bed',19,-34)
def _(d): return mix(d,(bp(nz(d),160,900)*drift(d,.35,.2,1.),0,1.,-.3),(lp(nz(d),130),0,.8),*[(lark(R.uniform(.5,1.1)),R.uniform(0,d-2),.012,.2) for _ in range(9)])
def lark(d):
    t=T(d); y=np.zeros(len(t)); p=0
    while p<d-.08:
        n=R.uniform(.03,.075); f=R.uniform(2700,5200); k=int(n*SR); u=np.arange(k)/k; fr=f*(1+R.uniform(-.28,.28)*u+.06*np.sin(2*np.pi*R.uniform(1,3)*u)); i=int(p*SR); s=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.sin(np.pi*u)**1.3; y[i:i+k]+=s[:len(y[i:i+k])]*R.uniform(.4,1); p+=n+R.uniform(.004,.04)
        if R.uniform()<.35:
            for _ in range(R.integers(2,6)):
                if p>=d-.08: break
                i=int(p*SR); y[i:i+k]+=s[:len(y[i:i+k])]*.8; p+=n+.012
    return y
@bed('meadow',27,-25,'80k')
def _(d): return mix(d,(bp(nz(d),200,1100)*drift(d,.3,.25,1.),0,.8,-.6),(bp(nz(d),220,1200)*drift(d,.28,.25,1.),0,.8,.6),(bp(nz(d),2400,7500)*drift(d,.35,.1,.8)**2,0,.30,-.3),(bp(nz(d),2600,8000)*drift(d,.35,.1,.8)**2,0,.28,.4),*[(lark(R.uniform(1.4,3.4)),3+i*4.6+R.uniform(-.8,.8),R.uniform(.05,.13),R.uniform(-.7,.8)) for i in range(5)],*[(np.sin(2*np.pi*4300*T(.5))*(np.sin(2*np.pi*28*T(.5))>0.2)*np.sin(np.pi*T(.5)/.5),R.uniform(0,d-1),R.uniform(.006,.018),R.uniform(-.9,.9)) for _ in range(16)],*[(lp(tone(1.6,190)*np.sin(np.pi*T(1.6)/1.6)**2*wob(1.6,34,.3),900),R.uniform(0,d-2),.03,R.uniform(-.8,.8)) for _ in range(3)])
@bed('shaft',17,-26)
def _(d): return mix(d,(bp(nz(d),90,520)*drift(d,.4,.5,1.),0,1.3),(bp(nz(d),700,2600)*drift(d,.5,.05,.5)**2,0,.5),*[(plate(.3,R.uniform(420,760),.05,7),i*.62+R.uniform(-.02,.02),R.uniform(.08,.16),.5 if i%2 else -.5) for i in range(int(d/.62)-1)],((tone(d,62)+.5*tone(d,124.6))*wob(d,3.2,.3),0,.13),*[(smp(P+'Guiro-Hit_v1*.wav',.3,.6),R.uniform(0,d-1),R.uniform(.05,.12),R.uniform(-.9,.9)) for _ in range(5)])
@bed('sky_bed',19,-27)
def _(d): return mix(d,(bp(nz(d),120,700)*drift(d,.4,.4,1.),0,1.2),(bp(nz(d),1300,4200)*drift(d,.5,.0,.6)**2,0,.35),(lp(nz(d),100),0,1.2),*[(plate(.9,R.uniform(300,620),.2,8),R.uniform(0,d-1.5),R.uniform(.04,.10),R.uniform(-.9,.9)) for _ in range(14)])
def enc(w,f,br,ch=2): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-ac',str(ch),'-b:a',br,f],check=True); os.remove(w)
def level(y,db,peak):
    w=int(.05*SR); m=(hp(y.mean(1),90)**2); r=np.sqrt(np.convolve(m,np.ones(w)/w,'same').max()+1e-12); y=y*(10**(db/20)/r); p=np.abs(y).max(); 
    if p>peak: k=p/peak; y=peak*np.tanh(y/peak*min(1.6,1+.3*(k-1)))/np.tanh(min(1.6,1+.3*(k-1))) if k<2.4 else y/k*1.5; y=np.clip(y,-peak,peak)
    return y
if __name__=='__main__':
    want=sys.argv[1:]; jobs=[]; tot=0
    for n,(fn,d,db,var,peak,fade,br) in S.items():
        if want and n not in want: continue
        for i in range(var):
            R=np.random.default_rng(zlib.crc32(f'{n}{i}'.encode())); y=level(fn(d),db,peak); k=int(fade*SR); y[-k:]*=np.linspace(1,0,k)[:,None]; f=n+(str(i+1) if var>1 else ''); mono=d<.8; y=y.mean(1) if mono else y; sf.write(TMP+f+'.wav',y.astype('f4'),SR); jobs.append((TMP+f+'.wav',O+f+'.mp3',br or ('64k' if d<.8 else '80k'),1 if d<.8 else 2))
    P0=.2; L=json.load(open(O+'../music/.beds.json')) if os.path.exists(O+'../music/.beds.json') else {}
    for n,(fn,Ln,db,br) in LOOPS.items():
        if want and n not in want: continue
        R=np.random.default_rng(zlib.crc32(n.encode())); y=seam(fn(Ln+2.5),Ln); r=np.sqrt((hp(y.mean(1),90)**2).mean()); y=np.clip(y*10**(db/20)/r,-.9,.9); y=np.concatenate([y[-int(P0*SR):],y,y[:int(.3*SR)]]); sf.write(TMP+n+'.wav',y.astype('f4'),SR); jobs.append((TMP+n+'.wav',O+n+'.mp3',br,2)); L[n]=[P0,P0+Ln]
    with ThreadPoolExecutor(3) as p: list(p.map(lambda j:enc(*j),jobs))
    json.dump(L,open(O+'../music/.beds.json','w')); print(len(jobs),'files',sum(os.path.getsize(j[1]) for j in jobs)//1024,'KB')
