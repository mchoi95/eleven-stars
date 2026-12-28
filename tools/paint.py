"""Paints the theatre's backdrop: the play about a girl who climbs. Everything here is drawn by this script."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
W,H=1536,846; R=np.random.default_rng(4)
yy,xx=np.mgrid[0:H,0:W].astype('f4'); u=xx/W; v=1-yy/H
def noise(sx,sy,seed): r=np.random.default_rng(seed).normal(size=(H,W)); r=gaussian_filter(r,(sy,sx)); return (r-r.mean())/r.std()
# a night sky in big swirling strokes around each star
ST=[(.50,.715,1.7),(.34,.845,1.),(.64,.90,1.05),(.435,.955,.8),(.745,.675,.95),(.215,.665,.95),(.845,.40,.85),(.36,.525,1.),(.70,.45,.8),(.165,.91,.85),(.487,.37,1.15)]
fx=np.ones_like(u)*.6; fy=.25*np.sin(u*7+v*3)
for x,y,s in ST:
    dx,dy=(u-x)*W/H,(v-y); d=np.hypot(dx,dy)+1e-4; k=np.exp(-(d/(.12*s))**2)*3.2; fx+=-dy/d*k; fy+=dx/d*k
n=np.random.default_rng(1).random((H,W)).astype('f4'); n=gaussian_filter(n,1.1); m=np.hypot(fx,fy)+1e-4; fx/=m; fy/=m; acc=np.zeros_like(n); 
for i in range(-16,17):
    acc+=map_coordinates(n,[yy-fy*i*1.6,xx+fx*i*1.6],order=1,mode='reflect')
acc=(acc-acc.mean())/acc.std(); big=noise(60,26,5)
deep=np.array([.012,.022,.060]); mid=np.array([.030,.075,.150]); teal=np.array([.045,.16,.19]); t=np.clip(.45-.45*v+.10*big,0,1)[...,None]
c=deep*(1-t)+mid*t; c=c+teal*np.clip(.18*acc+.10*big,0,.6)[...,None]*.7; c*=(1+.22*acc[...,None])
for x,y,s in ST:
    d=np.hypot((u-x)*W/H,v-y); ring=np.exp(-((d-.055*s)/.012)**2)*.5+np.exp(-((d-.092*s)/.011)**2)*.28+np.exp(-(d/(.05*s))**2)*.75; c+=ring[...,None]*np.array([.30,.24,.09])*(.8+.25*acc[...,None])
im=Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype('u1')).resize((W*2,H*2),Image.BICUBIC); d=ImageDraw.Draw(im); P=lambda x,y:(x*W*2,(1-y)*H*2); g8=lambda r,g,b:tuple(int(255*max(0,q)**(1/2.2)) for q in(r,g,b))
def star(x,y,s,rot=0):
    for k,(rr,col) in enumerate(((1,(.62,.42,.12)),(.80,(.86,.64,.24)))):
        pts=[]
        for i in range(10): a=math.pi/2+i*math.pi/5+rot; q=(s*(.030 if i%2==0 else .0125))*rr; pts.append(P(x+q*math.cos(a)*H/W,y+q*math.sin(a)))
        d.polygon(pts,fill=g8(*col))
for i,(x,y,s) in enumerate(ST): star(x,y,s,(i%3-1)*.12)
# clouds: rows of scalloped, outlined shapes, like cut paper
def cloudrow(y,h,col,edge,seed,n=9):
    g=np.random.default_rng(seed)
    for k in range(n):
        x=(k+.5)/n+g.normal()*.02
        for j in range(6): cx=x+(j-2.5)*.021; r=.030*(1-.10*abs(j-2.5)*1.3)*h; a=P(cx-r,y+r*W/H*1.15); b=P(cx+r,y-r*W/H*.7); d.ellipse([a[0],a[1],b[0],b[1]],fill=g8(*col),outline=g8(*edge),width=5)
    a,b=P(0,y),P(1,-.02); d.rectangle([a[0],a[1],b[0],b[1]],fill=g8(*col))
cloudrow(.235,1.25,(.055,.095,.14),(.16,.20,.22),2); cloudrow(.175,1.15,(.035,.062,.10),(.12,.15,.17),3,10)
# the city, with its little windows
g=np.random.default_rng(8)
for lay,(base,hh,col) in enumerate(((.17,.12,(.026,.030,.044)),(.115,.12,(.014,.015,.022)))):
    x=-.02
    while x<1.02:
        w=.028+.03*g.random(); h=base+hh*g.random()*.6; d.polygon([P(x,0),P(x,h),P(x+w/2,h+.035+.02*g.random()),P(x+w,h),P(x+w,0)],fill=g8(*col))
        if g.random()<.6: q=x+w*.7; d.rectangle([*P(q,h+.06),*P(q+.006,h)],fill=g8(*col))
        for a in np.arange(x+.007,x+w-.006,.0095):
            for b in np.arange(.012,h-.012,.026):
                if g.random()<.30: d.rectangle([*P(a,b+.013),*P(a+.0048,b)],fill=g8(.80,.46,.13))
        x+=w*1.02
# the girl who climbs: a long ladder and a red coat
bx,by,tx,ty=.655,.13,.520,.665; dx,dy=(tx-bx),(ty-by); L=math.hypot(dx*W,dy*H); nx,ny=-dy*H/L,dx*W/L; q=.0085
def off(t,s): return P(bx+dx*t+s*q*(ny*-1)*0+s*q*abs(nx),by+dy*t+s*q*ny*.0)
for s in(-1,1): d.line([off(0,s),off(1,s)],fill=g8(.42,.27,.12),width=9)
for i in range(34): t=.01+i/34; d.line([off(t,-1),off(t,1)],fill=g8(.52,.35,.16),width=7)
def G(t,s=1.):
    x,y=bx+dx*t,by+dy*t; k=s; A=lambda a,b:P(x+a*k*H/W,y+b*k)
    d.polygon([A(-.022,.0),A(.026,-.006),A(.012,.062),A(-.010,.062)],fill=g8(.50,.050,.030)); d.polygon([A(-.022,.0),A(.004,-.003),A(.0,.062),A(-.010,.062)],fill=g8(.33,.030,.022)); d.line([A(-.006,.004),A(-.010,-.034)],fill=g8(.02,.02,.03),width=13); d.line([A(.012,.0),A(.016,-.022),A(.004,-.040)],fill=g8(.02,.02,.03),width=13); d.line([A(.006,.056),A(.012,.080),A(.002,.104)],fill=g8(.50,.050,.030),width=15); d.line([A(-.006,.054),A(-.016,.076),A(-.012,.092)],fill=g8(.33,.030,.022),width=15); a,b=A(-.0165,.096),A(.0135,.062); d.ellipse([a[0],a[1],b[0],b[1]],fill=g8(.55,.33,.20)); a,b=A(-.0195,.101),A(.0135,.072); d.pieslice([a[0],a[1],b[0],b[1]],150,390,fill=g8(.055,.025,.015)); d.line([A(-.016,.080),A(-.034,.066),A(-.030,.050)],fill=g8(.055,.025,.015),width=14)
G(.66,1.15)
im=im.resize((W,H),Image.LANCZOS); a=(np.asarray(im,'f4')/255)**2.2
# canvas weave, brush relief, folds, wear
weave=1+.05*np.sin(xx*2.1)*np.sin(yy*2.1); a*=weave[...,None]*(1+.10*noise(5,1.2,12)[...,None]); a*=(1-.10*np.exp(-((np.abs((u*4)%1-.5))/.012)**2))[...,None]; w=np.clip(noise(26,40,9)*.5-.75,0,1)[...,None]; a=a*(1-w*.55)+np.array([.10,.085,.065])*w*.55
Image.fromarray((np.clip(a*1.25,0,1)**(1/2.2)*255+.5).astype('u1')).save('/home/user/eleven-stars/public/assets/tex/backdrop.webp',quality=84,method=6)
