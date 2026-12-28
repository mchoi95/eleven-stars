"""Room-building toolkit. Geometry is made in code, candlelight is baked with Cycles,
and each room is written as one compact .bin the game can stream."""
import bpy, bmesh, numpy as np, math, json, gzip, struct, sys, os, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import mathutils.geometry as mg
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
PH=os.environ.get('PH','/tmp/claude-0/s/826179941894/scratchpad/ph/')
OUT=ROOT+'/public/assets/rooms/'
CACHE=os.environ.get('BCACHE','/tmp/claude-0/s/826179941894/scratchpad/bake/')
os.makedirs(OUT,exist_ok=True); os.makedirs(CACHE,exist_ok=True)
MATS=json.load(open(ROOT+'/src/materials.json'))
# surface codes shared with the game (src/engine/world.js)
SURF=dict(stone=0,shell=1,wood=2,cloth=3,metal=4,mirror=5,water=6,glass=7,wax=8,plaster=9,ground=10)
TAU=math.tau; RNG=4.0
def rng(s=1): return np.random.default_rng(s)
def V(*a): return np.array(a,dtype=float)
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])

class Part:
    __slots__=('v','f','uv','mat','smooth','light')
    def __init__(s,v,f,uv=None,mat='iron',smooth=False,light='lm'):
        s.v=np.asarray(v,float).reshape(-1,3); s.f=[tuple(int(i) for i in p) for p in f]; s.uv=uv; s.mat=mat; s.smooth=smooth; s.light=light
    def xf(s,R=None,t=None,sc=None):
        v=s.v
        if sc is not None: v=v*np.asarray(sc)
        if R is not None: v=v@np.asarray(R).T
        if t is not None: v=v+np.asarray(t)
        return Part(v,s.f,s.uv,s.mat,s.smooth,s.light)
    def set(s,**k):
        p=Part(s.v,s.f,s.uv,s.mat,s.smooth,s.light)
        for a,b in k.items(): setattr(p,a,b)
        return p
def merge(parts):
    v=[];f=[];uv=[];n=0; hasuv=all(p.uv is not None for p in parts)
    for p in parts:
        v.append(p.v); f+= [tuple(i+n for i in q) for q in p.f]; n+=len(p.v)
        if hasuv: uv+=list(p.uv)
    a=parts[0]; return Part(np.concatenate(v),f,uv if hasuv else None,a.mat,a.smooth,a.light)

# ---------- primitives ----------
def box(c,s,mat='wood',bevel=0.0,R=None,light='lm',seg=1):
    c=np.asarray(c,float); s=np.asarray(s,float)/2
    if bevel<=0:
        v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*s
        f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        p=Part(v,f,None,mat,False,light)
    else:
        b=min(bevel,s.min()*.9); v=[];ids={}
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2)
        for q in bm.verts: q.co=Vector((q.co.x*s[0],q.co.y*s[1],q.co.z*s[2]))
        bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=b,segments=seg,affect='EDGES',profile=.5)
        bm.verts.ensure_lookup_table(); bm.verts.index_update()
        p=Part([q.co[:] for q in bm.verts],[tuple(x.index for x in f.verts) for f in bm.faces],None,mat,False,light); bm.free()
    return p.xf(R,c)
def lathe(prof,seg=24,mat='brass',a0=0,a1=TAU,light='vc',smooth=True,uvs=(1,1),cap=False):
    prof=np.asarray(prof,float); n=len(prof); full=abs(a1-a0-TAU)<1e-6; m=seg if full else seg+1
    an=np.linspace(a0,a1,seg+1)[:m]
    v=np.zeros((n*m,3)); 
    for i,(r,z) in enumerate(prof): v[i*m:(i+1)*m]=np.stack([r*np.cos(an),r*np.sin(an),np.full(m,z)],1)
    L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]); rm=max(prof[:,0].mean(),.01)
    f=[];uv=[]
    for i in range(n-1):
        for j in range(seg):
            k=(j+1)%m; 
            f.append((i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j))
            u0,u1=j/seg*(a1-a0)*rm*uvs[0],(j+1)/seg*(a1-a0)*rm*uvs[0]; v0,v1=L[i]*uvs[1],L[i+1]*uvs[1]
            uv+=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    if prof[0][0]<1e-6 or prof[-1][0]<1e-6: pass
    return Part(v,f,uv,mat,smooth,light)
def frames(path,closed=False,up=(0,0,1)):
    P=np.asarray(path,float); n=len(P)
    T=np.roll(P,-1,0)-np.roll(P,1,0) if closed else np.gradient(P,axis=0)
    T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; up=np.asarray(up,float)
    N=np.cross(T,up); bad=np.linalg.norm(N,axis=1)<1e-3
    if bad.any(): N[bad]=np.cross(T[bad],[1,0,0])
    l=np.linalg.norm(N,axis=1); bad=l<1e-5
    if bad.any(): N[bad]=N[~bad][0] if (~bad).any() else np.cross(T[0],[1.,.3,0]); N-=T*(N*T).sum(1,keepdims=True); l=np.linalg.norm(N,axis=1)
    N/=np.maximum(l,1e-9)[:,None]; B=np.cross(N,T); return P,T,N,B
def sweep(prof,path,closed=False,mat='wood',smooth=False,light='lm',up=(0,0,1),profclosed=True,scale=None,miter=True):
    """prof: 2D points (side, up) swept along a 3D path."""
    P,T,N,B=frames(path,closed,up); prof=np.asarray(prof,float); m=len(prof); n=len(P)
    if miter:
        seg=np.diff(np.vstack([P,P[:1]]) if closed else P,axis=0); seg/=np.linalg.norm(seg,axis=1,keepdims=True)+1e-12
        for i in range(n):
            if closed: a,b=seg[i-1],seg[i%len(seg)]
            elif 0<i<n-1: a,b=seg[i-1],seg[i]
            else: continue
            c=max(np.dot(a,T[i]),.25); N[i]/=c if abs(np.dot(np.cross(a,b),up))>1e-4 else 1
    v=np.zeros((n*m,3))
    for i in range(n):
        s=1 if scale is None else scale[i]
        v[i*m:(i+1)*m]=P[i]+s*(prof[:,:1]*N[i]+prof[:,1:2]*B[i])
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); 
    pl=np.concatenate([[0],np.cumsum(np.hypot(*(np.diff(np.vstack([prof,prof[:1]]),axis=0)).T))])
    f=[];uv=[]
    for i in range(n if closed else n-1):
        i2=(i+1)%n; l0=L[i]; l1=L[i+1] if i+1<n else L[i]+np.linalg.norm(P[0]-P[-1])
        for j in range(m if profclosed else m-1):
            k=(j+1)%m; f.append((i*m+j,i*m+k,i2*m+k,i2*m+j)); uv+=[(l0,pl[j]),(l0,pl[j+1]),(l1,pl[j+1]),(l1,pl[j])]
    if not closed and profclosed and m>2:
        f.append(tuple(range(m))[::-1]); uv+=[tuple(prof[j]) for j in range(m)][::-1]; f.append(tuple((n-1)*m+j for j in range(m))); uv+=[tuple(prof[j]) for j in range(m)]
    return Part(v,f,uv,mat,smooth,light)
def tube(path,r=.05,seg=8,mat='iron',closed=False,light='vc',scale=None):
    a=np.linspace(0,TAU,seg+1)[:-1]; return sweep(np.stack([r*np.cos(a),r*np.sin(a)],1),path,closed,mat,True,light,scale=scale)
def poly_extrude(outline,holes,depth,mat='brick',R=None,t=None,light='lm'):
    """2D outline (x,z) with holes, extruded along +y by depth."""
    loops=[np.asarray(outline,float)]+[np.asarray(h,float) for h in holes]
    pts=[];edges=[];n=0
    for L in loops:
        pts+=[Vector(p) for p in L]; k=len(L); edges+=[(n+i,n+(i+1)%k) for i in range(k)]; n+=k
    vo,eo,fo,ov,oe,of=mg.delaunay_2d_cdt(pts,edges,[],0 if not holes else 0,1e-5)
    def inside(p,L):
        c=False;j=len(L)-1
        for i in range(len(L)):
            if (L[i][1]>p[1])!=(L[j][1]>p[1]) and p[0]<(L[j][0]-L[i][0])*(p[1]-L[i][1])/(L[j][1]-L[i][1]+1e-15)+L[i][0]: c=not c
            j=i
        return c
    vo=np.array([v[:] for v in vo]); keep=[]
    for f in fo:
        c=vo[list(f)].mean(0)
        if inside(c,loops[0]) and not any(inside(c,h) for h in loops[1:]):
            a,b,d=vo[f[0]],vo[f[1]],vo[f[2]]
            if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])<0: f=f[::-1]
            keep.append(tuple(f))
    m=len(vo); v=np.zeros((2*m,3)); v[:m,0]=vo[:,0]; v[:m,2]=vo[:,1]; v[m:]=v[:m]; v[m:,1]=depth
    F=[tuple(f) for f in keep]+[tuple(i+m for i in f[::-1]) for f in keep]
    if depth:
        for li,L in enumerate(loops):
            ar=0.5*sum(L[i][0]*L[(i+1)%len(L)][1]-L[(i+1)%len(L)][0]*L[i][1] for i in range(len(L)))
            idx=[int(np.argmin(((vo-p)**2).sum(1))) for p in L]; flip=(ar<0)!=(li>0)
            for i in range(len(L)):
                a,b=idx[i],idx[(i+1)%len(L)]; q=(a,a+m,b+m,b); F.append(q if not flip else q[::-1])
    else: F=F[:len(keep)]
    p=Part(v,F,None,mat,False,light); return p.xf(R,t)
def arch(cx,z0,w,h,n=12,pointed=0.0):
    """arched opening outline: straight sides up to h, then a semicircle (or slightly pointed)."""
    r=w/2; pts=[(cx-r,z0),(cx-r,z0+h)]
    for i in range(1,n): 
        a=math.pi*(1-i/n); pts.append((cx+r*math.cos(a),z0+h+r*(1+pointed*math.sin(a))*math.sin(a)))
    return pts+[(cx+r,z0+h),(cx+r,z0)]
def surface(fn,nu,nv,mat='shell',smooth=True,light='lm',flip=False,uvscale=1.0,closeu=False):
    us=np.linspace(0,1,nu+1); vs=np.linspace(0,1,nv+1)
    v=np.array([fn(u,w) for w in vs for u in us],float); f=[];uv=[]
    G=v.reshape(nv+1,nu+1,3); du=np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0); dv=np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1)
    U=np.concatenate([[0],np.cumsum(du)])*uvscale; W=np.concatenate([[0],np.cumsum(dv)])*uvscale
    for j in range(nv):
        for i in range(nu):
            q=(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i); t=[(U[i],W[j]),(U[i+1],W[j]),(U[i+1],W[j+1]),(U[i],W[j+1])]
            if flip: q=q[::-1]; t=t[::-1]
            f.append(q); uv+=t
    return Part(v,f,uv,mat,smooth,light)
def rivet(pos,nrm,r=.045,mat='ironrib',seg=6):
    n=np.asarray(nrm,float); n/=np.linalg.norm(n); a=np.cross(n,[0,0,1] if abs(n[2])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(n,a)
    v=[pos+r*(math.cos(TAU*i/seg)*a+math.sin(TAU*i/seg)*b) for i in range(seg)]+[pos+n*r*.7]
    f=[(i,(i+1)%seg,seg) for i in range(seg)]
    return Part(v,f,None,mat,True,'vc')
def plates(fn,nrm,nu,nv,sub=(3,2),gap=.02,thick=.05,mat='shell',riv=True,rs=.05,rgap=.6,skip=None,seed=3):
    """iron plates laid over a parametric surface fn(u,v); nrm(u,v) points into the room."""
    out=[];rv=[];R=rng(seed)
    p00=np.asarray(fn(.5,.5)); lu=np.linalg.norm(np.asarray(fn(.5+.5/nu,.5))-np.asarray(fn(.5-.5/nu,.5))); lv=np.linalg.norm(np.asarray(fn(.5,.5+.5/nv))-np.asarray(fn(.5,.5-.5/nv)))
    gu,gv=gap/max(lu,.1)/nu,gap/max(lv,.1)/nv
    for j in range(nv):
        for i in range(nu):
            off=(.5 if j%2 else 0)
            if skip and skip(i,j): continue
            u0,u1,v0,v1=i/nu+gu,(i+1)/nu-gu,j/nv+gv,(j+1)/nv-gv; d=thick*(1+.5*R.random())
            us=np.linspace(u0,u1,sub[0]+1); vs=np.linspace(v0,v1,sub[1]+1); m=len(us)
            top=[np.asarray(fn(a,b))+np.asarray(nrm(a,b))*d for b in vs for a in us]; bot=[np.asarray(fn(a,b)) for b in vs for a in us]
            v=top+bot; f=[];uv=[];n=len(top); ox,oy=R.random(2)*3
            for y in range(sub[1]):
                for x in range(sub[0]): f.append((y*m+x,y*m+x+1,(y+1)*m+x+1,(y+1)*m+x)); uv+=[(ox+lu*x/sub[0],oy+lv*y/sub[1]),(ox+lu*(x+1)/sub[0],oy+lv*y/sub[1]),(ox+lu*(x+1)/sub[0],oy+lv*(y+1)/sub[1]),(ox+lu*x/sub[0],oy+lv*(y+1)/sub[1])]
            ring=[x for x in range(m)]+[y*m+m-1 for y in range(1,sub[1]+1)]+[sub[1]*m+x for x in range(m-2,-1,-1)]+[y*m for y in range(sub[1]-1,0,-1)]
            for a,b in zip(ring,ring[1:]+ring[:1]): f.append((a,a+n,b+n,b)); uv+=[(0,0),(0,.05),(.2,.05),(.2,0)]
            # orient the plate face toward the room
            q=f[0]; nn=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]]); 
            if np.dot(nn,nrm((u0+u1)/2,(v0+v1)/2))<0:
                f=[g[::-1] for g in f]; uv=[t for k in range(0,len(uv),4) for t in uv[k:k+4][::-1]]
            out.append(Part(v,f,uv,mat,False,'lm'))
            if riv:
                ku=max(2,int(lu/rgap)); kv=max(2,int(lv/rgap)); mu,mv=.09/lu/nu,.09/lv/nv
                for a in range(ku+1):
                    for w in (v0+mv,v1-mv): uu=u0+mu+(u1-u0-2*mu)*a/ku; rv.append(rivet(np.asarray(fn(uu,w))+np.asarray(nrm(uu,w))*d,nrm(uu,w),rs))
                for b in range(1,kv):
                    for w in (u0+mu,u1-mu): vv=v0+mv+(v1-v0-2*mv)*b/kv; rv.append(rivet(np.asarray(fn(w,vv))+np.asarray(nrm(w,vv))*d,nrm(w,vv),rs))
    return [merge(out)]+([merge(rv)] if rv else [])
def curtain(path,z0,z1,amp=.12,wave=.42,mat='velvet',seed=1,nz=8,flare=.25,light='lm',gather=None):
    """hanging cloth with soft folds along a 2D path [(x,y),...]"""
    P=np.asarray(path,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(8,int(L[-1]/wave*8)); s=np.linspace(0,L[-1],n+1)
    X=np.interp(s,L,P[:,0]);Y=np.interp(s,L,P[:,1]); T=np.stack([np.gradient(X),np.gradient(Y)],1); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([-T[:,1],T[:,0]],1)
    R=rng(seed); ph=np.cumsum(R.normal(0,.25,n+1)*.35); w=np.sin(s/wave*TAU+ph)+.35*np.sin(s/wave*TAU*2.1+1+ph)
    v=[];f=[];uv=[]
    for k in range(nz+1):
        h=k/nz; z=z0+(z1-z0)*h; a=amp*(1+flare*(1-h)*1.5+.15*math.sin(h*7+seed)); off=N*(w*a)[:,None]
        g=0 if gather is None else gather(h)
        for i in range(n+1): v.append((X[i]+off[i,0]+g*T[i,0],Y[i]+off[i,1]+g*T[i,1],z))
    for k in range(nz):
        for i in range(n): a=k*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1)); uv+=[(s[i]*1.6,k/nz*(z1-z0)),(s[i+1]*1.6,k/nz*(z1-z0)),(s[i+1]*1.6,(k+1)/nz*(z1-z0)),(s[i]*1.6,(k+1)/nz*(z1-z0))]
    return Part(v,f,uv,mat,True,light)
def candle(h=.3,r=.03,mat='candle',seg=8,drip=True,seed=0,light='vc'):
    R=rng(seed+99); p=lathe([(r*1.02,0),(r,h*.5),(r*.98,h*.96),(r*.8,h),(r*.35,h*.985),(0,h*.98)],seg,mat,light=light); ps=[p]
    if drip:
        for k in range(R.integers(2,5)):
            a=R.random()*TAU; L=h*(.2+.6*R.random()); rr=r*.28; c=np.array([math.cos(a),math.sin(a),0])*r*.95
            ps.append(tube([c+[0,0,h*.97],c*1.08+[0,0,h*.97-L*.5],c*1.1+[0,0,h*.97-L]],rr,5,mat,scale=[.6,.8,1.25],light=light))
    return merge(ps)
def moulding(kind='crown',s=1.0):
    if kind=='crown': p=[(0,0),(.02,0),(.03,.03),(.06,.05),(.08,.1),(.13,.14),(.15,.19),(.2,.21),(.2,.25),(0,.25)]
    elif kind=='base': p=[(0,0),(.09,0),(.09,.14),(.07,.17),(.05,.2),(.03,.22),(0,.22)]
    elif kind=='rail': p=[(0,0),(.03,0),(.05,.03),(.07,.05),(.05,.07),(.03,.1),(0,.1)]
    else: p=[(0,0),(.06,0),(.06,.06),(0,.06)]
    return np.array(p)*s
def column(h,r=.35,mat='gilt',seg=20,flutes=True,cap='gilt',light='vc'):
    base=[(r*1.45,0),(r*1.45,.12),(r*1.25,.14),(r*1.32,.2),(r*1.22,.27),(r*1.05,.3),(r*1.1,.34),(r,.4)]; sh=[(r*(1-.12*(i/8)**1.6),.4+(h-1.0)*i/8) for i in range(9)]
    k=r*.88; cp=[(k*1.08,h-.58),(k,h-.54),(k*1.05,h-.4),(k*1.35,h-.22),(k*1.6,h-.14),(k*1.6,h-.08),(k*1.7,h-.06),(k*1.7,h)]
    P=lathe(sh,seg*2 if flutes else seg,mat,light=light)
    if flutes:
        a=np.arctan2(P.v[:,1],P.v[:,0]); P.v[:,:2]*= (1-.045*(np.round(a/TAU*seg*2)%2))[:,None]
    return [P,lathe(base,seg,cap,light=light),lathe(cp,seg,cap,light=light)]
def baluster(h=.8,r=.05,mat='gilt',seg=8):
    return lathe([(r*1.2,0),(r*1.2,.05),(r*.7,.08),(r*1.35,h*.3),(r*1.1,h*.45),(r*.55,h*.7),(r*.8,h*.86),(r*1.2,h*.92),(r*1.2,h)],seg,mat)

# ---------- PH models ----------
_mc={}
def ph_model(name,mat_map=None,decimate=None,light='vc',maxtris=4000,default='wood'):
    """load a Poly Haven model as Parts, one per source material, recentred on its base."""
    key=(name,maxtris)
    if key not in _mc:
        before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH+f'mod/{name}/{name}.gltf'); new=[o for o in bpy.data.objects if o not in before]
        ms=[o for o in new if o.type=='MESH']; tot=sum(len(o.data.polygons) for o in ms); res=[]
        dg=bpy.context.evaluated_depsgraph_get()
        for o in ms:
            if tot>maxtris: m=o.modifiers.new('d','DECIMATE'); m.ratio=maxtris/tot
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        for o in ms:
            e=o.evaluated_get(dg); me=e.to_mesh(); M=np.array(o.matrix_world); v=np.array([q.co[:] for q in me.vertices])@M[:3,:3].T+M[:3,3]
            uvl=me.uv_layers.active; names=[m.name for m in o.data.materials] or ['x']; by={}
            for p in me.polygons: by.setdefault(p.material_index,[]).append(p)
            for mi,ps in by.items():
                used={};vv=[];ff=[];uu=[]
                for p in ps:
                    q=[]
                    for li,vi in zip(p.loop_indices,p.vertices):
                        if vi not in used: used[vi]=len(vv); vv.append(v[vi])
                        q.append(used[vi]); uu.append(tuple(uvl.data[li].uv) if uvl else (0,0))
                    ff.append(tuple(q))
                res.append((names[mi],Part(vv,ff,uu,default,True,light)))
            e.to_mesh_clear()
        for o in new: bpy.data.objects.remove(o,do_unlink=True)
        allv=np.concatenate([p.v for _,p in res]); lo,hi=allv.min(0),allv.max(0)
        for _,p in res: p.v=p.v-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]
        _mc[key]=(res,hi-lo)
    res,size=_mc[key]; out=[]
    for n,p in res:
        m=default
        for k,x in (mat_map or {}).items():
            if k in n.lower(): m=x
        if m is None: continue
        q=p.set(mat=m,light=light)
        if not m.startswith('ph_'): q.uv=None
        out.append(q)
    return out,size

# ---------- the room ----------
class Room:
    def __init__(s,name): 
        s.name=name; s.parts=[]; s.cols=[]; s.lights=[]; s.flames=[]; s.marks={}; s.inst={}; s.t0=time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
    def add(s,p,col=None,t=None,R=None,sc=None):
        """col: surface name -> also collide using this geometry"""
        ps=p if isinstance(p,(list,tuple)) else [p]
        for q in ps:
            if t is not None or R is not None or sc is not None: q=q.xf(R,t,sc)
            s.parts.append(q)
            if col: s.collide(q,col)
        return ps
    def collide(s,p,surf,who='all'): s.cols.append((p,SURF[surf]+(0 if who=='all' else 32 if who=='shot' else 64)))
    def colbox(s,c,sz,surf='stone',R=None,who='all'): s.collide(box(c,sz,R=R),surf,who)
    def colcyl(s,c,r,h,surf='stone',seg=10,who='all'): s.collide(merge([lathe([(r,0),(r,h),(0,h)],seg).xf(None,c)]),surf,who)
    def light(s,p,power=20,col=(1,.56,.22),r=.04,group=0): s.lights.append((np.asarray(p,float),power,col,r,group))
    def flame(s,p,size=1.0,power=None,col=(1,.56,.22),r=.03,group=0):
        s.flames.append((*map(float,p),float(size)))
        if power: s.light(np.asarray(p)+[0,0,.05*size],power,col,r,group)
    def mark(s,k,p): s.marks[k]=[float(x) for x in np.asarray(p).ravel()] if not isinstance(p,(dict,list)) or (isinstance(p,list) and p and not isinstance(p[0],(list,tuple,np.ndarray))) else [[float(x) for x in q] for q in p]
    def instance(s,key,part,pos,R=None,sc=1.0): 
        e=s.inst.setdefault(key,dict(part=part,m=[])); M=np.eye(4); M[:3,:3]=(np.eye(3) if R is None else np.asarray(R))*sc; M[:3,3]=pos; e['m'].append(M)

    # -- bake & export --
    def _mesh(s,parts,name):
        v=np.concatenate([p.v for p in parts]); off=0; faces=[];uv=[];mi=[];sm=[];mats=[]
        for p in parts:
            if p.mat not in mats: mats.append(p.mat)
            k=mats.index(p.mat); sc=1/ MATS[p.mat].get('scale',1.0)
            if p.uv is None:
                for f in p.f:
                    a=p.v[list(f)]; n=np.cross(a[1]-a[0],a[2]-a[0]) if len(f)==3 else np.cross(a[2]-a[0],a[3]-a[1]); ax=int(np.argmax(np.abs(n)))
                    q=a[:,[1,2]] if ax==0 else a[:,[0,2]] if ax==1 else a[:,[0,1]]
                    if ax<2 and MATS[p.mat].get('swap'): q=q[:,::-1]
                    uv.append(q*sc)
            else:
                u=np.asarray(p.uv,float)*(sc if not p.mat.startswith('ph_') else 1); i=0
                for f in p.f: uv.append(u[i:i+len(f)]); i+=len(f)
            faces+=[tuple(i+off for i in f) for f in p.f]; off+=len(p.v); mi+=[k]*len(p.f); sm+=[p.smooth]*len(p.f)
        me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],faces); 
        ul=me.uv_layers.new(name='UV0'); ul.data.foreach_set('uv',np.concatenate(uv).astype('f4').ravel())
        me.polygons.foreach_set('material_index',np.array(mi,'i4')); me.polygons.foreach_set('use_smooth',np.array(sm,bool))
        for m in mats: me.materials.append(s._bmat(m))
        me.validate(clean_customdata=False); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o,mats
    def _bmat(s,m):
        if m in bpy.data.materials: return bpy.data.materials[m]
        d=MATS[m]; b=bpy.data.materials.new(m); b.use_nodes=True; p=b.node_tree.nodes.get('Principled BSDF')
        c=d.get('avg',[.4,.4,.4]); met=d.get('metal',0); p.inputs['Base Color'].default_value=(*[x*(.55 if met>.5 else 1) for x in c],1); p.inputs['Metallic'].default_value=0; p.inputs['Roughness'].default_value=1
        if d.get('emit'): p.inputs['Emission Color'].default_value=(*d['emit'],1); p.inputs['Emission Strength'].default_value=d.get('emitBake',1)
        return b
    def build(s,lm=1024,spp=96,ambient=(0,0,0),bounces=4,quick=False,vcspp=None,probe=1.5,exposure=1.0,bounds=None,gain=1.0):
        s.lights=[(p,w*gain,c,r,g) for p,w,c,r,g in s.lights]
        sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=8 if quick else spp; cy.max_bounces=bounces; cy.diffuse_bounces=bounces; cy.use_light_tree=True; cy.sample_clamp_indirect=4
        if quick: lm=min(lm,512)
        sc.render.threads_mode='AUTO'
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*ambient,1)
        for i,(p,pw,col,r,g) in enumerate(s.lights):
            l=bpy.data.lights.new(f'l{i}','POINT'); l.energy=pw; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new(f'l{i}',l); o.location=p; bpy.context.collection.objects.link(o)
        L=[p for p in s.parts if p.light=='lm']; C=[p for p in s.parts if p.light=='vc']; X=[p for p in s.parts if p.light=='none']
        inst=[]
        for k,e in s.inst.items():
            parts=e['part'] if isinstance(e['part'],list) else [e['part']]; o,m=s._mesh(parts,'inst_'+k); inst.append((k,o,m,np.array(e['m'])))
            for M in e['m'][:400]:
                d=o.copy(); d.matrix_world=Matrix(M.tolist()); bpy.context.collection.objects.link(d)
            o.hide_render=True
        objs=[]
        bpy.ops.object.select_all(action='DESELECT')
        if L:
            ol,ml=s._mesh(L,'lm'); ol.data.uv_layers.new(name='UV1'); ol.data.uv_layers.active_index=1; bpy.context.view_layer.objects.active=ol; ol.select_set(True)
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0.0,area_weight=0,correct_aspect=True,scale_to_bounds=False)
            bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=2.2/lm,margin_method='FRACTION',rotate=True,shape_method='AABB')
            bpy.ops.object.mode_set(mode='OBJECT'); im=bpy.data.images.new('lm',lm,lm,float_buffer=True,alpha=False)
            for m in ol.data.materials:
                nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=im; nt.nodes.active=n
            sc.render.bake.margin=6; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
            t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,use_clear=True); print('lm bake',round(time.time()-t,1),'s')
            a=np.array(im.pixels[:],'f4').reshape(lm,lm,-1)[:,:,:3]; a=denoise(a) if not quick else a
            s.lmimg=a; objs.append(('lm',ol,ml)); ol.select_set(False)
        if C:
            oc,mc=s._mesh(C,'vc'); at=oc.data.color_attributes.new('L','FLOAT_COLOR','POINT'); oc.data.color_attributes.active_color=at; oc.data.color_attributes.render_color_index=0
            bpy.context.view_layer.objects.active=oc; oc.select_set(True); cy.samples=8 if quick else (vcspp or spp)
            sc.render.bake.target='VERTEX_COLORS'; t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); print('vc bake',round(time.time()-t,1),'s',len(oc.data.vertices)); objs.append(('vc',oc,mc)); oc.select_set(False)
        if X: ox,mx=s._mesh(X,'none'); objs.append(('none',ox,mx))
        s._export(objs,inst,lm,probe,bounds)
    def _export(s,objs,inst,lm,probe,bounds):
        head=dict(name=s.name,meshes=[],inst=[],flames=s.flames,marks=s.marks,lights=[[*map(float,p),float(pw),*map(float,c)] for p,pw,c,_,_ in s.lights]); blob=bytearray(); tris=0
        def put(a):
            while len(blob)%4: blob.append(0)
            o=len(blob); blob.extend(a.tobytes()); return [o,int(a.size)]
        def geom(o,mats,kind):
            nonlocal tris
            me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); tl=np.zeros(nt*3,'i4'); me.loop_triangles.foreach_get('loops',tl); tm=np.zeros(nt,'i4'); me.loop_triangles.foreach_get('material_index',tm)
            vi=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); co=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
            no=np.array([c.vector[:] for c in me.corner_normals],'f4'); u0=np.zeros(len(me.loops)*2,'f4'); me.uv_layers['UV0'].data.foreach_get('uv',u0); u0=u0.reshape(-1,2)
            u1=None
            if kind=='lm': u1=np.zeros(len(me.loops)*2,'f4'); me.uv_layers['UV1'].data.foreach_get('uv',u1); u1=u1.reshape(-1,2)
            vc=None
            if kind=='vc': vc=np.zeros(len(me.vertices)*4,'f4'); me.color_attributes['L'].data.foreach_get('color',vc); vc=vc.reshape(-1,4)[:,:3]
            res=[]
            for k,m in enumerate(mats):
                l=tl.reshape(-1,3)[tm==k].ravel()
                if not len(l): continue
                P=co[vi[l]]; rec=[np.round(P*2000).astype('i4'),np.round(no[l]*120).astype('i4'),np.round(u0[l]*1024).astype('i4')]
                if u1 is not None: rec.append(np.round(u1[l]*32768).astype('i4'))
                key=np.concatenate(rec,1); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); order=np.argsort(first); rank=np.empty_like(order); rank[order]=np.arange(len(order)); idx=rank[inv]; first=first[order]; L=l[first]
                p=co[vi[L]]; lo=p.min(0); hi=p.max(0); ext=np.maximum(hi-lo,1e-5); q=np.round((p-lo)/ext*65535).astype('u2'); q=np.concatenate([q,np.zeros((len(q),1),'u2')],1)
                n=np.round(np.clip(no[L],-1,1)*127).astype('i1'); n=np.concatenate([n,np.zeros((len(n),1),'i1')],1)
                uu=u0[L]; uu=uu-np.floor(uu.min(0)); r=dict(mat=m,kind=kind,lo=lo.tolist(),ext=ext.tolist(),pos=put(q),nrm=put(n),uv=put(uu.astype('f2')),n=len(L))
                if u1 is not None: r['uv1']=put(np.round(np.clip(u1[L],0,1)*65535).astype('u2'))
                if vc is not None: c=np.sqrt(np.clip(vc[vi[L]]/RNG,0,1)); r['col']=put(np.concatenate([np.round(c*255).astype('u1'),np.full((len(L),1),255,'u1')],1))
                r['idx']=put(idx.astype('u2' if len(L)<65536 else 'u4')); r['i32']=len(L)>=65536; tris+=len(idx)//3; res.append(r)
            return res
        for kind,o,m in objs: head['meshes']+=geom(o,m,kind)
        for k,o,m,M in inst:
            g=geom(o,m,'inst'); tris+=(len(M)-1)*sum(x['idx'][1]//3 for x in g); head['inst'].append(dict(name=k,geo=g,m=put(M[:,:3,:].astype('f4')),count=len(M)))
        # collision
        cv=[];cs=[]
        for p,sf in s.cols:
            for f in p.f:
                for i in range(1,len(f)-1): cv+= [p.v[f[0]],p.v[f[i]],p.v[f[i+1]]]; cs.append(sf)
        cv=np.array(cv,'f4').reshape(-1,3); head['col']=dict(v=put(cv),s=put(np.array(cs,'u1')),n=len(cs))
        # probe volume: candle light arriving at each point, with its main direction
        tris_all=[];vv=[];n=0
        for p in s.parts:
            if p.light=='lm': vv.append(p.v); tris_all+=[tuple(i+n for i in f) for f in p.f]; n+=len(p.v)
        V_=np.concatenate(vv); bv=BVHTree.FromPolygons([Vector(q) for q in V_],tris_all); lo,hi=(V_.min(0),V_.max(0)) if bounds is None else map(np.array,bounds); dim=np.clip(np.ceil((hi-lo)/probe).astype(int)+1,2,40); 
        A=np.zeros((*dim[::-1],4),'f4');D=np.zeros((*dim[::-1],4),'f4'); step=(hi-lo)/(dim-1)
        Lp=np.array([l[0] for l in s.lights]).reshape(-1,3); Lc=np.array([np.array(l[2])*l[1] for l in s.lights]).reshape(-1,3)
        for iz in range(dim[2]):
            for iy in range(dim[1]):
                for ix in range(dim[0]):
                    q=lo+step*[ix,iy,iz]; d=Lp-q; r2=(d**2).sum(1)+.15; I=Lc/r2[:,None]/ (4*math.pi*math.pi); lum=I.max(1); o=np.argsort(-lum)[:14]; tot=np.zeros(3); dr=np.zeros(3)
                    for i in o:
                        r=math.sqrt(r2[i]); dv=d[i]/r; h=bv.ray_cast(Vector(q),Vector(dv),r-.25)
                        vis=1 if h[0] is None else .18; tot+=I[i]*vis; dr+=dv*lum[i]*vis
                    A[iz,iy,ix,:3]=tot; m=np.linalg.norm(dr); D[iz,iy,ix,:3]=dr/(lum[o].sum()+1e-9) if m>0 else 0
        head['probe']=dict(dim=[int(x) for x in dim],lo=lo.tolist(),hi=hi.tolist(),a=put(np.round(np.sqrt(np.clip(A/RNG,0,1))*255).astype('u1')),d=put(np.round((np.clip(D,-1,1)*.5+.5)*255).astype('u1')))
        j=json.dumps(head,separators=(',',':')).encode(); j+=b' '*((4-len(j)%4)%4); raw=struct.pack('<II',0x4B4F4F52,len(j))+j+bytes(blob); open(OUT+s.name+'.bin','wb').write(gzip.compress(raw,9))
        if hasattr(s,'lmimg'):
            from PIL import Image
            a=np.sqrt(np.clip(s.lmimg/RNG,0,1)); a=a[::-1]; dn=(rng(5).random(a.shape)-.5)/255; Image.fromarray(np.round(np.clip(a+dn,0,1)*255).astype('u1')).save(OUT+s.name+'.webp',quality=90,method=6)
        print(s.name,'tris',tris,'bin',os.path.getsize(OUT+s.name+'.bin')//1024,'KB','lm',os.path.getsize(OUT+s.name+'.webp')//1024 if hasattr(s,'lmimg') else 0,'KB','cols',len(cs),'lights',len(s.lights),'probe',dim,'time',round(time.time()-s.t0),'s')
def denoise(a):
    """edge-aware clean-up of bake noise; uses Intel's denoiser when Blender exposes it"""
    try: return _oidn(a)
    except Exception as e: print('denoise fallback',e)
    from scipy.ndimage import median_filter
    return np.stack([median_filter(a[...,i],3) for i in range(3)],-1)
def _oidn(a):
    """Intel Open Image Denoise (Apache-2.0), using the copy that ships inside Blender."""
    import ctypes as C, glob
    lib=C.CDLL(glob.glob(os.path.join(os.path.dirname(bpy.__file__),'lib','libOpenImageDenoise.so*'))[0]); P=C.c_void_p
    lib.oidnNewDevice.restype=P; lib.oidnNewDevice.argtypes=[C.c_int]; lib.oidnCommitDevice.argtypes=[P]; lib.oidnNewFilter.restype=P; lib.oidnNewFilter.argtypes=[P,C.c_char_p]
    lib.oidnSetSharedFilterImage.argtypes=[P,C.c_char_p,P,C.c_int]+[C.c_size_t]*5; lib.oidnCommitFilter.argtypes=[P]; lib.oidnExecuteFilter.argtypes=[P]; lib.oidnGetDeviceError.argtypes=[P,C.POINTER(C.c_char_p)]; lib.oidnGetDeviceError.restype=C.c_int
    d=lib.oidnNewDevice(0); lib.oidnCommitDevice(d); a=np.ascontiguousarray(a,'f4'); o=np.zeros_like(a); h,w,_=a.shape
    f=lib.oidnNewFilter(d,b'RTLightmap')
    for n,x in ((b'color',a),(b'output',o)): lib.oidnSetSharedFilterImage(f,n,x.ctypes.data,3,w,h,0,0,0)
    lib.oidnCommitFilter(f); lib.oidnExecuteFilter(f); e=C.c_char_p(); c=lib.oidnGetDeviceError(d,C.byref(e))
    if c: raise RuntimeError(e.value)
    return o

# ---------- lettering: chalk and paint strokes ----------
_ST={'A':[[(0,0),(.5,1),(1,0)],[(.2,.4),(.8,.4)]],'B':[[(0,0),(0,1),(.7,1),(.85,.78),(.7,.54),(0,.54)],[(.7,.54),(.95,.28),(.75,0),(0,0)]],'C':[[(.95,.85),(.6,1),(.2,.9),(0,.5),(.2,.1),(.6,0),(.95,.15)]],'D':[[(0,0),(0,1),(.6,.95),(.95,.5),(.6,.05),(0,0)]],'E':[[(.9,1),(0,1),(0,0),(.9,0)],[(0,.52),(.7,.52)]],'F':[[(.9,1),(0,1),(0,0)],[(0,.52),(.7,.52)]],'G':[[(.95,.85),(.6,1),(.2,.9),(0,.5),(.2,.1),(.6,0),(.95,.15),(.95,.45),(.6,.45)]],'H':[[(0,0),(0,1)],[(.9,0),(.9,1)],[(0,.5),(.9,.5)]],'I':[[(.15,0),(.15,1)]],'J':[[(.8,1),(.8,.22),(.5,0),(.1,.16)]],'X':[[(0,0),(.9,1)],[(0,1),(.9,0)]],'Z':[[(0,1),(.9,1),(0,0),(.9,0)]],'K':[[(0,0),(0,1)],[(.9,1),(0,.45),(.9,0)]],'L':[[(0,1),(0,0),(.8,0)]],'M':[[(0,0),(.08,1),(.55,.3),(1.02,1),(1.1,0)]],'N':[[(0,0),(0,1),(.9,0),(.9,1)]],'O':[[(.5,1),(.1,.8),(0,.5),(.1,.2),(.5,0),(.9,.2),(1,.5),(.9,.8),(.5,1)]],'P':[[(0,0),(0,1),(.7,1),(.9,.75),(.7,.48),(0,.48)]],'R':[[(0,0),(0,1),(.7,1),(.9,.75),(.7,.5),(0,.5)],[(.4,.5),(.95,0)]],'S':[[(.9,.88),(.5,1),(.1,.82),(.2,.58),(.8,.42),(.92,.18),(.5,0),(.05,.12)]],'T':[[(0,1),(1,1)],[(.5,1),(.5,0)]],'U':[[(0,1),(0,.25),(.3,0),(.65,0),(.92,.25),(.92,1)]],'V':[[(0,1),(.5,0),(1,1)]],'W':[[(0,1),(.25,0),(.55,.7),(.85,0),(1.1,1)]],'Y':[[(0,1),(.5,.5),(1,1)],[(.5,.5),(.5,0)]],'-':[[(.1,.45),(.7,.45)]],'.':[[(.1,.0),(.16,.05)]],',':[[(.12,.05),(.02,-.15)]],"'":[[(.1,1),(.05,.8)]]}
def text(s,h=.2,mat='linen',w=.10,seed=1,wob=.03,light='vc'):
    """hand-drawn capitals in the x-z plane, facing -y, origin at the left of the baseline"""
    g=rng(seed); x=0; out=[]
    for ch in s:
        if ch==' ': x+=h*.55; continue
        L=_ST[ch]; wd=max(p[0] for q in L for p in q)
        for q in L:
            pts=[np.array([x+p[0]*h*.62+g.normal()*wob*h,0,p[1]*h+g.normal()*wob*h]) for p in q]
            for a,b in zip(pts[:-1],pts[1:]):
                d=b-a; ln=np.linalg.norm(d)+1e-6; n=np.array([-d[2],0,d[0]])/ln*h*w*.5; e=d/ln*h*w*.35; out.append(Part([a-n-e,b-n+e,b+n+e,a+n-e],[(0,1,2,3)],None,mat,False,light))
        x+=wd*h*.62+h*.26
    return merge(out),x
def star(R=.3,r=.13,n=5,d=.04,mat='gilt',light='vc'):
    a=np.arange(2*n)*math.pi/n+math.pi/2; rr=np.where(np.arange(2*n)%2==0,R,r); v=[(q*math.cos(t),0,q*math.sin(t)) for q,t in zip(rr,a)]+[(0,-d,0),(0,d,0)]; m=2*n; f=[]
    for i in range(m): j=(i+1)%m; f+=[(i,j,m),(j,i,m+1)]
    return Part(v,f,None,mat,False,light)
def vault(w,zs,h,y0,y1,nu,nv,t0=0.0,t1=1.0,mat='shell',rs=.055,sub=(2,3),ribs=None,ribmat='ironrib',rib=.34):
    """iron barrel vault along y: half width w, springing at zs, rise h. Returns (visible parts, collision part)"""
    def fn(u,v): t=math.pi*(t0+(t1-t0)*v); return np.array([w*math.cos(t),y0+(y1-y0)*u,zs+h*math.sin(t)])
    def nr(u,v): t=math.pi*(t0+(t1-t0)*v); n=np.array([-math.cos(t)*h,0,-math.sin(t)*w]); return n/np.linalg.norm(n)
    P=plates(fn,nr,nu,nv,sub,mat=mat,thick=.05,rs=rs); P.append(surface(lambda u,v:fn(u,v)-nr(u,v)*.12,1,30,'black',True,'none'))
    for y in(ribs or []):
        u=(y-y0)/(y1-y0); vs=np.linspace(.0,1,25); vv=[];ff=[]; S_=[(-.13,.0),(-.13,-.06),(-.04,-.09),(-.04,-rib),(-.15,-rib-.03),(-.15,-rib-.09),(.15,-rib-.09),(.15,-rib-.03),(.04,-rib),(.04,-.09),(.13,-.06),(.13,0)]; m=len(S_)
        for v_ in vs: q=fn(u,v_); n=nr(u,v_); vv+=[q+np.array([0,a,0])-n*b for a,b in S_]
        for i in range(len(vs)-1):
            for j in range(m): k=(j+1)%m; ff.append((i*m+j,(i+1)*m+j,(i+1)*m+k,i*m+k))
        P.append(Part(vv,ff,None,ribmat,False,'lm')); P.append(merge([rivet(fn(u,v_)+np.array([0,s,0])+nr(u,v_)*(rib+.09),nr(u,v_),.045) for v_ in np.linspace(.02,.98,26) for s in(-.10,.10)]))
    return P,surface(fn,1,30)
def ringlight(r,c,tiers,pw=30,mat='brass',seed=1,chain=None,flame=1.15,every=3):
    """a candle chandelier: tiers of (radius, height, candles)"""
    c=np.array(c,float); g=rng(seed); ps=[]
    for R,z,n in tiers:
        ps+=[tube([(R*math.cos(a),R*math.sin(a),z) for a in np.linspace(0,TAU,max(14,n)+1)[:-1]],.035,6,mat,True)]
        for k in range(6): a=TAU*k/6; ps.append(tube([(0,0,z+.25+.1*R),(R*.55*math.cos(a),R*.55*math.sin(a),z-.10),(R*math.cos(a),R*math.sin(a),z)],.016,5,mat))
        for k in range(n):
            a=TAU*(k+.5)/n; q=np.array([R*math.cos(a),R*math.sin(a),z]); h=.16+.08*g.random(); ps.append(lathe([(0,.02),(.05,.03),(.07,.07),(.055,.075),(.02,.05)],8,mat).xf(None,q)); ps.append(lathe([(.024,.05),(.024,.05+h),(0,.05+h)],6,'candle').xf(None,q)); r.flame(c+q+[0,0,.09+h],flame*(.85+.3*g.random()),pw if k%every==0 else None)
    zt=max(t[1] for t in tiers); zb=min(t[1] for t in tiers); ps+=[lathe([(0,zb-.45),(.05,zb-.40),(.12,zb-.25),(.06,zb-.12),(.10,zb),(.05,zb+.2),(.05,zt),(.14,zt+.15),(.05,zt+.35),(.0,zt+.4)],14,mat)]
    r.add(ps,t=c); r.add(tube([c+[0,0,zt+.35],c+[0,0,chain or zt+3]],.02,5,'ironrib'))
