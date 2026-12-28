"""A small offline orchestra: plays public-domain recorded notes (VSCO 2 CE, VCSL) from Python note lists."""
import numpy as np, soundfile as sf, os, re, glob, sys
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
SR=44100; A='/tmp/claude-0/s/826179941894/scratchpad/audio_src/'; VS=A+'vsco/'; VC=A+'vcsl/'
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n2m(s): m=re.match(r'([A-G])(#|b)?(-?\d)$',s); return NN[m[1]]+(1 if m[2]=='#' else -1 if m[2]=='b' else 0)+12*(int(m[3])+1)
# name: (glob, kind, gain, pan, octave shift of file names)
LIB={'vln':(VS+'Strings/Violin Section/susVib/*.wav','sus',1,-.35),'vlntrem':(VS+'Strings/Violin Section/Trem/*.wav','sus',1,-.35),'vlnpizz':(VS+'Strings/Violin Section/Pizz/*.wav','hit',1.1,-.3),'vlnspic':(VS+'Strings/Violin Section/Spic/*.wav','hit',1,-.3),
'solo':(VS+'Strings/Solo Violin/Arco Vib/*.wav','sus',1,-.1),'vla':(VS+'Strings/Viola Section/susvib/*.wav','sus',1,.05),'vlaspic':(VS+'Strings/Viola Section/spic/*.wav','hit',1,.05),'vlatrem':(VS+'Strings/Viola Section/trem/*.wav','sus',1,.05),'vlapizz':(VS+'Strings/Viola Section/pizz/*.wav','hit',1,.05),
'vc':(VS+'Strings/Cello Section/susvib/*.wav','sus',1,.32),'vcspic':(VS+'Strings/Cello Section/spic/*.wav','hit',1.1,.3),'vcpizz':(VS+'Strings/Cello Section/pizzT/*.wav','hit',1.1,.3),'vctrem':(VS+'Strings/Cello Section/trem/*.wav','sus',1,.3),
'cb':(VS+'Strings/Solo Contrabass/SusVib/*.wav','sus',1,.4),'cbpizz':(VS+'Strings/Solo Contrabass/Pizz/*.wav','hit',1.2,.35),'cbspic':(VS+'Strings/Solo Contrabass/Spic/*.wav','hit',1.1,.35),'harp':(VS+'Strings/Harp/*.wav','ring',1,-.45),
'piano':(VS+'Keys/Upright Piano/*.wav','piano',1,0),'fl':(VS+'Woodwinds/Flute/susvib/*.wav','sus',.8,-.12),'ob':(VS+'Woodwinds/Oboe/Vib/*.wav','sus',.75,.08),'cl':(VS+'Woodwinds/Clarinet/susLong/*.wav','sus',.8,.12),'bn':(VS+'Woodwinds/Bassoon/vib/*.wav','sus',.8,.2),'bnst':(VS+'Woodwinds/Bassoon/stac/*.wav','hit',.9,.2),'clst':(VS+'Woodwinds/Clarinet/stac/*.wav','hit',.9,.12),
'hn':(VS+'Brass/F Horn/sus/*.wav','sus',.9,-.25),'tpt':(VS+'Brass/Trumpet/sus/*.wav','sus',.7,.25),'tptst':(VS+'Brass/Trumpet/stac/*.wav','hit',.7,.25),'tbn':(VS+'Brass/Tenor Trombone/sus/*.wav','sus',.8,.35),'tbnst':(VS+'Brass/Tenor Trombone/stac/*.wav','hit',.9,.35),'tuba':(VS+'Brass/Tuba/sus/*.wav','sus',.9,.4),'tubast':(VS+'Brass/Tuba/stac/*.wav','hit',1,.4)}
_I=VC+'Idiophones/Struck Idiophones/'; _E=VC+'Aerophones/Edge-blown Aerophones/'; _Z=VC+'Chordophones/Zithers/'
LIB.update({'glock':(_I+'Glockenspiel/**/*.wav','ring',.8,.2),'chime':(_I+'Hand Chimes/**/*.wav','ring',.9,-.1),'tub':(_I+'Tubular Bells 1/**/*.wav','ring',.9,.1),'xylo':(_I+'Xylophone/**/*.wav','ring',.7,-.2),'marim':(_I+'Marimba/**/*.wav','ring',.9,.15),
'glass':(VC+'Idiophones/Friction Idiophones/Wine Glasses/**/*.wav','sus',.8,.0),'organ':(_E+'Pipe Organ/Loud/*.wav','sus',.9,0),'organq':(_E+'Pipe Organ/Quiet/*.wav','sus',.9,0),'pedal':(_E+'Pipe Organ/Loud Pedal/*.wav','sus',1,0),'psalt':(_Z+'Psaltery, Bowed and Plucked/**/*[Bb]ow*/**/*.wav','sus',.8,-.15),'hpsi':(_Z+'Harpsichord, French/**/*.wav','ring',.7,-.2)})
_L={};_C={}
def f0(x):
    """pitch of a sample by autocorrelation of its loudest steady part"""
    x=x.mean(1) if x.ndim>1 else x; e=int(np.argmax(np.convolve(np.abs(x),np.ones(400)/400,'same'))); y=x[e+1500:e+1500+8192]; 
    if len(y)<4096: y=x[e:e+8192]
    y=y-y.mean(); y=y*np.hanning(len(y)); F=np.fft.rfft(y,65536); ac=np.fft.irfft(np.abs(F)**2)[:3000]; ac/=ac[0]+1e-9; lo=9; d=np.where(np.diff(ac[:400])>0)[0]; s=max(lo,int(d[0]) if len(d) else lo); k=s+int(np.argmax(ac[s:2400])); pk=[i for i in range(s+1,2399) if ac[i]>ac[i-1] and ac[i]>=ac[i+1] and ac[i]>.86*ac[k]]; k=pk[0] if pk else k; a,b,c=ac[k-1:k+2]; k=k+.5*(a-c)/(a-2*b+c+1e-12); return SR/k
def load(name):
    if name in _L: return _L[name]
    g,kind,gain,pan=LIB[name]; R={}
    for f in sorted(glob.glob(g,recursive=True)):
        b=os.path.basename(f)
        if kind=='piano': m=re.search(r'dyn(\d)_rr1_(\d+)',b); 
        else: m=re.search(r'(?:^|_|-)([A-G]#?)(-?\d)(?=[_.\-]|$)',b)
        if not m: continue
        if kind=='piano': v=int(m[1]); note=21+(int(m[2])-1)*3 if False else None; key=('p',int(m[2]))
        else: note=n2m(m[1]+m[2]); vm=re.search(r'_v(\d)',b); v=int(vm[1]) if vm else 2 if '_mf' in b else 3 if '_f' in b else 1
        R.setdefault(note if kind!='piano' else key,{}).setdefault(v,[]).append(f)
    _L[name]=(R,kind,gain,pan); return _L[name]
def wav(f):
    if f in _C: return _C[f]
    x,sr=sf.read(f,dtype='float32',always_2d=True); 
    if x.shape[1]==1: x=np.repeat(x,2,1)
    x=x[:,:2]
    if sr!=SR: x=resample_poly(x,SR,sr,axis=0).astype('f4')
    e=np.abs(x).max(1); th=e.max()*.02; i=int(np.argmax(e>th)); x=x[max(0,i-60):]; _C[f]=x; return x
_P={}
def tuned(name):
    """measure where each sample really sits, once"""
    if name in _P: return _P[name]
    R,kind,gain,pan=load(name); T=[]
    for note,vs in R.items():
        f=vs[sorted(vs)[len(vs)//2]][0]; x=wav(f); p=69+12*np.log2(f0(x)/440)
        if note is not None and not isinstance(note,tuple):
            d=p-note; k=12*round(d/12); fr=d-k; p=note+k+(fr if abs(fr)<.6 else 0)
        T.append((p,vs))
    if not isinstance(next(iter(R)),tuple):
        ks=[12*round((p-n)/12) for (p,_),n in zip(T,R)]; k=int(np.median(ks)); T=[(n+k+fx(p-n-12*round((p-n)/12)),vs) for (p,vs),n in zip(T,R)]
    else:  # piano files are numbered: fit a straight line through what we hear
        ids=np.array([k[1] for k in R]); ps=np.array([t[0] for t in T]); best=None
        for st in(1,2,3,4,12/5):
            for o in range(10,40): r=np.median(np.abs(((ps-(o+st*ids))+6)%12-6)); best=min(best,(r,abs(np.median(ps-(o+st*ids))),st,o)) if best else (r,1e9,st,o)
        _,_,st,o=best; T=[(o+st*i,vs) for i,(_,vs) in zip(ids,T)]
    _P[name]=T; return T
fx=lambda d:d if abs(d)<.26 else 0.
rs=np.random.default_rng(7); _N={}
def note(name,m,dur,vel):
    """one played note as stereo audio"""
    R,kind,gain,pan=load(name); T=tuned(name); p,vs=min(T,key=lambda q:abs(q[0]-m)); ks=sorted(vs); L=vs[ks[min(len(ks)-1,int(vel*len(ks)*.999))]]; f=L[rs.integers(len(L))]; x=wav(f); r=2**((m-p)/12); key=(f,round(r,4))
    if key not in _N: idx=np.arange(0,len(x)-1,r); i=idx.astype(int); fr=(idx-i)[:,None].astype('f4'); y=x[i]*(1-fr)+x[i+1]*fr; pk=np.abs(y).max()+1e-6; _N[key]=(y/pk).astype('f4')
    y=_N[key]; n=int(dur*SR)
    if kind=='sus':
        rel=int(.22*SR)
        if n+rel>len(y)-2000:  # loop the steady middle with long crossfades
            a,b=int(len(y)*.30),int(len(y)*.78); xf=min(int(.35*SR),(b-a)//2); z=y[:b].copy()
            w=np.linspace(0,1,xf)[:,None].astype('f4'); cw,sw=np.cos(w*np.pi/2),np.sin(w*np.pi/2)
            while len(z)<n+rel: s=y[a:b]; z=np.concatenate([z[:-xf],z[-xf:]*cw+s[:xf]*sw,s[xf:]])
            y=z
        y=y[:n+rel].copy(); y[-rel:]*=np.linspace(1,0,rel)[:,None]**1.5; at=int((.03+.10*(1-vel))*SR); y[:at]*=np.linspace(0,1,at)[:,None]
    elif kind=='ring' or kind=='piano': rel=int(.5*SR); y=y[:n+rel].copy() if n+rel<len(y) else y.copy(); k=min(rel,len(y)); y[-k:]*=np.linspace(1,0,k)[:,None]**1.4
    g=gain*(.12+.88*vel**1.5); l,rr=np.cos((pan+1)*np.pi/4)*1.2,np.sin((pan+1)*np.pi/4)*1.2; m_=y.mean(1,keepdims=True); y=y*.55+m_*.45; return np.stack([y[:,0]*l,y[:,1]*rr],1)*g
def shot(path,gain=1,pan=0,rate=1.,cut=None):
    f=sorted(glob.glob(path)); x=wav(f[rs.integers(len(f))]); x=x/(np.abs(x).max()+1e-6)
    if rate!=1: i=np.arange(0,len(x)-1,rate); x=x[i.astype(int)]
    if cut: n=int(cut*SR); x=x[:n].copy(); k=min(len(x),int(.08*SR)); x[-k:]*=np.linspace(1,0,k)[:,None]
    return x*gain*np.array([min(1,1-pan),min(1,1+pan)],'f4')
def hall(T=2.4,bright=5200,seed=1,pre=.018):
    r=np.random.default_rng(seed); n=int(T*1.25*SR); t=np.arange(n)/SR; h=r.standard_normal((n,2))*np.exp(-6.9*t/T)[:,None]; sos=butter(1,bright,'low',fs=SR,output='sos'); h=sosfilt(sos,h,axis=0); lo=butter(2,140,'high',fs=SR,output='sos'); h=sosfilt(lo,h,axis=0)
    dk=np.exp(-3.5*t/T)[:,None]; h2=sosfilt(butter(1,1700,'low',fs=SR,output='sos'),h,axis=0); h=h*dk+h2*(1-dk); h[:int(.03*SR)]*=np.linspace(0,1,int(.03*SR))[:,None]; h/=np.sqrt((h**2).sum(0)); z=np.zeros((int(pre*SR),2)); 
    for d,g in((.011,.35),(.017,.3),(.023,.25),(.031,.22)): k=int(d*SR); h[k]+=g*.4
    return np.concatenate([z,h]).astype('f4')
class Song:
    def __init__(s,bpm,beats,tail=5.): s.b=60/bpm; s.L=beats*s.b; s.n=int(round(s.L*SR)); s.tail=int(tail*SR); s.t={}
    def track(s,k): 
        if k not in s.t: s.t[k]=np.zeros((s.n+s.tail*2,2),'f4')
        return s.t[k]
    def put(s,k,at,x):
        T=s.track(k); i=int(at*s.b*SR); 
        if i<0: x=x[-i:]; i=0
        m=min(len(x),len(T)-i); 
        if m>0: T[i:i+m]+=x[:m]
    def play(s,k,inst,at,m,dur,vel=.6,hum=.012):
        if isinstance(m,str): m=n2m(m)
        s.put(k,at+rs.normal()*hum/s.b*.5,note(inst,m,dur*s.b,float(np.clip(vel+rs.normal()*.035,.05,1))))
    def line(s,k,inst,at,notes,vel=.6,leg=1.03,tr=0):
        for (m,d) in notes:
            if m is not None: s.play(k,inst,at,(n2m(m) if isinstance(m,str) else m)+tr,d*leg,vel)
            at+=d
        return at
    def out(s,k,h,wet=.3,gain=1.,hp=None,lp=None,once=False):
        x=s.track(k).astype('f8'); 
        if lp: x=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),x,axis=0)
        if hp: x=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),x,axis=0)
        w=np.stack([fftconvolve(x[:,i],h[:,i])[:len(x)] for i in(0,1)],1); y=(x*(1-wet*.45)+w*wet)*gain
        if once: return y
        # fold the ringing tail back over the start so the loop has no seam
        z=y[:s.n].copy(); t=y[s.n:]; 
        while len(t): m=min(len(t),s.n); z[:m]+=t[:m]; t=t[m:]
        return z
