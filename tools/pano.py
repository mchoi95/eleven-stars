import sys,numpy as np
from PIL import Image
def read(p):
    f=open(p,'rb'); 
    while f.readline().strip(): pass
    h=f.readline().split(); H,W=int(h[1]),int(h[3]); d=np.frombuffer(f.read(),np.uint8); o=np.zeros((H,W,4),np.uint8); i=0
    for y in range(H):
        i+=4
        for c in range(4):
            x=0
            while x<W:
                n=int(d[i]); i+=1
                if n>128: n-=128; o[y,x:x+n,c]=d[i]; i+=1
                else: o[y,x:x+n,c]=d[i:i+n]; i+=n
                x+=n
    return o[...,:3].astype('f4')*np.ldexp(1.,o[...,3:].astype(int)-136)
if __name__=='__main__':
    for p in sys.argv[2:]:
        a=read(p); n=p.split('/')[-1][:-4]; np.save(sys.argv[1]+n+'.npy',a.astype('f2')); print(n,a.shape,np.percentile(a.mean(2),[1,50,99,99.99]),a.max()); y,x=np.unravel_index(a.mean(2).argmax(),a.shape[:2]); print('sun az',x/a.shape[1]*360,'el',90-y/a.shape[0]*180,'col',a[y,x])
        H=a.shape[0]; c=a[int(H*(90-55)/180):int(H*(90+28)/180)]; k=.42/np.median(c); t=1-np.exp(-c*k); Image.fromarray((np.clip(t,0,1)**(1/2.2)*255).astype('u1')).resize((1900,int(1900*c.shape[0]/c.shape[1])),3).save(sys.argv[1]+n+'_p.jpg')
