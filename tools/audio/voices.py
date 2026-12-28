"""Speaks every line in src/game/lines.json with the free Kokoro voices (Apache-2.0), then dresses each one for the place it's heard."""
import json,os,sys,numpy as np,sherpa_onnx,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); K='/tmp/claude-0/s/826179941894/scratchpad/audio_src/kokoro/'; K+=os.listdir(K)[0]+'/'; W='/tmp/claude-0/s/826179941894/scratchpad/voice/'; os.makedirs(W,exist_ok=True); O=ROOT+'/public/assets/vo/'; os.makedirs(O,exist_ok=True)
VO=dict(hanne=(23,1.02,0,1),teo=(23,1.0,4.2,1.13),mother=(21,1.0,0,1),chandler=(26,.80,-2.2,.95),elder=(20,.80,-1.0,1))   # speaker, speed, pitch (semitones), formant
ONLY=set(sys.argv[2:])
# lines a speech recogniser misheard: said in pieces, with a breath between, at their own speed
SLOW={'m9':(['Hanne?','How is Teo?'],.92,.42),'u1':(['That was my daughter\'s room.','Please, do not shoot in there.'],.80,.5),'c15':(['It does that.'],.72,0),'c4':(['Mend it, please.','All of you.','Gently.'],.78,.4),'e7':(['One.'],.85,0),'m10':(['Counts what?'],.88,0),'r10':(['Do goodnight.','Do it properly.'],.95,.3),'w5':(['The wall.','Shoot the iron.','Behind it.'],.98,.18)}
L=json.load(open(ROOT+'/src/game/lines.json')); part=sys.argv[1] if len(sys.argv)>1 else '0/1'; a,b=map(int,part.split('/'))
LEX=W+'lexicon.txt'; X={'answered':'ˈ ɑ ː n s ə d','candleworks':'k ˈ a n d ə l w ˌ ɜ ː k s',"daughter's":'d ˈ ɔ ː t ə z','hanne':'h ˈ a n ə',"how's":'h ˌ W z',"mum's":'m ˈ ʌ m z',"one's":'w ˈ ʌ n z','teo':'t ˈ A Q',"that's":'ð ˈ a t s',"what's":'w ˈ ɒ t s'}
if a==0 or not os.path.exists(LEX): open(LEX+str(a),'w').write(open(K+'lexicon-gb-en.txt').read().rstrip()+'\n'+'\n'.join(k+' '+v for k,v in X.items())+'\n'); os.replace(LEX+str(a),LEX)
t=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=K+'model.onnx',voices=K+'voices.bin',tokens=K+'tokens.txt',data_dir=K+'espeak-ng-data',dict_dir=K+'dict',lexicon=LEX),num_threads=2)))
def bp(x,lo,hi,sr): return sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x)
def verb(x,sr,T,mix,lo=300,hi=5000,seed=1,pre=.02):
    n=int(T*sr*1.3); r=np.random.default_rng(seed); ir=r.normal(size=n)*np.exp(-6.9*np.arange(n)/sr/T); ir=bp(ir,lo,hi,sr); ir/=np.sqrt((ir**2).sum()); ir=np.concatenate([np.zeros(int(pre*sr)),ir]); w=fftconvolve(x,ir)[:len(x)+int(T*sr)]; y=np.concatenate([x,np.zeros(int(T*sr))]); return y*(1-mix*.4)+w[:len(y)]*mix
rep={'love O':'love, O'}
for i,(k,(who,txt)) in enumerate(L.items()):
    if i%b!=a: continue
    if ONLY and k not in ONLY: continue
    sid,sp,st,fm=VO[who]; q=txt
    for x,y in rep.items(): q=q.replace(x,y)
    def one(q,sp):
        g=t.generate(q,sid=sid,speed=sp); x=np.array(g.samples,'f8'); e=np.where(np.abs(x)>.01)[0]; return x[max(e[0]-300,0):e[-1]+900],g.sample_rate
    if k in SLOW:
        bits,sp,gap=SLOW[k]; P=[one(b_,sp) for b_ in bits]; sr=P[0][1]; x=np.concatenate([y for p_ in P for y in(p_[0],np.zeros(int(gap*sr)))])
    else: x,sr=one(q,sp)
    if st or fm!=1:
        import pyworld as pw
        f0,tt=pw.harvest(x,sr); sg=pw.cheaptrick(x,f0,tt,sr); ap=pw.d4c(x,f0,tt,sr); n=sg.shape[1]; idx=np.clip(np.arange(n)/fm,0,n-1); j=idx.astype(int); f=idx-j; j1=np.minimum(j+1,n-1); sg=sg[:,j]*(1-f)+sg[:,j1]*f; ap=ap[:,j]*(1-f)+ap[:,j1]*f; x=pw.synthesize(f0*2**(st/12),np.ascontiguousarray(sg),np.ascontiguousarray(ap),sr)
    x=x/(np.abs(x).max()+1e-9); e=np.convolve(np.abs(x),np.ones(480)/480,'same'); on=np.where(e>.012)[0]; x=x[max(on[0]-400,0):on[-1]+1800]; x[:200]*=np.linspace(0,1,200); x[-900:]*=np.linspace(1,0,900)
    x=np.tanh(x*1.5)/np.tanh(1.5); sf.write(W+k+'_dry.wav',x,sr)
    if who=='chandler':
        if k in('c14','c15','c16','c17','c18','c9','c10','c11','c12','c13'): y=verb(x,sr,2.6,.34,120,4200,2)      # in the same room
        else: y=bp(x,260,3100,sr)*1.5; y=np.tanh(y*1.8)*.7; y=verb(y,sr,2.6,.40,220,2800,3,.06)                      # through brass speaking horns
    elif who=='mother' and k[0]=='m': y=bp(x,330,5200,sr)*1.25; y=verb(y,sr,1.1,.42,400,5000,4,.012); w=np.random.default_rng(i).normal(size=len(y)); w=bp(w,300,1400,sr)*(.5+.5*np.sin(np.arange(len(y))/sr*3+i)); y=y+w*.028   # through an iron hole, with wind
    elif k[0]=='e': y=x if k not in('e7','e8','e11') else verb(bp(x,300,5000,sr),sr,1.6,.4,300,4000,5)
    elif k[0]=='r': y=verb(x,sr,.35,.05,300,4000,6)
    else: y=x                                                                                                            # Hanne stays close and dry
    y=y/(np.abs(y).max()+1e-9)*.89; rms=np.sqrt((y[np.abs(y)>.02]**2).mean()); y=np.tanh(y*(.16/rms))*.95 if rms<.16 else y*(.17/rms); y=y/max(1,np.abs(y).max()/.97)
    sf.write(W+k+'.wav',y,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',W+k+'.wav','-ac','1','-b:a','64k',O+k+'.mp3'])
print('done',part,len(os.listdir(O)))
