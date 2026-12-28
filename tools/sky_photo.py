# sky photograph -> small web picture. stores sqrt(light/4), sun clipped (the game draws its own)
import sys,numpy as np
from PIL import Image
a=np.load(sys.argv[1]).astype('f4'); a=np.nan_to_num(a,posinf=60000); H,W=a.shape[:2]; c=a[0:int(H*(90+34)/180)]
k=1/np.median(a[int(H*.25):int(H*.45)].mean(2)); c=c*k*.55; print('scale',k*.55,c.shape)
c=np.sqrt(np.clip(c,0,4)/4); im=Image.fromarray((c*255+.5).astype('u1')); im.save(sys.argv[2],quality=84,method=6); import os; print(os.path.getsize(sys.argv[2])//1024,'KB')
