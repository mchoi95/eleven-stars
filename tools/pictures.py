"""The outside, as seen through a pinhole; Linnet's crayon drawings; the sky for the last scene. usage: pictures.py HDRDIR [names]"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,map_coordinates
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/assets/tex/'); D=sys.argv[1] if len(sys.argv)>1 else ''; ONLY=sys.argv[2:]
def rd(p):
    f=open(p,'rb')
    while f.readline().strip()!=b'': pass
    d=f.readline().split(); H,W=int(d[1]),int(d[3]); data=f.read(); out=np.zeros((H,W,4),'u1'); i=0; A=np.frombuffer(data,'u1')
    for y in range(H):
        i+=4
        for c in range(4):
            x=0; row=out[y,:,c]
            while x<W:
                n=data[i]; i+=1
                if n>128: row[x:x+n-128]=data[i]; i+=1; x+=n-128
                else: row[x:x+n]=A[i:i+n]; i+=n; x+=n
    return out[...,:3].astype('f4')*np.exp2(out[...,3:].astype('f4')-136)
def crop(c,az,wid,lo,hi,W,H):
    h,w,_=c.shape; xs=((az-wid/2+(np.arange(W)+.5)/W*wid)*w)%w; el=hi-(np.arange(H)+.5)/H*(hi-lo); ys=(.5-el/math.pi)*h; X,Y=np.meshgrid(xs,ys); return np.stack([map_coordinates(c[...,k],[Y,X],order=1,mode='wrap') for k in range(3)],-1)
tone=lambda x:(x*(1+x/9))/(1+x)
def pinhole():
    c=rd(D+'/meadow_2.hdr'); W,H=2048,1280; x=crop(c,.985,2/TAU,-.33,.92,W,H); x*=.50/np.median(x); x=tone(x)*1.25; l=x.mean(-1,keepdims=True); x=np.clip(l+(x-l)*1.6,0,1)
    x=np.stack([gaussian_filter(x[...,k],1.6) for k in range(3)],-1); save(x,'pinhole',88)
def save(x,n,q=86): Image.fromarray((np.sqrt(np.clip(x,0,1))*255+.5).astype('u1')).save(OUT+n+'.webp',quality=q,method=6)
TAU=2*math.pi
def drawings():
    S=640; R=np.random.default_rng(12); sheet=Image.new('RGB',(S*3,S*2))
    def grain(seed): r=np.random.default_rng(seed); return gaussian_filter(r.random((S,S)),.8)
    class Page:
        def __init__(s,k): s.k=k; t=gaussian_filter(np.random.default_rng(k).normal(size=(S,S)),30); t/=t.std(); s.a=np.ones((S,S,3))*np.array([.86,.80,.66])*(1+.03*t[...,None]); s.n=0
        def ink(s,pts_list,col,w=9,al=.86):
            m=Image.new('L',(S,S)); d=ImageDraw.Draw(m)
            for pts in pts_list:
                p=[(x*S+R.normal()*2,(1-y)*S+R.normal()*2) for x,y in pts]; d.line(p,fill=255,width=w,joint='curve')
            s.n+=1; g=grain(s.k*50+s.n); g=(g-g.mean())/g.std(); a=np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)),'f4')/255*np.clip(.72+.55*g,0,1)*al*1.3; a=np.clip(a,0,.96); s.a=s.a*(1-a[...,None])+np.array(col)*a[...,None]
        def scrib(s,cx,cy,rx,ry,col,n=60,w=8,al=.8):
            p=[]
            for i in range(n): a=i*2.39996; r=math.sqrt((i+.5)/n); p.append((cx+rx*r*math.cos(a)+R.normal()*.006,cy+ry*r*math.sin(a)+R.normal()*.006))
            # back and forth hatching looks more like a child's hand than a spiral
            h=[]; 
            for i in range(n): t=i/(n-1)*2-1; half=math.sqrt(max(0,1-t*t)); q=half*(1 if i%2 else -1); h.append((cx+rx*(q*.94+t*.2)+R.normal()*.006,cy+ry*(t*.94)+R.normal()*.006))
            s.ink([h],col,w,al)
        def hatch(s,x0,y0,x1,y1,col,n=40,w=9,al=.75):
            s.ink([[(x0+(R.random()*.03 if i%2 else (x1-x0)-R.random()*.03),y0+(y1-y0)*i/(n-1)) for i in range(n)]],col,w,al)
        def circ(s,cx,cy,r,col,w=7): s.ink([[(cx+r*math.cos(a),cy+r*math.sin(a)*1.02) for a in np.linspace(0,TAU*1.05,26)]],col,w)
    G1,G2=(.10,.30,.07),(.20,.42,.10); BR=(.22,.11,.045); BL=(.10,.28,.62); BK=(.04,.035,.04); RD=(.60,.06,.035); YE=(.85,.58,.08); SK=(.70,.42,.26)
    P=[Page(i) for i in range(6)]
    # 1: what she saw: everything hanging from the top
    p=P[0]; p.hatch(.05,.04,.95,.46,BL,26,10,.6); p.hatch(.04,.86,.96,.97,G2,14,11)
    for x,h,s in((.24,.46,1.),(.55,.36,1.25),(.82,.52,.8)): p.ink([[(x-.012,.90),(x-.01,h+.05)],[(x+.016,.90),(x+.012,h+.05)]],BR,12); p.scrib(x,h,.115*s,.15*s,G1,34,9); p.scrib(x+.02,h+.03,.09*s,.11*s,G2,22,7,.6)
    # 2: the tall thing, very big
    p=P[1]; p.hatch(.05,.90,.95,.98,G2,9,11); p.ink([[(.46,.94),(.45,.52)],[(.50,.94),(.50,.5)],[(.54,.94),(.55,.52)]],BR,17); p.ink([[(.5,.66),(.30,.50)],[(.5,.62),(.72,.46)]],BR,11); p.scrib(.5,.30,.34,.24,G1,46,11); p.scrib(.44,.32,.26,.17,G2,34,9,.65)
    for x,y in((.12,.4),(.18,.33),(.86,.36),(.90,.44)): p.ink([[(x-.035,y-.012),(x-.012,y+.012),(x,y),(x+.012,y+.012),(x+.035,y-.012)]],BK,5)
    # 3: how to say good night. one, two.
    p=P[2]; 
    for cx in(.27,.73):
        p.ink([[(cx-.085,.58),(cx-.085,.80),(cx+.085,.80),(cx+.085,.58),(cx-.085,.58)],[(cx-.05,.80),(cx-.03,.86),(cx+.03,.86),(cx+.05,.80)],[(cx-.045,.87),(cx-.02,.93),(cx+.02,.93),(cx+.045,.87)]],BK,8); p.scrib(cx,.69,.05,.075,YE,18,9)
        p.scrib(cx+.01,.44,.075,.07,SK,18,9); p.ink([[(cx-.055+.035*k,.47),(cx-.075+.047*k,.60-.01*abs(k-1.5))] for k in range(4)]+[[(cx+.075,.43),(cx+.13,.50)]],SK,13)
    p.ink([[(.24,.20),(.275,.25),(.275,.10)]],RD,11); p.ink([[(.68,.21),(.72,.25),(.765,.215),(.75,.17),(.68,.105),(.78,.105)]],RD,11)
    # 4: papa and me, and the candle
    p=P[3]; p.hatch(.06,.05,.94,.12,BR,7,9)
    p.ink([[(.34,.13),(.36,.44)],[(.45,.13),(.43,.44)]],BK,15); p.scrib(.395,.50,.085,.16,BK,30,10); p.circ(.395,.74,.07,BK,6); p.ink([[(.33,.80),(.33,.92),(.46,.92),(.46,.80),(.29,.80),(.50,.80)]],BK,9); p.ink([[(.36,.70),(.395,.68),(.43,.70)]],RD,5)
    p.ink([[(.625,.13),(.63,.28)],[(.69,.13),(.685,.28)]],SK,8); p.ink([[(.655,.50),(.57,.27),(.745,.27),(.655,.50)]],RD,9); p.scrib(.655,.34,.06,.06,RD,16,8); p.circ(.655,.565,.052,BK,6); p.ink([[(.62,.60),(.60,.52)],[(.69,.60),(.71,.52)]],BR,8); p.ink([[(.635,.553),(.655,.54),(.675,.553)]],RD,4)
    p.ink([[(.47,.50),(.60,.40)]],BK,8); p.ink([[(.71,.42),(.82,.46)]],SK,7); p.ink([[(.83,.40),(.83,.56)]],(.8,.7,.5),14); p.scrib(.83,.62,.022,.045,YE,10,6)
    # 5: the lid
    p=P[4]; p.ink([[(.08,.22)]+[(.5-.42*math.cos(a),.22+.5*math.sin(a)) for a in np.linspace(0,math.pi,24)]+[(.08,.22)]],BK,12); 
    for i in range(9): x=.18+.08*i; h=.10+.06*R.random(); p.ink([[(x-.03,.22),(x-.03,.22+h),(x,.27+h),(x+.03,.22+h),(x+.03,.22)]],BK,6); p.scrib(x,.26,.008,.012,YE,5,5)
    p.hatch(.04,.80,.96,.97,BL,18,10,.6); p.scrib(.80,.90,.06,.06,YE,16,8); p.ink([[(.5,.72),(.5,.80)],[(.44,.78),(.5,.72),(.56,.78)]],RD,9)
    # 6: many birds
    p=P[5]; p.hatch(.04,.04,.96,.60,BL,34,10,.5)
    for i in range(13): x,y,s=.12+.76*R.random(),.14+.70*R.random(),.7+.8*R.random(); p.ink([[(x-.055*s,y+.018*s),(x-.022*s,y-.018*s),(x,y+.006),(x+.022*s,y-.018*s),(x+.055*s,y+.018*s)]],BK,6)
    for i,q in enumerate(P): im=Image.fromarray((np.clip(q.a,0,1)**(1/2.2)*255).astype('u1')); sheet.paste(im,((i%3)*S,(i//3)*S))
    sheet.save(OUT+'drawings.webp',quality=84,method=6)
for n,f in dict(pinhole=pinhole,drawings=drawings).items():
    if not ONLY or n in ONLY: f(); print(n,os.path.getsize(OUT+n+'.webp')//1024,'KB')
