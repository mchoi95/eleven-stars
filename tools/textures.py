"""Turns Poly Haven scans (CC0) into the game's surfaces: one colour map, one bump+roughness map each."""
import os,sys,json,subprocess,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); S=os.environ.get('PH','/tmp/claude-0/s/826179941894/scratchpad/ph/'); O=ROOT+'/public/assets/tex/'; os.makedirs(O,exist_ok=True)
sys.path.insert(0,os.path.dirname(S.rstrip('/'))+'/tools'); import phfetch
# name: (scan, metres per repeat, tint, metal, roughness multiplier, size, extras)
M={
 'shell':('metal_plate_02',3.0,(1,1,1),.55,.8,1024,{'mix':'green_metal_rust'}),
 'shellblue':('metal_plate_02',3.0,(1,1,1),.4,.85,1024,{'mix':'blue_metal_plate'}),
 'ironrib':('rust_coarse_01',1.4,(.42,.40,.40),.7,.8,512,{'sat':.45}),
 'copper':('rust_coarse_01',1.4,(1.75,1.25,.95),1,.55,512,{'sat':.8,'bright':1.6}),
 'brass':('metal_plate_02',.9,(1,1,1),1,.48,512,{'flat':(.80,.56,.24),'keep':.35}),
 'gilt':('damaged_plaster',2.2,(1,1,1),1,.55,512,{'flat':(.83,.58,.25),'keep':.3}),
 'brick':('red_brick_03',1.9,(.62,.42,.38),0,1,1024,{}),
 'darkbrick':('brick_wall_10',2.4,(.75,.7,.7),0,1,1024,{}),
 'floor':('old_mosaic_floor',2.4,(.62,.58,.55),0,.62,1024,{}),
 'planks':('dark_wooden_planks',2.0,(.8,.68,.58),0,.85,1024,{}),
 'stage':('wood_floor_worn',2.4,(.42,.33,.27),0,.7,1024,{'sat':.8}),
 'parquet':('herringbone_parquet',1.6,(.50,.33,.22),0,.55,1024,{}),
 'panel':('dark_paneled_wood',2.4,(1.5,1.15,1.0),0,.7,1024,{}),
 'mahogany':('stained_pine',1.6,(.55,.42,.36),0,.55,512,{}),
 'scenery':('weathered_peeling_timber',2.2,(.85,.85,.85),0,1,1024,{}),
 'velvet':('velour_velvet',.6,(.42,.16,.15),0,1,512,{'cloth':1}),
 'velvetg':('velour_velvet',.6,(.05,.42,.26),0,1,512,{'cloth':1,'grey':1}),
 'damask':('floral_jacquard',1.1,(1.25,.62,.42),0,.9,1024,{'crop':1}),
 'plaster':('white_plaster_02',3.0,(1.12,1.06,.98),0,1,1024,{}),
 'peel':('damaged_plaster',3.2,(.82,.76,.72),0,1,1024,{}),
 'teal':('blue_plaster_weathered',2.6,(.42,.50,.48),0,1,1024,{}),
 'wallpaper':('decrepit_wallpaper',2.6,(.75,.48,.40),0,1,1024,{}),
 'checker':('checkered_pavement_tiles',2.4,(.85,.8,.76),0,.45,1024,{}),
 'slate':('roof_slates_02',2.6,(.42,.42,.48),0,.8,1024,{}),
 'leather':('brown_leather',.7,(.9,.8,.75),0,.8,512,{}),
 'wool':('poly_wool_herringbone',.35,(.30,.30,.36),0,1,512,{}),
 'linen':('rough_linen',.5,(.9,.9,.85),0,1,512,{'grey':1}),
 'turf':('leafy_grass',2.2,(.75,.95,.6),0,1,1024,{}),
}
FLAT={ # untextured, shaded entirely in code
 'candle':dict(color=[.86,.74,.52],rough=.42,wax=1), 'tallow':dict(color=[.88,.74,.48],rough=.25,wax=1), 'blackwax':dict(color=[.022,.018,.019],rough=.20,wax=2),
 'brassp':dict(color=[.78,.52,.20],rough=.30,metal=1), 'steel':dict(color=[.30,.30,.32],rough=.34,metal=1), 'copperp':dict(color=[.72,.33,.18],rough=.30,metal=1), 'bronze':dict(color=[.36,.27,.15],rough=.42,metal=1), 'felt':dict(color=[.52,.335,.235],rough=.9,pup=1), 'bead':dict(color=[.008,.007,.008],rough=.08), 'redwool':dict(color=[.30,.034,.022],rough=1,pup=2), 'navy':dict(color=[.040,.055,.095],rough=1,pup=1), 'trouser':dict(color=[.055,.045,.040],rough=1,pup=1), 'palewax':dict(color=[.66,.55,.40],rough=.30,wax=2), 'linenh':dict(color=[.62,.60,.56],rough=.7), 'leatherc':dict(color=[.20,.11,.055],rough=.8), 'moss':dict(color=[.10,.12,.055],rough=1,pup=1), 'grey':dict(color=[.42,.40,.38],rough=1,pup=1), 'ochre':dict(color=[.42,.24,.06],rough=1,pup=2), 'glovel':dict(color=[.16,.085,.045],rough=.62), 'vial':dict(color=[.05,.05,.05],rough=.05,special='vial'),
 'water':dict(color=[.01,.012,.015],rough=.02,special='water'), 'mirror':dict(color=[.7,.7,.7],rough=.05,metal=1,special='mirror'), 'glass':dict(color=[.5,.6,.55],rough=.05,special='glass'),
 'ember':dict(color=[.02,.01,.005],rough=1,emit=[1,.32,.06],emitBake=6), 'glow':dict(color=[.2,.12,.05],rough=1,emit=[1,.62,.26],emitBake=3), 'black':dict(color=[.006,.006,.007],rough=.9),
 'skin':dict(color=[.42,.26,.19],rough=.55,wax=3), 'hair':dict(color=[.05,.035,.03],rough=.5,pup=1), 'canvas':dict(color=[.5,.45,.38],rough=.95,special='canvas'), 'print':dict(color=[.5,.5,.5],rough=.9,special='print'),
}
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): a=np.clip(a,0,1); return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def load(n,m,s,crop=False):
    im=Image.open(S+f'tex/{n}/{m}.jpg').convert('RGB'); w,h=im.size
    return np.asarray(im.resize((s,s),Image.LANCZOS),'f4')/255
def tile_noise(s,seed,sc):
    r=np.random.default_rng(seed).normal(size=(s,s)); r=gaussian_filter(r,sc,mode='wrap'); return (r-r.min())/(r.max()-r.min())
if __name__=='__main__' and 'flat' in sys.argv:
    js=json.load(open(ROOT+'/src/materials.json')); js.update({k:dict(avg=d['color'],scale=1,**d) for k,d in FLAT.items()}); json.dump(js,open(ROOT+'/src/materials.json','w'),indent=0); print('flat ok'); sys.exit()
if __name__=='__main__':
    only=sys.argv[1:]; js={}
    for k,(n,sc,tint,metal,rm,sz,x) in M.items():
        phfetch.tex(n,('Diffuse','nor_gl','arm')); 
        if x.get('mix'): phfetch.tex(x['mix'],('Diffuse','nor_gl','arm'))
        a=lin(load(n,'diffuse',sz)); N=load(n,'nor_gl',sz); arm=load(n,'arm',sz); ro=arm[...,1]
        if x.get('grey'): a=np.repeat(a.mean(2,keepdims=True)/a.mean()*.5,3,2)
        if x.get('sat') is not None: g=a.mean(2,keepdims=True); a=g+(a-g)*x['sat']
        if x.get('bright'): a=a*x['bright']
        if x.get('flat'): g=a.mean(2,keepdims=True); a=np.array(x['flat'])*(1-x['keep']+x['keep']*np.clip(g/g.mean(),.1,1.8)); ro=ro*(.8+.4*(1-np.clip(g[...,0]/g.mean(),0,1.5)/1.5))
        if x.get('mix'):
            b=lin(load(x['mix'],'diffuse',sz)); rb=load(x['mix'],'arm',sz)[...,1]; m=tile_noise(sz,4,34)*.6+tile_noise(sz,5,7)*.4; m=np.clip((m-.40)*7,0,1)[...,None]
            col=np.array([.13,.30,.24]) if 'green' in x['mix'] else np.array([.08,.16,.30]); bb=b/b.mean((0,1))*col*.62; aa=a/a.mean((0,1))*np.array([.105,.085,.075])
            edge=np.exp(-((m-.5)/.22)**2)*np.array([.30,.13,.05])*.55; a=aa*(1-m)+bb*m+edge*.6; ro=ro*(1-m[...,0])+rb*m[...,0]*1.0; metal_=metal
        a=a*np.array(tint)*np.clip(arm[...,:1]*1.0,.25,1); 
        Image.fromarray((srgb(a)*255+.5).astype('u1')).save(O+k+'_c.webp',quality=82,method=6)
        nb=np.stack([N[...,0],N[...,1],np.clip(ro*rm,.04,1)],2); Image.fromarray((nb*255+.5).astype('u1')).save(O+k+'_n.webp',quality=84,method=6)
        js[k]=dict(tex=k,scale=sc,metal=metal,avg=[round(float(v),4) for v in a.mean((0,1))],src=[n]+([x['mix']] if x.get('mix') else [])); 
        if x.get('cloth'): js[k]['cloth']=1
        if k in('planks','stage','mahogany','panel') : js[k]['swap']=1 if k in('stage',) else 0
    for k,d in FLAT.items(): js[k]=dict(avg=d['color'],scale=1,**d)
    old=json.load(open(ROOT+'/src/materials.json')) if os.path.exists(ROOT+'/src/materials.json') else {}
    for k,v in old.items():
        if k.startswith('ph_'): js[k]=v
    json.dump(js,open(ROOT+'/src/materials.json','w'),indent=0); print(len(js),'materials',sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB')
