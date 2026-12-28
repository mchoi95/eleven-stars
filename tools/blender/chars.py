"""The cast, sculpted as distance fields (soft, waxy, hand-modelled) then meshed and weighted to simple skeletons.
Coordinates here are y-up, facing +z, metres."""
from lib import *
from skimage.measure import marching_cubes
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.asarray(a,'f4'); b=np.asarray(b,'f4'); ba=b-a; pa=P-a; h=np.clip((pa@ba)/(ba@ba+1e-9),0,1); return np.linalg.norm(pa-h[:,None]*ba,axis=1)-(ra+(rb-ra)*h)
def ell(P,c,r):
    r=np.asarray(r,'f4'); q=(P-np.asarray(c,'f4')); k0=np.linalg.norm(q/r,axis=1); k1=np.linalg.norm(q/(r*r),axis=1); return np.where(k1>1e-6,k0*(k0-1)/(k1+1e-9),-r.min())
def rbox(P,c,h,r,R=None):
    q=P-np.asarray(c,'f4'); q=q if R is None else q@np.asarray(R,'f4'); q=np.abs(q)-(np.asarray(h,'f4')-r); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def torus(P,c,R,r,ax=1,sq=(1,1)):
    q=P-np.asarray(c,'f4'); o=[i for i in range(3) if i!=ax]; k=np.hypot(q[:,o[0]]/sq[0],q[:,o[1]]/sq[1])-R; return np.hypot(k,q[:,ax])-r
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def sub(a,b,k): h=np.clip(.5-.5*(b+a)/k,0,1); return a+(-b-a)*h+k*h*(1-h)
def noise(P,f,seed=0):
    r=rng(seed); o=np.zeros(len(P),'f4')
    for i in range(5): k=r.normal(size=3)*f; o+=np.sin(P@k.astype('f4')+r.random()*6)
    return o/5
def mesh(fn,lo,hi,h,tris=6000,smooth=2):
    lo=np.array(lo,'f4');hi=np.array(hi,'f4'); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; D=np.empty(n,'f4')
    for i in range(0,n[0],16):
        g=np.stack(np.meshgrid(ax[0][i:i+16],ax[1],ax[2],indexing='ij'),-1).reshape(-1,3).astype('f4'); D[i:i+16]=fn(g).reshape(-1,n[1],n[2])
    v,f,_,_=marching_cubes(D,0); v=v*h+lo
    me=bpy.data.meshes.new('m'); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o)
    m=o.modifiers.new('s','SMOOTH'); m.iterations=smooth; m.factor=.5; m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(f)); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); q=e.to_mesh()
    V_=np.array([x.co[:] for x in q.vertices],'f4'); F=np.array([p.vertices[:] for p in q.polygons]); e.to_mesh_clear(); bpy.data.objects.remove(o); 
    c=np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]); N=np.zeros_like(V_); [np.add.at(N,F[:,i],c) for i in range(3)]
    # normals from the field itself: smooth even after decimation
    e_=.006; G=np.stack([fn(V_+np.eye(3,dtype='f4')[i]*e_)-fn(V_-np.eye(3,dtype='f4')[i]*e_) for i in range(3)],1); gl=np.linalg.norm(G,axis=1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; G=G/(gl+1e-9); s=np.sign((G*N).sum(1).mean()); G*=s; bad=(G*N).sum(1)<.2; G[bad]=N[bad]
    return V_,F,G
class Pack:
    """collects meshes, merges those sharing a name and material, writes one compact file"""
    def __init__(s): s.head={}; s.blob=bytearray(); s.q={}
    def put(s,a):
        while len(s.blob)%4: s.blob.append(0)
        o=len(s.blob); s.blob.extend(a.tobytes()); return [o,int(a.size)]
    def add(s,name,V_,F,N,mat='blackwax',uv=None,skin=None,part=None):
        V_=np.asarray(V_,'f4'); uv=np.stack([V_[:,0]+V_[:,2],V_[:,1]],1) if uv is None else uv; s.q.setdefault((name,mat),[]).append((V_,np.asarray(F),np.asarray(N,'f4'),np.asarray(uv,'f4'),skin,part))
    def skel(s,name,bones): s.head.setdefault('_skel',{})[name]=bones
    def save(s,fn):
        for (name,mat),L in s.q.items():
            V_=np.concatenate([l[0] for l in L]); o=np.cumsum([0]+[len(l[0]) for l in L]); F=np.concatenate([l[1]+k for l,k in zip(L,o)]); N=np.concatenate([l[2] for l in L]); uv=np.concatenate([l[3] for l in L]); assert len(V_)<65536
            lo=V_.min(0);ext=np.maximum(V_.max(0)-lo,1e-5); q=np.concatenate([np.round((V_-lo)/ext*65535),np.zeros((len(V_),1))],1).astype('u2'); n=np.concatenate([np.round(np.clip(N,-1,1)*127),np.zeros((len(N),1))],1).astype('i1')
            r=dict(mat=mat,lo=lo.tolist(),ext=ext.tolist(),n=len(V_),pos=s.put(q),nrm=s.put(n),uv=s.put(uv.astype('f2')),idx=s.put(F.ravel().astype('u2')),i32=False)
            if L[0][4] is not None:
                skin=np.concatenate([l[4] for l in L]); w=np.sort(skin,1)[:,::-1][:,:4]; i=np.argsort(-skin,1)[:,:4]; w=w/w.sum(1,keepdims=True); k=np.round(w*255).astype(int); k[:,0]+=255-k.sum(1); r['si']=s.put(i.astype('u1')); r['sw']=s.put(k.astype('u1'))
            if L[0][5] is not None: r['part']=s.put(np.concatenate([l[5] for l in L]).astype('u1'))
            s.head.setdefault(name,[]).append(r); print(name,mat,len(F),'tris')
        j=json.dumps(s.head,separators=(',',':')).encode(); j+=b' '*((4-len(j)%4)%4); raw=struct.pack('<II',0x4B4F4F52,len(j))+j+bytes(s.blob); open(ROOT+'/public/assets/'+fn,'wb').write(gzip.compress(raw,9)); print(fn,os.path.getsize(ROOT+'/public/assets/'+fn)//1024,'KB')
def weights(V_,segs,p=.05):
    """segs: list of (a,b,r) per bone"""
    d=np.stack([np.maximum(cap(V_,a,b,r),0) if b is not None else np.full(len(V_),9.) for a,b,r in segs],1); m=d.min(1,keepdims=True); w=np.exp(-((d-m)/p)**1.0); w[w<.03]=0; return w
def frompart(p):
    """lib Part (z-up) -> triangles, y-up"""
    v=p.v[:,[0,2,1]]*[1,1,-1]; F=[]; 
    for f in p.f: F+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
    F=np.array(F); c=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); N=np.zeros_like(v); [np.add.at(N,F[:,i],c) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; return v,F,N
def fpart(p):
    v=p.v; F=[]
    for f in p.f: F+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
    F=np.array(F); c=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); N=np.zeros_like(v); [np.add.at(N,F[:,i],c) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; return v,F,N
# ---------------------------------------------------------------- the Snuffer
A=math.radians(20)
def biped(hip=1.06,chest=1.50,neck=1.72,sh=.215,ua=.40,fa=.40,th=.50,sn=.50,hw=.095,arm=A):
    J={'hips':(0,hip,0),'spine':(0,hip+.12,0),'chest':(0,chest-.12,0),'neck':(0,neck,0),'head':(0,neck+.07,.01)}
    for s,k in((1,'L'),(-1,'R')):
        d=np.array([s*math.sin(arm),-math.cos(arm),0]); a=np.array([s*sh,chest+.10,0]); J['ua'+k]=tuple(a); J['fa'+k]=tuple(a+d*ua); J['ha'+k]=tuple(a+d*(ua+fa)); J['th'+k]=(s*hw,hip-.02,0); J['sn'+k]=(s*hw,hip-.02-th,.015); J['ft'+k]=(s*hw,hip-.02-th-sn+.0,-.005)
        J['tl'+k]=(s*.07,hip+.06,-.10)
    return J
ORDER=['hips','spine','chest','neck','head','uaL','faL','haL','uaR','faR','haR','thL','snL','ftL','thR','snR','ftR','tlL','tlR']
PARENT=dict(hips=None,spine='hips',chest='spine',neck='chest',head='neck',uaL='chest',faL='uaL',haL='faL',uaR='chest',faR='uaR',haR='faR',thL='hips',snL='thL',ftL='snL',thR='hips',snR='thR',ftR='snR',tlL='hips',tlR='hips')
def skel(J): return [dict(n=b,p=ORDER.index(PARENT[b]) if PARENT[b] else -1,at=[round(float(x),4) for x in J[b]]) for b in ORDER]
def hand(P,w,d,side,s=1.0,curl=.25):
    """long wax fingers"""
    o=np.asarray(w,'f4'); d=np.asarray(d,'f4'); f=np.array([0,0,1],'f4'); r=np.cross(d,f); D=cap(P,o,o+d*.085*s,.036*s,.040*s)
    for i in range(4):
        t=(i-1.5)*.021*s; a=o+d*.085*s+f*t; m=a+(d+f*t*2)*.075*s+r*side*.012*s; e=m+(d*(1-curl)+r*side*curl*1.6)*.075*s; D=sm(D,cap(P,a,m,.0125*s,.010*s),.012); D=sm(D,cap(P,m,e,.0100*s,.0055*s),.008)
    a=o+d*.03*s+f*.03*s; D=sm(D,cap(P,a,a+(d*.7+f*.8)*.07*s,.014*s,.008*s),.014); return D
def segs(J,legs=True):
    G=lambda k:np.array(J[k]); o=[]
    ends=dict(hips=(G('hips')-[0,.04,0],G('spine'),.13),spine=(G('spine'),G('chest'),.12),chest=(G('chest'),G('neck')-[0,.10,0],.16),neck=(G('neck')-[0,.03,0],G('head'),.05),head=(G('head')+[0,.04,0],G('head')+[0,.3,0],.10))
    for k in'LR':
        d=(G('ha'+k)-G('fa'+k)); d/=np.linalg.norm(d); ends['ua'+k]=(G('ua'+k),G('fa'+k),.05); ends['fa'+k]=(G('fa'+k),G('ha'+k),.04); ends['ha'+k]=(G('ha'+k),G('ha'+k)+d*.2,.03)
        ends['th'+k]=(G('th'+k)-[0,.05,0],G('sn'+k),.07); ends['sn'+k]=(G('sn'+k),G('ft'+k),.05); ends['ft'+k]=(G('ft'+k),G('ft'+k)+[0,-.03,.16],.04); ends['tl'+k]=(G('tl'+k)-[0,.08,.02],G('tl'+k)+[0,-.6,-.06],.05)
    return [ends[b] for b in ORDER]
def suit(P,J,tails=True,bulk=1.0,seed=1,drips=14):
    G=lambda k:np.array(J[k],'f4'); hip=J['hips'][1]; ch=J['chest'][1]; nk=J['neck'][1]
    D=ell(P,(0,hip+.02,0),(.135*bulk,.13,.10*bulk)); D=sm(D,cap(P,(0,hip+.06,0),(0,ch-.02,.005),.098*bulk,.125*bulk),.06)
    D=sm(D,ell(P,(0,ch+.06,.01),(.19*bulk,.19,.125*bulk)),.07); D=sm(D,cap(P,(-.17*bulk,ch+.13,-.01),(.17*bulk,ch+.13,-.01),.062*bulk),.06); D=sm(D,cap(P,(0,nk-.10,0),(0,nk+.09,.012),.056,.05),.04)
    D=sm(D,torus(P,(0,nk-.03,.0),.066,.020,1,(1,.95)),.012)                     # stand collar
    for s in(1,-1):                                                               # lapels, buttons
        D=sm(D,cap(P,(s*.035,nk-.10,.095*bulk),(s*.012,ch-.12,.128*bulk),.016,.010),.012); D=sm(D,cap(P,(s*.06,nk-.10,.082*bulk),(s*.10,ch+.06,.110*bulk),.014,.018),.016); D=sm(D,cap(P,(s*.10,ch+.06,.110*bulk),(s*.02,ch-.12,.126*bulk),.016,.008),.016)
        D=np.minimum(D,np.linalg.norm(P-np.array([s*.045,ch-.14,.120*bulk],'f4'),axis=1)-.011)
    D=sm(D,ell(P,(0,nk-.075,.085),(.045,.020,.014)),.008)
    for s,k in((1,'L'),(-1,'R')):
        a,e,h=G('ua'+k),G('fa'+k),G('ha'+k); d=(h-e)/np.linalg.norm(h-e)
        D=sm(D,cap(P,a+[0,.0,0],e,.062*bulk,.044),.045); D=sm(D,cap(P,e,h-d*.02,.045,.034),.02); D=sm(D,cap(P,h-d*.075,h-d*.03,.042,.043),.010); D=sm(D,hand(P,h,d,-s,1.12),.012)
        t,n,f=G('th'+k),G('sn'+k),G('ft'+k); D=sm(D,cap(P,t,n,.088*bulk,.056),.05); D=sm(D,cap(P,n,f+[0,.06,0],.055,.040),.025); D=sm(D,cap(P,f+[0,.075,0],f+[0,.03,0],.052,.050),.012)
        foot=cap(P,f+[0,-.022,-.03],f+[0,-.040,.10],.042,.036); foot=sm(foot,cap(P,f+[0,-.040,.10],f+[0,-.046,.23],.034,.013),.02); D=sm(D,foot,.02)
        if tails:
            q=P-np.array([s*.055,0,0],'f4'); y0,y1=hip+.10,hip-.62; u=np.clip((y0-P[:,1])/(y0-y1),0,1); zc=-.075-.085*u-.03*np.sin(u*5); w=.085+.02*np.sin(u*9)-.045*u**3; dx=np.abs(q[:,0]-s*.015*u)-w; dz=np.abs(P[:,2]-zc-.02*np.cos(q[:,0]*28))-.013; dy=np.maximum(P[:,1]-y0,y1-P[:,1]); m=np.maximum(np.maximum(dx,dz),dy); D=sm(D,m*.8,.03)
    if tails:                                                                     # frock coat, open at the front
        y0,y1=hip+.12,hip-.50; u=np.clip((y0-P[:,1])/(y0-y1),0,1); an=np.arctan2(P[:,0],P[:,2]); rad=np.hypot(P[:,0]/(1.12),P[:,2]/.88); R0=(.115+.115*u**.8)*bulk*(1+.05*np.sin(an*9+1)*u+.03*np.sin(an*17)*u); th=.012+.006*u
        sh_=np.abs(rad-R0)-th; op=(.30+.85*u)-np.abs(an); m=np.maximum(np.maximum(sh_,op*.16),np.maximum(P[:,1]-y0,y1+.03*np.sin(an*5)-P[:,1])); D=sm(D,m*.8,.022)
    r=rng(seed)                                                                   # runs and drips
    for i in range(drips):
        k='LR'[i%2]; w=r.integers(0,4)
        if w==0: a=G('fa'+k)+(G('ha'+k)-G('fa'+k))*r.random(); 
        elif w==1: a=G('ua'+k)+(G('fa'+k)-G('ua'+k))*r.random()
        elif w==2: a=G('tl'+k)+[r.normal()*.05,-.62-.02*r.random(),-.10]
        else: a=np.array([r.normal()*.09,ch-.18,.10])
        L=.05+.10*r.random(); a=np.asarray(a,'f4')-[0,.02,0]; D=sm(D,cap(P,a,a-[0,L,0],.017,.006),.022); D=sm(D,np.linalg.norm(P-(a-[0,L,0]),axis=1)-.0105,.008)
    return D+noise(P,34,seed)*.0022+noise(P,11,seed+3)*.004
def bell(R=.205,H=.40,handle=True,mat='brassp'):
    """a candle-snuffer: flared brass cone with a curling handle, worn as a head"""
    pr=[(R*1.02,0),(R*1.08,.004),(R*1.05,.022),(R*.95,.045),(R*.80,.12),(R*.60,.21),(R*.42,.29),(R*.30,.345),(R*.22,.375),(R*.20,.395),(R*.27,.41),(R*.27,.425),(R*.14,.445),(0,.45)]
    pr=[(a,b*H/.40) for a,b in pr]; inn=[(R*.98,0),(R*.90,.045),(R*.74,.12),(R*.5,.22),(0,.33)]
    ps=[lathe(pr,28,mat),lathe([(a,b*H/.4) for a,b in inn][::-1],20,'black')]
    if handle:
        t=np.linspace(0,1,16); k=H/.4; path=[(0,-(.02+.30*math.sin(x*2.0))*k,(.40+.20*math.sin(x*3.3)-.30*x*x)*k) for x in t]; ps.append(tube(path,.013,7,mat,scale=[1.2-.5*x for x in t])); e=np.array(path[-1]); ps.append(tube([e+[0,.030*math.cos(a)-.03,.030*math.sin(a)] for a in np.linspace(0,TAU,11)[:-1]],.010,6,mat,True))
    return ps

def fixw(V_,w,order=ORDER):
    for i,b in enumerate(order):
        if b[-1]=='L' and b not in('hips',): w[V_[:,0]<-.03,i]=0
        if b[-1]=='R': w[V_[:,0]>.03,i]=0
    return w/np.maximum(w.sum(1,keepdims=True),1e-6)
def coatw(V_,w,hip):
    """coat skirts follow the tails and a little of the thighs"""
    y=V_[:,1]; out=(np.hypot(V_[:,0]/1.12,V_[:,2]/.88)>.128+.06*np.clip((hip-y)/.5,0,1))&(y<hip+.06)&(y>hip-.62)&(np.abs(V_[:,0])<.36)
    for i,b in enumerate(ORDER):
        if b in('tlL','tlR'): s=1 if b[-1]=='L' else -1; k=np.clip((hip+.05-y)/.25,0,1); w[out,i]=np.maximum(w[out,i],(k*np.clip(.5+s*V_[:,0]*6,0,1)*np.clip(.65-V_[:,2]*4,.15,1))[out]*2)
        if b[:2] in('sn','ft','ha','fa','ua'): w[out&(np.abs(V_[:,0])<.30),i]*=.02
    return w
# ---------------------------------------------------------------- people: felt and wool puppets, bead eyes, scarves
def person(K,name,J,h=1.0,coat='navy',scarf='redwool',hat=None,hair='hair',skirt=False,head=.115,seed=1,res=.011,beard=False,shawl=None,bulk=1.0,kid=False):
    G=lambda k:np.array(J[k],'f4'); hip=J['hips'][1]; ch=J['chest'][1]; nk=J['neck'][1]; r=rng(seed); hr=head; hc=np.array([0,nk+hr*1.02,.012],'f4'); sh=abs(J['uaL'][0]); u=sh/.17
    hem=hip-(.40 if not kid else .40)*u if not skirt else .10*u
    PY=np.array([hem,hem+.10*u,hip-.02*u,hip+.13*u,ch-.02*u,ch+.10*u,nk-.03*u,nk+.05*u]); fl=(.165 if not skirt else .235)
    PR=np.array([fl,fl*.93,.132 if not kid else .140,.112 if not kid else .124,.124,.112,.062,.050])*u; PR[:6]*=bulk
    def coatf(P):
        y=P[:,1]; q=np.clip((hip-y)/(hip-hem),0,1); an=np.arctan2(P[:,0],P[:,2]); R0=np.interp(y,PY,PR)*(1+(.035*np.sin(an*6+seed)+.02*np.sin(an*11+2))*q)
        rad=np.hypot(P[:,0]/1.08,P[:,2]/.90); D=(rad-R0)*.86; k=.018*u; a=np.maximum(D+k,0); b=np.maximum(np.maximum(hem-y,y-(nk+.05*u))+k,0); D=np.minimum(np.maximum(D+k,np.maximum(hem-y,y-(nk+.05*u))+k),0)+np.hypot(a,b)-k
        D=np.maximum(D,-(ell(P,(0,hem-.02*u,0),(fl*u*bulk*.86,.07*u,fl*u*bulk*.72))))
        D=sm(D,cap(P,(-sh*.80,ch+.085*u,-.005),(sh*.80,ch+.085*u,-.005),.056*u),.05*u)
        for s_,k in((1,'L'),(-1,'R')):
            A_,e,w=G('ua'+k),G('fa'+k),G('ha'+k); d=(w-e)/np.linalg.norm(w-e); ar=sm(cap(P,A_,e,.058*u*bulk**.6,.052*u*bulk**.6),cap(P,e,w-d*.015*u,.052*u*bulk**.6,.056*u*bulk**.6),.02*u); D=sm(D,ar,.022*u)
        D=sm(D,torus(P,(0,nk-.035*u,.0),.088*u*bulk**.5,.032*u,1,(1.12,1.0)),.015*u)
        # the front edge of the coat and two pockets
        zf=R0*.90; D=D+np.where(P[:,2]>0,.006*u*np.exp(-((P[:,0]+.035*u)/(.006*u))**2)*(y<ch+.08*u),0)
        for s_ in(1,-1): D=sm(D,rbox(P,(s_*.082*u*bulk,hip-.05*u,.118*u*bulk),(.036*u,.034*u,.016*u),.008*u),.005*u)
        return D+noise(P,60/u,seed)*.0014*u+noise(P,15/u,seed+1)*.004*u
    def legf(P):
        D=np.full(len(P),9.,'f4')
        for k in'LR':
            t,n,f=G('th'+k),G('sn'+k),G('ft'+k); D=np.minimum(D,sm(cap(P,t,n,.054*u,.044*u),cap(P,n,f+[0,.02,0],.044*u,.036*u),.02))
        return D+noise(P,60/u,seed)*.0014
    def bootf(P):
        D=np.full(len(P),9.,'f4')
        for k in'LR': f=G('ft'+k); b=sm(cap(P,f+[0,.09*u,0],f+[0,-.01*u,0],.046*u,.046*u),cap(P,f+[0,-.022*u,-.01*u],f+[0,-.030*u,.115*u],.046*u,.040*u),.03*u); D=np.minimum(D,b)
        return D+noise(P,50/u,seed)*.001
    def headf(P):
        D=ell(P,hc,(hr*.90,hr*1.02,hr*.95)); D=sm(D,ell(P,hc+[0,-hr*.45,hr*.18],(hr*.66,hr*.5,hr*.62)),hr*.35)
        for s in(1,-1):
            D=sm(D,ell(P,hc+[s*hr*.44,-hr*.26,hr*.66],(hr*.27,hr*.22,hr*.18)),hr*.22); D=sm(D,ell(P,hc+[s*hr*.90,-hr*.08,-hr*.02],(hr*.13,hr*.24,hr*.17)),hr*.06); D=sub(D,np.linalg.norm(P-(hc+np.array([s*hr*.36,hr*.02,hr*.94],'f4')),axis=1)-hr*.15,hr*.10); D=sm(D,cap(P,hc+[s*hr*.20,hr*.27,hr*.90],hc+[s*hr*.54,hr*.24,hr*.76],hr*.055),hr*.10)
        D=sm(D,cap(P,hc+[0,hr*.02,hr*.90],hc+[0,-hr*.17,hr*1.05],hr*.06,hr*(.115 if not kid else .10)),hr*.09); D=sub(D,cap(P,hc+[-hr*.2,-hr*.50,hr*.96],hc+[hr*.2,-hr*.50,hr*.96],hr*.03),hr*.05)
        for k in('LR' if not kid else ''): w=G('ha'+k); d=w-G('fa'+k); d/=np.linalg.norm(d); D=np.minimum(D,hand(P,w-d*.01,d,-1 if k=='L' else 1,.80*u,.45))
        return D+noise(P,90,seed)*.0009
    def mittf(P):
        D=np.full(len(P),9.,'f4')
        for k in'LR': w=G('ha'+k); d=w-G('fa'+k); d/=np.linalg.norm(d); sd=1 if k=='L' else -1; D=np.minimum(D,sm(cap(P,w-d*.02*u,w+d*.085*u,.040*u,.050*u),cap(P,w+d*.02*u,w+d*.06*u+np.array([-sd*.01*u,0,.055*u],'f4'),.020*u,.024*u),.018*u)); D=np.minimum(D,cap(P,w-d*.035*u,w-d*.012*u,.052*u,.052*u))
        return D+noise(P,70,seed)*.0012
    def browf(P):
        D=np.full(len(P),9.,'f4')
        for s in(1,-1): D=np.minimum(D,cap(P,hc+[s*hr*.19,hr*(.30 if kid else .26),hr*.985],hc+[s*hr*.52,hr*(.27 if kid else .21),hr*.83],hr*.036,hr*.026))
        m=[hc+np.array([hr*x,-hr*.49-hr*.05*(1-(x/.2)**2)+hr*.02,hr*(.985-.35*x*x)]) for x in np.linspace(-.2,.2,5)]
        for a,b in zip(m[:-1],m[1:]): D=np.minimum(D,cap(P,a,b,hr*.022))
        return D
    def toggf(P):
        D=np.full(len(P),9.,'f4')
        for i in range(3 if kid else 4): y=ch+(.02-i*.095)*u; z=float(np.interp(y,PY,PR))*.90+.004*u; D=np.minimum(D,cap(P,(-.022*u,y,z),(.022*u,y,z),.0105*u) if kid else np.linalg.norm(P-np.array([.0,y,z],'f4'),axis=1)-.0135*u)
        return D
    def eyef(P): return np.minimum(*[np.linalg.norm(P-(hc+np.array([s*hr*.36,hr*.015,hr*.835],'f4')),axis=1)-hr*(.155 if kid else .125) for s in(1,-1)])
    def scarff(P):
        D=torus(P,(0,nk+.004*u,.008),.070*u,.036*u,1,(1,.98)); D=sm(D,torus(P,(0,nk+.050*u,.014),.068*u,.032*u,1,(1,1.05)),.012*u); D=np.minimum(D,rbox(P,(.055*u,nk-.17*u,.128*u),(.040*u,.17*u,.014*u),.012*u)); return D+.0030*u*np.sin(P[:,1]*(230/u))*(1-np.clip(np.abs(P[:,1]-nk)/.1,0,1))+noise(P,60/u,seed)*.002
    def hairf(P):
        L_=(P-hc.astype('f4'))/hr; D=ell(L_,(0,.10,-.10),(1.02,1.06,1.04)); fr=np.maximum(L_[:,2]*.80-L_[:,1]*.62-.20,0); D=np.maximum(D,(L_[:,2]*.80-L_[:,1]*.62-.20)*.9); D=np.maximum(D,-.72-L_[:,1])
        for x,yy in((-.62,.16),(-.36,.30),(-.08,.36),(.20,.33),(.48,.24),(.70,.10)): D=sm(D,cap(L_,(x*.96,.62,.78-.45*x*x),(x*1.08+.06,yy,.94-.62*x*x),.17,.07),.05)
        if hat is None or skirt: D=sm(D,ell(L_,(0,.40,-1.0),(.44,.42,.40)),.1)
        return (D+.022*np.sin(L_[:,0]*17+L_[:,2]*7+L_[:,1]*3)*np.clip(1.2-L_[:,2],.3,1)+noise(P,50,seed)*.012)*hr
    def hatf(P):
        if hat[0]=='knit':
            th=.24; c_,s_=math.cos(th),math.sin(th); L_=(P-hc.astype('f4'))/hr; Q=np.stack([L_[:,0],L_[:,1]*c_-L_[:,2]*s_,L_[:,1]*s_+L_[:,2]*c_],1); D=ell(Q,(0,.34,-.04),(1.14,1.02,1.16)); D=np.maximum(D,.24-Q[:,1]); D=sm(D,torus(Q,(0,.36,-.04),1.06,.17,1,(1,1.02)),.05)
            D=np.minimum(D,np.linalg.norm(Q-np.array([.04,1.52,-.10],'f4'),axis=1)-.34+noise(P,95,seed)*.05); return (D+.018*np.sin(np.arctan2(Q[:,0],Q[:,2]+.04)*26)*(Q[:,1]<1.25)+noise(P,60,seed)*.012)*hr
        if hat[0]=='cap': D=ell(P,hc+[0,hr*.72,-hr*.02],(hr*1.12,hr*.36,hr*1.18)); D=sm(D,ell(P,hc+[0,hr*.56,hr*.92],(hr*.62,hr*.07,hr*.42)),hr*.08); return D+noise(P,60,seed)*.002
        D=np.maximum(ell(P,hc+[0,hr*.10,-hr*.10],(hr*1.12,hr*1.16,hr*1.12)),-(ell(P,hc+[0,-hr*.12,hr*.62],(hr*.72,hr*.86,hr*.80)))); D=sm(D,cap(P,hc+[0,-hr*.9,-hr*.2],(0,nk-.02,-.03),hr*.62,hr*.8),hr*.25); return D+.003*np.sin(P[:,1]*60+P[:,0]*30)
    lo=(-(sh+.55*h),-.02,-.36*h);hi=(sh+.55*h,nk+hr*3.2,.40*h); L=[(coatf,coat,5200),(legf,'trouser',900),(bootf,'glovel',900),(headf,'felt',4200),(eyef,'bead',360),(scarff,scarf,1700),(browf,'hair' if hair=='hair' else 'trouser',420),(toggf,'leatherc',260)]
    if kid: L.append((mittf,'redwool',900))
    if hair: L.append((hairf,hair,1300))
    if hat: L.append((hatf,hat[1],1500))
    S_=segs(J); FN=[q[0] for q in L]
    def ao(V_,N):
        o=np.zeros(len(V_))
        for d in(.015,.04,.09): P=(V_+N*d*u).astype('f4'); o+=np.clip(np.min([q(P) for q in FN],0)/(d*u),0,1)/3
        return o
    for f,m,t in L:
        fine=res*.62 if m in('felt','bead') else res; a,b=(lo,hi)
        if m=='bead' or f is browf: a,b=(hc-hr*1.2).tolist(),(hc+hr*1.2).tolist()
        V_,F,N=mesh(f,a,b,fine if m!='bead' and f is not browf else hr*.03 if m=='bead' else hr*.02,t,1); w=weights(V_,S_,.03*u); w=fixw(V_,w)
        if m in('bead',) or f is browf or f is hairf or f is hatf: w[:]=0; w[:,ORDER.index('head')]=1
        if f is headf: k=V_[:,1]>nk; w[k]=0; w[k,ORDER.index('head')]=1
        if f is scarff: w[:]=0; w[:,ORDER.index('neck')]=1; k=V_[:,1]<nk-.05*u; w[k]=0; w[k,ORDER.index('chest')]=1
        if f is coatf:
            y=V_[:,1]; arm=np.isin(np.argmax(w,1),[ORDER.index(b) for b in ORDER if b[:2] in('fa','ha')]); g=np.where(arm,0,np.clip((hip+.10*u-y)/(.12*u),0,1))[:,None]; w=w*(1-g); w[:,0]+=g[:,0]
        uv=np.stack([ao(V_,N),np.zeros(len(V_))],1)
        if f is headf: uv[:,1]=np.clip(sum(np.exp(-(np.linalg.norm(V_-(hc+np.array([s*hr*.50,-hr*.24,hr*.74],'f4')),axis=1)/(hr*.26))**2) for s in(1,-1))+np.exp(-(np.linalg.norm(V_-(hc+np.array([0,-hr*.17,hr*1.1],'f4')),axis=1)/(hr*.17))**2)*.8,0,1)
        K.add(name,V_,F,N,m,uv=uv,skin=w)
    K.skel(name,skel(J))
def tubes(parts): return parts
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); which=sys.argv[1] if len(sys.argv)>1 else 'foes'
    K=Pack()
    if which=='foes':
        J=biped(); fn=lambda P:suit(P,J); K.skel('snuffer',skel(J)); PART=dict(head=1,neck=0,uaL=2,faL=2,haL=2,uaR=3,faR=3,haR=3)
        for nm,res,tr in(('snuffer',.0105,9500),('crowd',.016,2400)):
            V_,F,N=mesh(fn,(-.62,-.03,-.40),(.62,1.86,.40),res,tr); w=coatw(V_,fixw(V_,weights(V_,segs(J))),J['hips'][1]); w/=w.sum(1,keepdims=True); part=np.array([PART.get(ORDER[i],0) for i in np.argmax(w,1)]); K.add(nm,V_,F,N,'blackwax',skin=w,part=part if nm=='snuffer' else None)
        for p in bell(): v,f,n=frompart(p); K.add('bell',v,f,n,p.mat)
        pole=[tube([(0,0,-1.05),(0,0,.95)],.014,7,'mahogany'),tube([(0,0,.93),(0,.05,1.05),(0,.16,1.10),(0,.24,1.04)],.010,6,'brassp')]+[p.xf(None,(0,.24,.90)) for p in bell(.075,.14,False)]
        for p in pole: v,f,n=frompart(p); K.add('pole',v,f,n,p.mat)
        # the lady dancer: a gown of poured wax
        def lady(P):
            D=suit(P,J,False,.86,5,10); y0,y1=J['hips'][1]+.16,.015; u=np.clip((y0-P[:,1])/(y0-y1),0,1); an=np.arctan2(P[:,0],P[:,2]); rad=np.hypot(P[:,0],P[:,2]); R0=.105+.42*u**1.25+.02*u*np.sin(an*11+u*2)+.012*u*np.sin(an*23); tr=.10*u**3*np.clip(-np.cos(an),0,1); m=np.maximum(np.abs(rad-R0-tr)-.016,np.maximum(P[:,1]-y0,y1-P[:,1])); D=np.where(P[:,1]<J['hips'][1]-.10,9.,D); D=sm(D,m*.7,.04); D=sm(D,torus(P,(0,J['chest'][1]+.10,0),.155,.028,1,(1.12,.75)),.03); return D
        V_,F,N=mesh(lady,(-.72,-.01,-.76),(.72,1.86,.70),.0125,8000); w=fixw(V_,weights(V_,segs(J))); lowr=V_[:,1]<J['hips'][1]+.02; w[lowr&(np.abs(V_[:,0])<.7)&(np.hypot(V_[:,0],V_[:,2])<.7)&((np.abs(V_[:,0])<.30)|(V_[:,1]<.75))]*=0; w[w.sum(1)==0,0]=1; w[:,11:17]=0; w[w.sum(1)==0,0]=1; w/=w.sum(1,keepdims=True); K.add('lady',V_,F,N,'blackwax',skin=w)
        # the Sexton: vast, stooped, wearing a church bell
        J2=biped(hip=1.12,chest=1.72,neck=2.0,sh=.36,ua=.50,fa=.52,th=.52,sn=.53,hw=.17,arm=math.radians(24)); K.skel('sexton',skel(J2))
        def sexf(P):
            D=suit(P,J2,True,1.75,9,22); G=lambda k:np.array(J2[k],'f4'); D=sm(D,ell(P,(0,1.45,.12),(.27,.30,.20)),.10); D=sm(D,ell(P,(0,1.86,-.12),(.32,.20,.22)),.12)
            for k in'LR': D=sm(D,cap(P,G('ua'+k),G('fa'+k),.115,.085),.06); D=sm(D,cap(P,G('fa'+k),G('ha'+k),.095,.075),.04); D=sm(D,cap(P,G('th'+k),G('sn'+k),.15,.105),.06); D=sm(D,cap(P,G('sn'+k),G('ft'+k),.105,.085),.04); D=sm(D,ell(P,G('ft'+k)+np.array([0,-.02,.06],'f4'),(.10,.075,.19)),.04); D=sm(D,ell(P,G('ha'+k)+np.array([0,-.09,.02],'f4'),(.075,.10,.075)),.05)
            return D
        V_,F,N=mesh(sexf,(-1.0,-.05,-.55),(1.0,2.2,.62),.017,9000); w=coatw(V_,fixw(V_,weights(V_,[(a,b,r*1.7) for a,b,r in segs(J2)],.07)),J2['hips'][1]); w/=w.sum(1,keepdims=True); K.add('sexton',V_,F,N,'blackwax',skin=w)
        R=.46; pr=[(R*1.04,0),(R*1.08,.01),(R*1.02,.05),(R*.86,.14),(R*.72,.30),(R*.66,.48),(R*.60,.60),(R*.46,.69),(R*.2,.735),(0,.745)]
        bp=[lathe(pr,36,'bronze'),lathe([(R*.99,0),(R*.8,.14),(R*.62,.45),(R*.3,.66),(0,.68)][::-1],24,'black'),*[torusp(R*k,z,.013) for k,z in((.97,.075),(.74,.27),(.68,.44))],*[tube([(math.cos(a)*.10,math.sin(a)*.10,.72),(math.cos(a)*.13,math.sin(a)*.13,.80),(math.cos(a)*.05,math.sin(a)*.05,.88)],.022,7,'bronze') for a in np.linspace(0,TAU,5)[:-1]]] if (torusp:=lambda r_,z,q:tube([(r_*math.cos(a),r_*math.sin(a),z) for a in np.linspace(0,TAU,37)[:-1]],q,6,'bronze',True)) else 0
        for p in bp: v,f,n=frompart(p); K.add('greatbell',v,f,n,p.mat)
        cl=[tube([(0,0,-.55),(0,0,.95)],.030,9,'ironrib'),lathe([(0,.86),(.06,.88),(.15,.97),(.185,1.10),(.15,1.24),(.07,1.32),(.05,1.40),(0,1.42)],18,'bronze'),lathe([(0,-.60),(.05,-.58),(.05,-.5),(.03,-.48)],10,'bronze')]
        for p in cl: v,f,n=frompart(p); K.add('clapper',v,f,n,p.mat)
        # the Taper: a crawling candle
        def tap(P):
            D=ell(P,(0,0,0),(.10,.085,.21)); D=sm(D,ell(P,(0,.02,.17),(.085,.075,.10)),.05); D=sm(D,cap(P,(0,.02,.20),(0,.10,.29),.055,.05),.05); D=sm(D,cap(P,(0,.10,.29),(0,.50,.33),.050,.040),.03)
            for z in(-.12,-.05,.02,.09): D=sm(D,torus(P,(0,-.005,z),.088,.010,2,(1.1,.95)),.018)
            r=rng(8)
            for i in range(11): a=r.random()*TAU; b=np.array([.043*math.cos(a),.49-.02*r.random(),.33+.043*math.sin(a)],'f4'); L=.05+.20*r.random(); D=sm(D,cap(P,b,b-[0,L,.02*L],.012,.008),.012); D=sm(D,np.linalg.norm(P-(b-np.array([0,L,.02*L],'f4')),axis=1)-.013,.01)
            for s in(1,-1): D=sm(D,ell(P,(s*.10,.0,.12),(.04,.04,.045)),.03); D=sm(D,ell(P,(s*.10,.0,-.12),(.04,.04,.045)),.03)
            return D+noise(P,40,2)*.003
        V_,F,N=mesh(tap,(-.2,-.16,-.28),(.2,.56,.44),.008,3200); K.add('taper',V_,F,N,'palewax')
        for nm,(ra,rb) in(('limbA',(.034,.022)),('limbB',(.024,.007))):
            f=lambda P:sm(cap(P,(0,0,0),(0,-1*.5,0),ra,rb),ell(P,(0,0,0),(ra*1.3,)*3),.01)+noise(P,40,3)*.002; V_,F,N=mesh(f,(-.06,-.56,-.06),(.06,.06,.06),.007,260); V_=V_*[1,2,1]; K.add(nm,V_,F,N,'palewax')
        K.save('foes.bin')
    if which=='people':   # people [name...]: sculpt each puppet in its own process, keep the others from the cache
        import subprocess,pickle; C=ROOT+'/tools/blender/__pycache__/'; os.makedirs(C,exist_ok=True)
        Jt=biped(hip=.50,chest=.70,neck=.835,sh=.115,ua=.18,fa=.165,th=.225,sn=.215,hw=.06,arm=math.radians(24)); Ja=biped(hip=.86,chest=1.20,neck=1.385,sh=.165,ua=.285,fa=.265,th=.40,sn=.405,hw=.08,arm=math.radians(20))
        W=dict(teo=(Jt,.62,'navy','redwool',('knit','ochre'),'hair',False,.128,3,.0085,1.12,True),mother=(Ja,1.0,'moss','ochre',None,'hair',True,.118,5,.012,1.,False),elder=(Ja,1.0,'grey','navy',('shawl','redwool'),'linenh',True,.116,7,.012,1.,False),man=(Ja,1.0,'leatherc','grey',('cap','navy'),'hair',False,.118,9,.012,1.12,False))
        if len(sys.argv)>3 and sys.argv[3]=='-w':
            n=sys.argv[2]; J,h,coat,sc,hat,hair,sk,hd,sd,res,bulk,kid=W[n]; person(K,n,J,h,coat,sc,hat,hair,sk,hd,sd,res,bulk=bulk,kid=kid); pickle.dump((K.q,K.head),open(C+n+'.pkl','wb')); os._exit(0)
        P_=[subprocess.Popen([sys.executable,__file__,'people',n,'-w']) for n in(sys.argv[2:] or W)]; assert all(p.wait()==0 for p in P_)
        for n in W:
            q,hd=pickle.load(open(C+n+'.pkl','rb')); K.q.update(q); K.head.setdefault('_skel',{}).update(hd['_skel'])
        K.save('people.bin')
    if which=='chandler':
        J=biped(hip=.0,chest=.62,neck=.95,sh=.30,ua=.52,fa=.52,th=.3,sn=.3,hw=.1,arm=math.radians(26)); K.skel('chandler',skel(J)); G=lambda k:np.array(J[k],'f4'); hc=np.array([0,1.20,.03],'f4'); hr=.165
        def robe(P):
            D=cap(P,(0,-.05,0),(0,.60,0),.20,.24); D=sm(D,cap(P,(-.26,.74,-.02),(.26,.74,-.02),.115),.10); D=sm(D,cap(P,(0,.75,-.02),(0,1.02,.01),.12,.075),.08); u=np.clip((.10-P[:,1])/1.0,0,1); an=np.arctan2(P[:,0],P[:,2]); rad=np.hypot(P[:,0],P[:,2]); R0=.21+.16*np.sin(np.minimum(u*1.8,1.57))-.34*u**2.2+.03*np.sin(an*9+u*3)*np.minimum(u*3,1); D=sm(D,np.maximum((rad-R0)*.7,np.maximum(P[:,1]-.12,-.92-P[:,1])),.06)
            for s,k in((1,'L'),(-1,'R')):
                a,e,h=G('ua'+k),G('fa'+k),G('ha'+k); d=(h-e)/np.linalg.norm(h-e); D=sm(D,cap(P,a,e,.115,.095),.07); D=sm(D,cap(P,e,h-d*.06,.095,.135),.04); D=sub(D,cap(P,h-d*.10,h+d*.1,.085,.12),.03); D=sm(D,cap(P,e+d*.2,h+d*.02,.045,.036),.01); D=sm(D,hand(P,h,d,-s,1.75,.20),.02)
            r=rng(4)
            for i in range(60):
                k='LR'[i%2]; w=r.integers(0,5); 
                if w==0: a=G('fa'+k)+(G('ha'+k)-G('fa'+k))*r.random()*.95-[0,.10,0]
                elif w==1: a=G('ua'+k)+(G('fa'+k)-G('ua'+k))*r.random()-[0,.07,0]
                else: t=r.random()*TAU; yy=-.05-.7*r.random(); a=np.array([math.sin(t),0,math.cos(t)])*(.28 if yy>-.5 else .16)+[0,yy,0]
                L=.08+.26*r.random(); a=np.asarray(a,'f4'); D=sm(D,cap(P,a,a-[0,L,0],.034,.012),.04); D=sm(D,np.linalg.norm(P-(a-np.array([0,L,0],'f4')),axis=1)-.020,.014)
            return D+noise(P,20,4)*.006+noise(P,60,5)*.002
        V_,F,N=mesh(robe,(-1.15,-1.35,-.52),(1.15,1.08,.52),.0165,12000); w=fixw(V_,weights(V_,[(a,b,r*1.6) for a,b,r in segs(J)],.06)); w[:,11:]=0; w[w.sum(1)==0,0]=1; w/=w.sum(1,keepdims=True); K.add('chandler',V_,F,N,'palewax',skin=w)
        def face(P):
            D=ell(P,hc,(hr*.78,hr*1.18,hr*.90)); D=sm(D,ell(P,hc+[0,-hr*.72,hr*.22],(hr*.46,hr*.46,hr*.52)),hr*.3); D=sm(D,cap(P,(0,.98,0),hc,.075,.09),.05)
            for s in(1,-1):
                D=sm(D,ell(P,hc+[s*hr*.44,-hr*.22,hr*.62],(hr*.22,hr*.17,hr*.20)),hr*.2); D=sub(D,ell(P,hc+[s*hr*.31,hr*.10,hr*.98],(hr*.24,hr*.17,hr*.22)),hr*.16); D=sm(D,ell(P,hc+[s*hr*.31,hr*.07,hr*.76],(hr*.185,hr*.125,hr*.12)),hr*.05); D=sub(D,cap(P,hc+[s*hr*.15,hr*.005,hr*.86],hc+[s*hr*.46,hr*.02,hr*.80],hr*.018),hr*.03); D=sm(D,cap(P,hc+[s*hr*.10,hr*.34,hr*.86],hc+[s*hr*.52,hr*.30,hr*.68],hr*.06),hr*.12)
                D=sub(D,ell(P,hc+[s*hr*.52,-hr*.62,hr*.52],(hr*.20,hr*.30,hr*.16)),hr*.2)
            D=sm(D,cap(P,hc+[0,hr*.20,hr*.86],hc+[0,-hr*.26,hr*1.06],hr*.075,hr*.11),hr*.09); D=sm(D,cap(P,hc+[-hr*.20,-hr*.60,hr*.86],hc+[hr*.20,-hr*.60,hr*.86],hr*.07),hr*.10); D=sub(D,cap(P,hc+[-hr*.22,-hr*.615,hr*.96],hc+[hr*.22,-hr*.615,hr*.96],hr*.016),hr*.03)
            r=rng(12)
            for i in range(16): a=r.random()*TAU; b=hc+np.array([math.sin(a)*hr*.75,hr*.75,math.cos(a)*hr*.82],'f4'); L=.05+.16*r.random(); D=sm(D,cap(P,b,b-[0,L,0],.014,.009),.015)
            return D+noise(P,50,6)*.0014
        V_,F,N=mesh(face,(-.24,.94,-.24),(.24,1.48,.28),.0062,7000); w=np.zeros((len(V_),len(ORDER))); w[:,4]=1; w[V_[:,1]<1.02]=0; w[V_[:,1]<1.02,3]=1; K.add('chandler',V_,F,N,'palewax',skin=w)
        cr=[]; fl=[]; r=rng(3)
        for i in range(13):
            a=TAU*i/13; R=hr*.80; h=.12+.12*r.random()+(.08 if i%2 else 0); c=np.array([R*math.cos(a),R*math.sin(a),0]); cr.append(candle(h,.017,seed=i,mat='candle').xf(None,c)); fl.append([float(c[0]),float(h+.03),float(-c[1])])
        cr.append(lathe([(hr*.72,-.02),(hr*.95,-.02),(hr*.98,.0),(hr*.95,.03),(hr*.72,.03)],24,'brassp'))
        for p in cr: v,f,n=frompart(p); K.add('crown',v,f,n,p.mat)
        # the chandelier that carries the body
        ch=[]; fb=[]
        for R,z,n,k in((.95,-.42,12,.30),(.62,-.80,8,.24)):
            ch.append(tube([(R*math.cos(a),R*math.sin(a),z) for a in np.linspace(0,TAU,41)[:-1]],.026,8,'brassp',True))
            for i in range(n):
                a=TAU*(i+.5)/n; d=np.array([math.cos(a),math.sin(a),0]); 
                if i%2==0: t=np.linspace(0,1,9); ch.append(tube([d*(.18+(R-.18)*x)+[0,0,z+.22*(1-x)-.16*math.sin(x*3.14)] for x in t],.018,6,'brassp'))
                q=d*R+[0,0,z]; ch+=[lathe([(0,.02),(.035,.02),(.07,.055),(.075,.075),(.03,.07),(0,.07)],10,'brassp').xf(None,q),candle(k*(.6+.5*r.random()),.024,seed=i+40).xf(None,q+[0,0,.06])]; fb.append([float(q[0]),float(z+.06+k*.85+.02),float(-q[1])])
        for k in range(3): a=TAU*k/3; ch.append(tube([(.30*math.cos(a),.30*math.sin(a),-.1),(.34*math.cos(a),.34*math.sin(a)-.10,.9),(.05*math.cos(a),.05*math.sin(a)-.12,1.9)],.012,5,'brassp'))
        for p in ch: v,f,n=frompart(p); K.add('chandbase',v,f,n,p.mat)
        K.head['_crown']=fl; K.head['_base']=fb; K.save('chandler.bin')
