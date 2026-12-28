"""Eleven Stars: the score. One theme of eleven notes that never comes home, except twice: upside down, and at the very end.
usage: music.py cue [cue...]"""
from band import *
import subprocess, json
OUT='/home/user/eleven-stars/public/assets/music/'; os.makedirs(OUT,exist_ok=True)
PRE=.25
# the theme, as (note, beats), starting two beats before the bar
TH=[('A4',1),('A4',1),('D5',2),('C#5',1),('B4',2),('G4',1),('A4',2),('F#4',1),('B4',2),('A4',1),('E4',3)]
TM=[('A4',1),('A4',1),('D5',2),('C5',1),('A#4',2),('G4',1),('A4',2),('F4',1),('A#4',2),('A4',1),('E4',3)]
INV=[('A4',1),('A4',1),('E4',2),('F#4',1),('G4',2),('B4',1),('A4',2),('C#5',1),('G4',2),('A4',1),('D5',3)]   # upside down it resolves
CH={'D':['D','F#','A'],'G':['G','B','D'],'Em':['E','G','B'],'A':['A','C#','E'],'Asus':['A','D','E'],'A7':['A','C#','G'],'Bm':['B','D','F#'],'F#m':['F#','A','C#'],'Dm':['D','F','A'],'Gm':['G','A#','D'],'Bb':['A#','D','F'],'F':['F','A','C'],'C':['C','E','G'],'E7':['E','G#','D'],'Am':['A','C','E'],'Eb':['D#','G','A#'],'D/F#':['F#','A','D'],'Gm6':['G','A#','E'],'Bdim':['B','D','F'],'Dsus':['D','E','A'],'A7b9':['A#','C#','G']}
def pc(n): return n2m(n+'0')-12
def near(n,c): m=pc(n)%12; return m+12*round((c-m)/12)
def voic(ch,c): return sorted(near(n,c+i*3.6-3.6) for i,n in enumerate(CH[ch]))
def root(ch,c): return near(CH[ch][0] if ch!='A7b9' else 'A',c)
def norm(x,db=-3.): return x*(10**(db/20)/(np.abs(x).max()+1e-9))
def save(name,layers,L,once=False,br='88k'):
    pk=max(np.abs(sum(layers.values())).max(),1e-6); g=.80/pk
    for k,x in layers.items():
        y=x*g; y=np.tanh(y*1.15)/1.15
        if not once: y=np.concatenate([y[-int(PRE*SR):],y,y[:int(.35*SR)]])
        f=OUT+f'{name}_{k}.mp3'; w='/tmp/claude-0/s/826179941894/scratchpad/m_%s_%s.wav'%(name,k); sf.write(w,y.astype('f4'),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-c:a','libmp3lame','-b:a',br,'-joint_stereo','1',f],check=True); os.remove(w); r=np.sqrt((y**2).mean()); print(name,k,round(len(y)/SR,1),'s',os.path.getsize(f)//1024,'KB rms',round(20*np.log10(r+1e-9),1))
    json.dump([PRE,PRE+L] if not once else None,open(OUT+f'.{name}.json','w'))
PC=VS+'Percussion/'; V1=VS+'VSCO 1 Percussion/'; ID=VC+'Idiophones/Struck Idiophones/'; MB=VC+'Membranophones/Struck Membranophones/'
bd=lambda v:shot(MB+'Bass Drum 1/*_v%d_*.wav'%(7 if v>.75 else 5 if v>.5 else 3),v,0,cut=1.6)
timp=lambda v,r=1:shot(MB+'Timpani 1/Hit/Timpani1_Hit_v%d_*.wav'%(4 if v>.6 else 3 if v>.4 else 2),v,.15,r,2.2)
sn=lambda v:shot(V1+'drums/snare/drum1/snare1_%s_*.wav'%('f' if v>.5 else 'p'),v,-.1,cut=.5) if glob.glob(V1+'drums/snare/drum1/snare1_p_*.wav') else shot(V1+'drums/snare/drum1/snare1_f_*.wav',v,-.1,cut=.5)
cym=lambda v:shot(ID+'Suspended Cymbal 1/*.wav',v,.2,cut=3)
wood=lambda v,r=1:shot(ID+'Woodblock/wood_click_*.wav',v,.3,r,.3)
slit=lambda v,r=1:shot(ID+'Slit Drum/LogDrumHi_MedM_v3*.wav',v,-.3,r,.9)
anv=lambda v,r=1:shot(ID+'Anvil/Anvil_Hit1_v3*.wav',v,.35,r,1.6)
tri=lambda v:shot(ID+'Triangles/**/*.wav',v,.3,cut=1.5) if glob.glob(ID+'Triangles/*.wav')==[] else shot(ID+'Triangles/*.wav',v,.3,cut=1.5)
fr=lambda v:shot(MB+'Frame Drum/*.wav',v,-.1,cut=.9)
def tom(v,r=1): return shot(MB+'Tom 2/Mallet/*.wav',v,-.15,r,1.0)

def roof():
    s=Song(69,72); H=hall(3.4,4200); C=['D','G','D/F#','G','Asus','A','Bm','A','D','G','D/F#','Em','Asus','A7','Bm','G','Em','A','F#m','Bm','G','D/F#','Em','Asus']
    for i,c in enumerate(C):
        b=i*3; v=voic(c,57); r=root(c,40)
        for k,m in enumerate([r+12,v[0]+12,v[1]+12]): s.play('a','harp',b+k,m,3.5,.34-.04*k)
        s.play('a','harp',b+1.5,v[2]+12,2,.22); s.play('a','cb',b,r-(12 if r>38 else 0),3.1,.22)
        if i>=8:
            for m,inst in zip(v,('vc','vla','vla')): s.play('a',inst,b,m,3.05,.20)
        if i>=16: s.play('a','vln',b,v[1]+24,3.05,.16)
    s.line('a','chime',6*3-2-18+0+3*8*0+3*0+18-15,[(m,d) for m,d in TH],.5) if False else None
    s.line('a','glock',1,[(n2m(m)+12,d) for m,d in TH],.30); s.line('a','chime',1,TH,.42)
    s.line('a','solo',25,TH,.44); s.line('a','cl',25,[(n2m(m)-12,d) for m,d in TH],.16)
    B=[('B4',2),('C#5',1),('E5',2),('C#5',1),('C#5',2),('A4',1),('D5',3),('B4',2),('D5',1),('A4',2),('F#4',1),('G4',2),('B4',1),('E4',3)]; s.line('a','fl',48,B,.36); s.line('a','chime',48+12,B[7:],.22)
    save('roof',{'a':s.out('a',H,.42)},s.L)

def works():
    s=Song(126,96); H=hall(2.6,3800); C=['Dm','Dm','Bb','Bb','Gm','Gm','A','A7b9','Dm','Dm','F','F','Gm','Bb','A','A','Dm','Dm','Bb','Gm','Eb','Eb','A','A7b9']
    for i,c in enumerate(C):
        b=i*4; r=root(c,38); v=voic(c,50)
        # a: the hall breathing; a slow clock of pipes; the two goodnight notes far away
        if i%2==0: s.play('a','cb',b,'D1' if False else 26,8.2,.20); s.play('a','vc',b,38,8.2,.13); s.play('a','organq',b,root(c,50),8,.10)
        for k in(0,2): s.put('a',b+k,wood(.10+.05*(k==0),.62)); 
        if i%4==3: s.play('a','chime',b+1,'A4',2,.26); s.play('a','chime',b+2,'A4',3,.30)
        if i%8==4: s.play('a','glass',b,76 if i<16 else 77,8,.13)
        # b: the chase
        P=[0,0,7,0,12,0,7,3] if 'm' in c or c in('Dm',) else [0,0,7,0,12,0,7,4]
        for k,p in enumerate(P): s.play('b','vcspic',b+k*.5,r+p,.4,.62 if k%4==0 else .42 if k%2==0 else .34); 
        for k in(0,1.5,3): s.play('b','cbspic',b+k,r-(12 if r>38 else 0),.5,.7 if k==0 else .5)
        for k in(1,3): [s.play('b','vlaspic',b+k+.5*(q%2)*0,m,.4,.38) for q,m in enumerate(v)]
        s.put('b',b,bd(.55)); s.put('b',b+1.5,bd(.32)); s.put('b',b+2.5,bd(.38)); [s.put('b',b+k,slit(.20+.08*(k%2==0),1 if k%2 else .8)) for k in(1,1.75,3,3.5)]; 
        for k in range(8): s.put('b',b+k*.5,wood(.07 if k%2 else .12,.9))
        # c: brass and terror
        for m in v: s.play('c','vlntrem',b,m+24,4.1,.36+.02*(i%8))
        s.play('c','tbn',b,r+(12 if r<38 else 0),1.2,.62); s.play('c','tubast',b,r,.8,.7); s.play('c','tbnst',b+1.5,r+12 if r<44 else r,.6,.55); s.play('c','tbnst',b+3,r+12 if r<44 else r,.6,.5)
        s.put('c',b,timp(.55,2**((r-38)/12))); s.put('c',b+3,timp(.35,2**((r-38)/12))); s.put('c',b+3.5,timp(.42,2**((r-38)/12)))
        if i%4==0: s.put('c',b,anv(.20,.8)); s.put('c',b,cym(.20))
    for a in(6,54): s.line('c','hn',a,[(n2m(m)-0,d*1.6) for m,d in TM],.66,.98)
    save('works',{'a':s.out('a',H,.5,1.2),'b':s.out('b',H,.26,1.),'c':s.out('c',H,.3,.86)},s.L)

def theatre():
    s=Song(148,128); H=hall(1.5,5200); C=['Dm','A7','Dm','A7','Gm','Dm','E7','A7','Dm','A7','Dm','A7','Bb','Gm','A7','Dm','F','C','F','C','Bb','F','E7','A7','Dm','A7','Dm','A7','Gm6','Dm','A7','Dm']
    tune=[('D5',.5),('E5',.5),('F5',1),('A4',1),('F5',.5),('E5',.5),  ('E5',1),('C#5',.5),('E5',.5),('A4',2), ('D5',.5),('E5',.5),('F5',1),('A5',1),('G5',.5),('F5',.5), ('E5',1.5),('D5',.5),('C#5',2), ('A#5',1),('G5',.5),('A#5',.5),('G5',2), ('A5',1),('F5',.5),('A5',.5),('D5',2), ('E5',.5),('G#5',.5),('B5',1),('E5',1),('D5',1), ('C#5',1),('A4',1),('A4',1),('A4',1)]
    mid=[('C6',1),('A5',.5),('C6',.5),('F5',2),('G5',1),('E5',.5),('G5',.5),('C5',2),('C6',1),('A5',.5),('C6',.5),('D6',2),('C6',1),('A#5',1),('A5',1),('G5',1),('F5',1),('A#5',1),('D6',2),('C6',1),('A5',1),('F5',2),('G#5',1),('B5',1),('E5',2),('A5',1),('G5',1),('E5',1),('C#5',1)]
    for i,c in enumerate(C):
        b=i*4; r=root(c,41); v=voic(c,60); r2=r-5 if r>42 else r+7
        for k in(0,2): s.play('a','bnst',b+k,r if k==0 else r2,.6,.55); s.play('a','cbpizz',b+k,(r if k==0 else r2)-(12 if r>40 else 0),.8,.42)
        for k in(1,3): [s.play('a','vlapizz',b+k,m,.6,.36) for m in v]; s.play('a','clst',b+k,v[-1]+12,.3,.22)
        for k in(0,2): s.play('b','cbspic',b+k,(r if k==0 else r2)-(12 if r>40 else 0),.6,.75); s.play('b','vcspic',b+k,r if k==0 else r2,.6,.7); s.put('b',b+k,bd(.5 if k==0 else .36))
        for k in(1,3): [s.play('b','vlaspic',b+k,m,.4,.55) for m in v]; s.put('b',b+k,sn(.30))
        for k in(1.5,3.5,3.75): s.put('b',b+k,sn(.14))
        for k in(0,2): s.play('c','tubast',b+k,r if k==0 else r2,.8,.8); s.play('c','tbnst',b+k,(r if k==0 else r2)+(12 if r<42 else 0),.5,.6)
        for k in(1,1.5,3): [s.play('c','tptst',b+k,m,.3,.42) for m in v]
        if i%4==0: s.put('c',b,cym(.28))
        s.put('c',b,timp(.6,2**((r-41)/12)*1.1)); s.put('c',b+2,timp(.4,2**((r2-41)/12)*1.1))
    s.line('a','xylo',0,[(m,d) for m,d in tune],.32,.8); s.line('a','hpsi',64,[(n2m(m)-12,d) for m,d in mid],.4,.95); s.line('a','xylo',96,[(m,d) for m,d in tune],.26,.8)
    for a in(0,32,96): s.line('b','vlnspic',a,tune,.62,.8); s.line('b','clst',a,tune,.4,.7)
    s.line('b','vln',64,mid,.6); s.line('b','vla',64,[(n2m(m)-12,d) for m,d in mid],.5)
    s.line('c','tpt',64-2,[(n2m(m),d*2) for m,d in TH[:8]],.6); 
    for a in(0,96): s.line('c','hn',a+6,[(n2m(m)-0,d*1.5) for m,d in TM],.62)
    save('theatre',{'a':s.out('a',H,.32,1.15),'b':s.out('b',H,.24,.95),'c':s.out('c',H,.25,.78)},s.L)

def ballroom():
    s=Song(172,144); H=hall(2.8,4600); A=['Dm','Gm','Dm','Gm6','A','A7','Bb','A7','Dm','Gm','Dm','Bb','Gm6','A7','Dm','Dm']; B=['F','F','C','C','Gm','Gm','A','A7','D','D','G','G','E7','E7','A','A7']; C=A+B+A
    t1=TM+[(None,1),('F5',2),('D5',1),('C#5',2),('A4',1)]; t2=[('A4',1),('A4',1),('D5',2),('C5',1),('A#4',2),('G4',1),('A4',2),('F5',1),('D5',2),('A#4',1),('G4',2),('E5',1),('C#5',3),('D5',3),('D5',1)]
    b1=[('A5',3),('C6',2),('A5',1),('G5',3),('E5',3),('A#5',3),('D6',2),('A#5',1),('A5',3),('G5',2),('E5',1),('F#5',3),('A5',2),('F#5',1),('G5',3),('B5',2),('D6',1),('D6',2),('B5',1),('G#5',2),('E5',1),('A5',3),('C#5',1)]
    for i,c in enumerate(C):
        b=i*3; r=root(c,41); v=voic(c,58); alt=r+7 if r<42 else r-5; ro=r if i%2==0 or C[i-1]!=c else alt
        s.play('a','piano',b,ro,1.2,.36); s.play('a','cbpizz',b,ro-(12 if ro>40 else 0),1.2,.34)
        for k in(1,2): [s.play('a','harp',b+k,m,.9,.24) for m in v]; [s.play('a','piano',b+k,m,.5,.20) for m in v]
        s.play('b','cbpizz',b,ro-(12 if ro>40 else 0),1.2,.8); s.play('b','vcpizz',b,ro,1.2,.75); s.put('b',b,bd(.42))
        for k in(1,2): [s.play('b','vlaspic',b+k,m,.4,.5) for m in v]; [s.play('b','vlapizz',b+k,m,.5,.4) for m in v]; s.put('b',b+k,sn(.15))
        s.play('c','tubast',b,ro,1,.8); s.play('c','tbn',b,ro+(12 if ro<44 else 0),1.0,.6); s.put('c',b,timp(.6,2**((ro-41)/12)*1.1)); 
        for k in(1,2): [s.play('c','hn',b+k,m,.45,.5) for m in v[:2]]
        for m in v: s.play('c','vlntrem',b,m+24,3.05,.34)
        if i%8==0: s.put('c',b,cym(.3)); s.put('b',b,cym(.12))
    for a,t in((-2,t1),(22,t2),(94,t1),(118,t2)):
        a2=a if a>=0 else a+144 if False else a
        s.line('a','cl',max(a,0) if a>=0 else 0,t if a>=0 else t[2:],.34); s.line('a','glock',a if a>=0 else 0,[(None if m is None else n2m(m)+12,d) for m,d in (t if a>=0 else t[2:])],.16)
        s.line('b','vln',a if a>=0 else 0,t if a>=0 else t[2:],.70); s.line('b','vln',a if a>=0 else 0,[(None if m is None else n2m(m)+12,d) for m,d in(t if a>=0 else t[2:])],.62); s.line('b','ob',a if a>=0 else 0,t if a>=0 else t[2:],.4)
        s.line('c','tpt',a if a>=0 else 0,[(None if m is None else n2m(m)-0,d) for m,d in(t if a>=0 else t[2:])],.5)
    s.line('a','solo',48,b1,.42); s.line('b','vln',48,b1,.74); s.line('b','vla',48,[(n2m(m)-12,d) for m,d in b1],.6); s.line('c','hn',48,[(n2m(m)-12,d) for m,d in b1],.6)
    for x in('a','b','c'): pass
    save('ballroom',{'a':s.out('a',H,.42,1.2),'b':s.out('b',H,.28,.95),'c':s.out('c',H,.3,.8)},s.L)

def camera():
    s=Song(58,84); H=hall(5.0,3400); C=['D','D','Em','G','A','D','G','D','Bm','Bm','G','G','Em','Em','Asus','A','D','D','Em','G','A','G','D','D','D','G','D','D']
    for i,c in enumerate(C):
        b=i*3; v=voic(c,62); r=root(c,45)
        s.play('a','piano',b,r,3.2,.20); s.play('a','piano',b+1,v[1],2.4,.15); s.play('a','piano',b+2,v[2],2,.12)
        if i%2==0: s.play('a','vln',b,v[2]+12,6.2,.10); s.play('a','vla',b,v[0],6.2,.10)
        if i%4==2: s.play('a','glass',b,near(CH[c][-1],80),6,.12)
    s.line('a','piano',4,INV,.36); s.line('a','piano',52,INV,.40); s.line('a','chime',52,[(n2m(m),d) for m,d in INV],.18); s.line('a','fl',28,[('D5',3),('F#5',3),('E5',2),('D5',1),('B4',3),('G4',2),('B4',1),('A4',3)],.24)
    save('camera',{'a':s.out('a',H,.62)},s.L)

def ascent():
    s=Song(132,128); H=hall(3.2,4600); C=['Dm','Dm','F','F','C','C','G','G']*2+['Em','Em','G','G','D','D','A','A']+['F#m','F#m','A','A','E7','E7','A','A7']
    C=C[:32]
    for i,c in enumerate(C):
        b=i*4; v=voic(c,60); r=root(c,40); ar=[v[0],v[1],v[2],v[0]+12,v[2],v[1]]*2
        for k in range(8): s.play('a','harp',b+k*.5,ar[k%6]+(12 if i>=16 else 0),1.4,.34 if k%4==0 else .24)
        if i%2==0: s.play('a','cb',b,r-(12 if r>40 else 0),8.1,.3); s.play('a','vc',b,r+(12 if r<40 else 0),8.1,.26); s.play('a','vla',b,v[1],8.1,.22)
        for k in range(16): s.play('b','vlnspic' if k%2==0 else 'vlaspic',b+k*.25,ar[k%6]+12*(k%2==0),.2,.60 if k%4==0 else .38)
        for k in(0,1.5,2.5): s.play('b','cbspic',b+k,r-(12 if r>40 else 0),.5,.7); s.play('b','vcspic',b+k,r,.5,.65); s.put('b',b+k,tom(.5 if k==0 else .32,.8))
        s.put('b',b,bd(.6)); s.put('b',b+2.5,bd(.4)); [s.put('b',b+k,sn(.13)) for k in(1,2,3,3.5)]
        for m in v: s.play('c','hn',b,m-(12 if m>62 else 0),4.05,.5); s.play('c','vlntrem',b,m+24,4.05,.34)
        s.play('c','tuba',b,r,3.8,.6); s.play('c','tbn',b,r+(12 if r<44 else 0),3.8,.5); s.put('c',b,timp(.6,2**((r-38)/12))); s.put('c',b+3.5,timp(.4,2**((r-38)/12)))
        if i%8==0: s.put('c',b,cym(.34))
    for a,tr in((6,0),(70,0)): s.line('c','tpt',a,[(n2m(m)+tr,d*1.9) for m,d in (TM if a<60 else TH)],.6)
    s.line('a','chime',38,[(n2m(m),d*1.9) for m,d in TM[:8]],.3)
    save('ascent',{'a':s.out('a',H,.42,1.15),'b':s.out('b',H,.28,.9),'c':s.out('c',H,.34,.8)},s.L)

def sky():
    s=Song(138,128); H=hall(4.2,3600); C=['Dm','Dm','Bb','Gm','Dm','Eb','A','A7b9','Dm','Dm','F','Gm','Bb','Gm','A','A']*2
    for i,c in enumerate(C):
        b=i*4; v=voic(c,57); r=root(c,38); lo=r-(12 if r>37 else 0)
        s.play('a','pedal',b,lo,4.1,.42); [s.play('a','organq',b,m,4.1,.36) for m in v]
        if i%4==3: s.play('a','tub',b,'A4',3,.24); s.play('a','tub',b+1,'A4',4,.28)
        P=[0,12,0,7,0,12,0,8 if 'm' in c else 7]
        for k,p in enumerate(P): s.play('b','vcspic',b+k*.5,r+p,.4,.68 if k%4==0 else .46); s.play('b','cbspic',b+k*.5,lo+(p if p!=12 else 0),.4,.55 if k%2==0 else .35); s.play('b','vlaspic',b+k*.5,v[k%3],.3,.42)
        s.put('b',b,bd(.7)); s.put('b',b+1.5,bd(.45)); s.put('b',b+2,tom(.42,.7)); s.put('b',b+3,tom(.5,.8)); s.put('b',b+3.5,tom(.42,.9)); s.put('b',b+1,slit(.22)); s.put('b',b+2.5,slit(.2,.8))
        [s.play('c','organ',b,m,4.1,.5) for m in [lo+12]+v]; [s.play('c','vlntrem',b,m+24,4.1,.42) for m in v]; s.play('c','tuba',b,r,3.6,.7); s.play('c','tbn',b,r+12 if r<44 else r,3.6,.6)
        s.put('c',b,timp(.8,2**((r-38)/12))); s.put('c',b+2,timp(.5,2**((r-38)/12))); 
        if i%2==0: s.put('c',b,anv(.24,.7))
        if i%4==0: s.put('c',b,cym(.36))
    for a in(6,70): s.line('c','hn',a,[(n2m(m),d*1.8) for m,d in TM],.8); s.line('c','tpt',a,[(n2m(m),d*1.8) for m,d in TM],.6); s.line('b','vln',a,[(n2m(m)+12,d*1.8) for m,d in TM],.6)
    save('sky',{'a':s.out('a',H,.5,1.1),'b':s.out('b',H,.28,.95),'c':s.out('c',H,.36,.8)},s.L)

def end():
    # a bed that waits. the tune climbs to its eleventh note and hangs there until someone answers
    s=Song(60,72); H=hall(4.4,5200); C=['D','G','D/F#','G','Asus','Asus','Bm','G','D','G','D/F#','Em','Asus','Asus','G','A','D','G','Bm','G','Em','D/F#','Asus','Asus']
    for i,c in enumerate(C):
        b=i*3; v=voic(c,57); r=root(c,43)
        for m,inst in zip(v,('vc','vla','vla')): s.play('a',inst,b,m,3.1,.24)
        s.play('a','cb',b,r-(12 if r>42 else 0),3.1,.20); s.play('a','harp',b,r,3,.26); s.play('a','harp',b+1,v[1]+12,2.4,.2); s.play('a','harp',b+2,v[2]+12,2,.18); s.play('a','vln',b,v[2]+12,3.1,.15)
    s.line('a','solo',1,TH,.42); s.line('a','piano',25,TH,.34); s.line('a','fl',25,TH,.16)
    save('end',{'a':s.out('a',H,.46)},s.L)

def credits():
    # the waltz, home at last
    s=Song(116,198,8.); H=hall(3.0,5600); C=['D','D']+['D','G','D/F#','G','Asus','A7','Bm','A7','D','G','D/F#','Em','G','A7','D','D']+['Bm','F#m','G','D','Em','A7','D','A7','Bm','F#m','G','D','Em','E7','A','A7']+['D','G','D/F#','G','Asus','A7','Bm','G','D/F#','G','D/F#','Em','G','A7','D','D']+['G','A7','D','D','G','A7','D','D','D','D','D','D','D','D','D','D']
    T2=TH[:-1]+[('E4',2),('A4',1)]; f1=[('A4',1),('A4',1),('D5',2),('C#5',1),('B4',2),('G4',1),('A4',2),('F#5',1),('E5',2),('B4',1),('D5',2),('B4',1),('C#5',2),('E5',1),('D5',5)]
    br=[('F#5',2),('D5',1),('C#5',3),('B4',2),('D5',1),('A4',3),('G4',2),('B4',1),('E5',2),('C#5',1),('D5',2),('F#5',1),('E5',3),('F#5',2),('D5',1),('A5',3),('B5',2),('G5',1),('F#5',3),('G5',2),('E5',1),('G#5',2),('B5',1),('A5',3),('G5',2)]
    for i,c in enumerate(C[:62]):
        b=i*3; r=root(c,41); v=voic(c,59); q=.6+.4*min(1,i/34)
        s.play('a','cbpizz',b,r-(12 if r>40 else 0),1.3,.6*q); s.play('a','vcpizz',b,r,1.3,.6*q)
        if i>=50: s.play('a','vc',b,r,3.05,.5); s.play('a','hn',b,v[0],3.05,.4)
        for k in(1,2): [s.play('a','harp',b+k,m,.9,.36*q) for m in v]; [s.play('a','vlapizz',b+k,m,.6,.4*q) for m in v]
        if i>=18: [s.play('a','vla',b,m,3.05,.30*q) for m in v]; s.put('a',b,bd(.25*q))
        if i>=34: [s.play('a','hn',b,m-12,3.05,.32) for m in v[1:]]; s.play('a','tuba',b,r,2.6,.4); s.put('a',b,timp(.3,2**((r-41)/12)*1.1))
        if i in(34,50): s.put('a',b,cym(.3))
    s.line('a','solo',4,TH,.55); s.line('a','glock',4,[(n2m(m)+12,d) for m,d in TH],.2); s.line('a','fl',28,f1,.5); s.line('a','cl',28,[(n2m(m)-12,d) for m,d in f1],.34)
    s.line('a','vln',54,br,.62); s.line('a','ob',54,br,.3); 
    for inst,tr,v in(('vln',0,.8),('vln',12,.74),('hn',-12,.6),('tpt',0,.4),('fl',12,.4)): s.line('a',inst,100,[(n2m(m)+tr,d) for m,d in TH],v)
    for inst,tr,v in(('vln',0,.8),('vln',12,.74),('ob',0,.5)): s.line('a',inst,124,[(n2m(m)+tr,d) for m,d in f1],v)
    # last time: slow, alone, and it lands
    for inst,tr,v in(('chime',0,.5),('piano',0,.4),('solo',0,.4)): s.line('a',inst,154,[(n2m(m)+tr,d) for m,d in TH]+[('D4',12)],v)
    [s.play('a',i,171,m,14,.4) for i,m in(('vc',38),('vc',45),('vla',54),('vla',57),('vln',69),('vln',78))]; s.play('a','harp',171,26,10,.5); s.play('a','tub',171,62,10,.4); s.play('a','glock',172,86,8,.2); s.play('a','glock',173,86,8,.22)
    y=s.out('a',H,.36,once=True)[:int((s.L+1)*SR)]; y[-int(4*SR):]*=np.linspace(1,0,int(4*SR))[:,None]; save('credits',{'a':y},s.L,True,'112k')

def stings():
    H=hall(4.5,5200); o='/home/user/eleven-stars/public/assets/sfx/'; os.makedirs(o,exist_ok=True)
    def w(n,s,T,fade=1.5,wet=.5,db=-2.5,br='112k'):
        y=norm(s.out('a',H,wet,once=True)[:int(T*SR)],db); k=int(fade*SR); y[-k:]*=np.linspace(1,0,k)[:,None]**1.5; f=o+n+'.mp3'; t='/tmp/claude-0/s/826179941894/scratchpad/st_%s.wav'%n; sf.write(t,y.astype('f4'),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',t,'-b:a',br,f],check=True); os.remove(t); print(n,round(T,1),'s',os.path.getsize(f)//1024,'KB')
    s=Song(60,14)   # first daylight
    for i,m in enumerate([50,57,62,66,69,74,78,81,86]): s.play('a','harp',i*.085,m,6,.55)
    for m in(38,45): s.play('a','vc',.25,m,7,.55); s.play('a','cb',.25,m-12,7,.5)
    for m in(57,62,66): s.play('a','vla',.35,m,7,.5)
    for m in(69,74,78,81): s.play('a','vln',.5,m,6.6,.55)
    s.play('a','organq',.3,62,6.5,.4); s.play('a','organq',.3,69,6.5,.4); s.play('a','organq',.3,78,6.5,.3)
    for t in(2.2,3.2): s.play('a','chime',t,81,3,.6); s.play('a','glock',t,93,3,.35)
    w('reveal',s,9.5,2.5)
    s=Song(60,14)   # the twelfth note
    for i,m in enumerate([26,38,45,50,57,62,66,69,74,78,81,86,90,93]): s.play('a','harp',i*.06,m,9,.55)
    for k,(i,m,v) in enumerate([('cb',26,.6),('vc',38,.6),('vc',45,.55),('vla',54,.55),('vla',57,.55),('vln',62,.6),('vln',69,.6),('vln',74,.62),('vln',78,.55),('hn',50,.5),('hn',57,.45),('organq',50,.4),('organq',62,.4),('organq',66,.35),('solo',74,.6),('piano',50,.6),('piano',62,.62),('piano',38,.6)]): s.play('a',i,.1 if i!='piano' else 0,m,10,v)
    s.play('a','tub',.0,62,9,.55); s.play('a','glock',.05,86,6,.4)
    w('twelfth',s,13.5,5,.45)
    s=Song(60,8)    # a star blinks twice
    for t in(.0,.95): s.play('a','glock',t,93,2,.36); s.play('a','glass',t,81,1.2,.2); s.play('a','chime',t,81,2,.3)
    w('starwink',s,4.5,1.6,.6,-9,'80k')
    s=Song(60,8)    # curfew
    for t in(0,1.9): s.play('a','tub',t,60,4,.8); s.play('a','tub',t,63,4,.4)
    w('curfew',s,6.5,2.5,.6,-4,'80k')
    s=Song(60,8); s.play('a','tub',0,65,3,.7); s.play('a','tub',.5,60,4,.6); w('bellcall',s,4.5,2,.5,-5,'80k')
    s=Song(60,12)   # city lights going out
    for i,m in enumerate([81,77,74,72,69,65,62,60,57,53,50,48,45,41,38]): s.play('a','vlntrem' if m>54 else 'vctrem',i*.42,m,1.1,.42); s.play('a','glass',i*.42,max(75,min(86,m+12)),.8,.12)
    s.play('a','cb',3,26,7,.6); w('lightsout',s,9.5,3,.6,-5,'96k')
    s=Song(60,8)    # death: the two notes, falling
    s.play('a','vc',0,45,1.0,.5); s.play('a','vc',.8,44,3,.5); s.play('a','cb',0,33,3,.6); s.play('a','piano',0,33,3,.6); w('death',s,4.2,2,.5,-4,'80k')
    s=Song(60,6)    # lift bell
    for t in(0,.45): s.play('a','chime',t,86,2,.6); s.play('a','glock',t,98,2,.4)
    w('liftbell',s,2.6,1.2,.4,-6,'80k')
    s=Song(60,8)
    for i,m in enumerate([62,69,74,78]): s.play('a','chime',i*.12,m+12,3,.5); s.play('a','vln',.1,m,2.6,.4)
    w('pickup',s,4.2,1.8,.5,-4,'96k')
if __name__=='__main__':
    for c in sys.argv[1:]: globals()[c]()
    L={}
    for f in [f for f in glob.glob(OUT+'.*.json') if 'beds' not in f]:
        v=json.load(open(f)); 
        if v: L[os.path.basename(f)[1:-5]]=v
    if os.path.exists(OUT+'.beds.json'): L.update(json.load(open(OUT+'.beds.json')))
    json.dump(L,open(OUT+'loops.json','w'))
