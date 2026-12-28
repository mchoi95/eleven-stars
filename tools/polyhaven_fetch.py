import json,sys,os,subprocess,concurrent.futures as cf
S=os.environ.get('PH','ph/')  # where the downloads go
def curl(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p) and os.path.getsize(p)>0: return True
    for _ in range(3):
        if subprocess.run(['curl','-s','-f','-A','asset-fetch/1.0',u,'-o',p]).returncode==0: return True
    return False
def files(n):
    p=S+'files/'+n+'.json'
    return json.load(open(p)) if curl('https://api.polyhaven.com/files/'+n,p) else None
def tex(n,maps=('Diffuse',),res='1k'):
    f=files(n)
    if not f: return n+' MISSING'
    for m in maps:
        k=next((k for k in f if k.lower()==m.lower()),None)
        if not k: print(n,'no',m,list(f)); continue
        curl(f[k][res]['jpg']['url'],S+f'tex/{n}/{m.lower()}.jpg')
    return n
def model(n,res='1k'):
    f=files(n); 
    if not f or 'gltf' not in f: return n+' MISSING'
    g=f['gltf'][res]['gltf']; d=S+f'mod/{n}/'
    curl(g['url'],d+n+'.gltf')
    for k,v in g['include'].items(): curl(v['url'],d+k)
    return n
def hdri(n,res='2k'):
    f=files(n); curl(f['hdri'][res]['hdr']['url'],S+f'hdr/{n}.hdr'); return n
if __name__=='__main__':
    kind=sys.argv[1]; names=sys.argv[2].split(); a=sys.argv[3:] 
    fn={'tex':lambda n:tex(n,tuple(a[0].split(',')) if a else ('Diffuse',)),'model':model,'hdri':lambda n:hdri(n,a[0] if a else '1k')}[kind]
    with cf.ThreadPoolExecutor(8) as ex: r=list(ex.map(fn,names))
    print([x for x in r if 'MISSING' in x] or 'ok',len(r))
