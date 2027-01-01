import json,mido,subprocess,random
# ficcao cientifica anos 60 em mi menor: teremim (sintetizado), orgao, vibrafone, guitarra surf, bongos e baixo
random.seed(6)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[];TH_=[]
CH=dict(bass=(0,32),pick=(1,34),surf=(2,26),twang=(3,27),organ=(4,16),vibes=(5,11),trem=(6,44),strs=(7,48),brass=(8,61),low=(10,57),cel=(11,8),timp=(12,47),pizz=(13,45),flute=(14,73),choir=(15,52))
VOL=dict(bass=116,pick=116,surf=100,twang=96,organ=76,vibes=100,trem=84,strs=78,brass=94,low=96,cel=92,timp=114,pizz=96,flute=90,choir=80)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,OH,CR,RD,TL,TM,TH,RIM,SHK,BH,BL,BR=36,38,42,46,49,51,41,45,48,37,70,60,61,40
def th(p,t,d,v=1.):TH_.append((t,d,p,v))
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
def quirky(t0,q,beats):
    # laboratorio simpatico: vibrafone e contrabaixo
    ch=[(64,67,71),(64,69,72),(66,69,74),(63,66,71)]
    for b in range(beats):
        t=t0+b*q;m=b%8;c=ch[(b//2)%4]
        n('bass',[40,47,45,52,50,45,47,39][m],t,q*.8,110);dr(HH if b%2 else RD,t,66);dr(HH,t+q*.66,46)
        if b%2:dr(BR,t,62)
        for x,p in((0,76),(.66,79),(1,78),(2,74),(2.66,76),(3.33,71),(4,74),(4.66,78),(5,76),(6,75),(6.66,71),(7,66)):
            if int(x)==m:n('vibes',p,t+(x-m)*q,q*.7,104);n('pizz',p-12,t+(x-m)*q,q*.3,84)
        if b%2==0:[n('vibes',p,t+q*.66,q*.5,62) for p in c]
def creepy(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%8
        n('bass',[40,40,39,39,38,38,35,39][m],t,q*.9,108);dr(BL if b%2 else BH,t,72);dr(BH,t+q*.5,54);dr(BL,t+q*.75,62);dr(SHK,t+q*.5,46)
        if m%4==0:[n('organ',p,t,q*3.8,88) for p in((52,55,59,66) if m==0 else (51,57,60,63))]
        for i in range(2):n('cel',[88,87,83,82,79,78,76,75][(b*2+i)%8],t+i*q/2,q*.5,66)
    th(71,t0,q*1.6);th(75,t0+q*2,q*1.4)
    if beats>=6:th(72,t0+q*4,q*2)
def probe(t0,q,beats):
    for b in range(beats):
        t=t0+b*q
        for i in range(4):n('pick',[40,40,52,40,43,40,46,45][(b*4+i)%8],t+i*q/4,q/5,98);n('vibes',[76,79,83,86,87,83,79,75][(b*4+i)%8],t+i*q/4,q*.4,78)
        dr(K,t,92);dr(HH,t+q/2,60);dr(BH,t+q*.25,54);dr(BL,t+q*.75,66)
        if b%2:dr(RIM,t,88)
        if b%4==0:[n('trem',p,t,q*4,76) for p in(59,64,66)]
SURF=[(0,64),(.5,64),(.75,67),(1,66),(1.5,64),(2,71),(2.5,70),(2.75,71),(3,67),(3.5,63)]
SURF2=[(0,76),(.5,75),(1,71),(1.5,67),(2,69),(2.5,70),(3,71),(3.5,66)]
def surfkit(t0,q,beats,lv=1.,fill=True):
    for b in range(beats):
        t=t0+b*q;m=b%4
        if m%2==0:dr(K,t,114*lv);dr(K,t+q*.5,88*lv)
        else:
            dr(SN,t,112*lv)
            if m==1:dr(SN,t+q*.5,96*lv)
        for h in(0,.5):dr(RD if (b//8)%2 else HH,t+h*q,82*lv)
        dr(BH,t+q*.25,50*lv);dr(BL,t+q*.75,60*lv)
    if fill and beats>=6:
        for i,p in enumerate((SN,SN,TH,TH,TM,TM,TL,TL)):dr(p,t0+(beats-1)*q+i*q/8,92+i*4)
    dr(CR,t0,104)
def surf(up=0,mel=True,lv=1.,ther=False):
    def f(t0,q,beats):
        surfkit(t0,q,beats,lv)
        for b in range(beats):
            t=t0+b*q;m=b%4;r=[40,40,45,47][(b//4)%4]+up
            for i in range(2):n('pick',r+(7 if i and m==3 else 0),t+i*q/2,q*.42,112)
            if mel:
                for x,p in(SURF if (b//4)%2==0 else SURF2):
                    if int(x)==m:n('surf',p+up,t+(x-m)*q,q*.42,112);n('twang',p+up-12,t+(x-m)*q,q*.42,88)
            for p in(r+12,r+19,r+24):n('organ',p,t+q/2,q*.25,86)
            if m==3:[n('brass',p+up,t+q/2,q*.3,104) for p in(52,59,64,67,71)]
        if ther:th(83+up,t0,q*min(4,beats)*.9,.8)
    return f
def aliens(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4
        n('low',[28,28,29,27][m]+12,t,q*.8,104);n('timp',[40,40,41,39][m],t,q*.5,108);dr(TL,t,92);dr(TM,t+q*.5,62);dr(TL,t+q*.75,72)
        if b%4==0:[n('organ',p,t,q*3.9,96) for p in(52,58,64,67)];[n('choir',p,t,q*3.9,84) for p in(64,70,76)]
        n('cel',[88,94,91,87][m],t+q/2,q*.4,70)
    for i,(p,d) in enumerate(((76,1.4),(82,1.4),(79,1),(75,2))):
        if i*1.5<beats-.5:th(p,t0+i*1.5*q,min(d,beats-i*1.5)*q)
def rise(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;n('timp',40,t,q*.5,90+b*3);dr(K,t,100)
        for i in range(4):dr(SN,t+i*q/4,36+b*8);n('pick',40+b//2,t+i*q/4,q/5,100);n('surf',64+b,t+i*q/4,q/6,80+b*3)
        if b%4==0:[n('trem',p+b//2,t,q*4,90) for p in(64,67,70)]
    th(64,t0,q*beats,.7)
def dome(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;n('timp',40,t,q*.3,92);n('timp',40,t+q*.3,q*.3,72);n('bass',28+12,t,q*.9,96);dr(RIM,t+q/2,54)
        if b%4==0:[n('trem',p+(b//4),t,q*4,86) for p in(64,65,70)];n('organ',40,t,q*3.9,80)
        n('cel',[87,88][b%2],t+q/2,q*.4,62)
    th(70,t0+q*.5,q*2,.7)
def tick(t0,q,beats):
    for b in range(beats):
        t=t0+b*q
        for i in range(2):dr(RIM,t+i*q/2,84-30*i);n('pizz',[64,71,70,67,65,71,70,63][(b*2+i)%8],t+i*q/2,q*.3,92)
        n('bass',40,t,q*.5,104);dr(SHK,t+q/4,40);dr(SHK,t+q*.75,48)
        if b%4==0:[n('trem',p+b//4,t,q*4,76) for p in(59,65,70)]
def comic(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4;n('low',(40,35,45,35)[m],t,q*.45,100);dr(K if m%2==0 else BR,t,84);dr(HH,t+q/2,58)
        for x,p in((0,76),(.5,79),(1,78),(1.5,75),(2,76),(3,71),(3.5,70)):
            if int(x)==m:n('vibes',p,t+(x-m)*q,q*.4,104);n('flute',p+12,t+(x-m)*q,q*.25,76);n('pizz',p-12,t+(x-m)*q,q*.3,92)
def mystery(t0,q,beats):
    [n('strs',p,t0,q*beats,80) for p in(40,52,59)];[n('choir',p,t0,q*beats,76) for p in(64,67,71)]
    for b in range(beats):
        t=t0+b*q;n('timp',40,t,q*.4,70)
        for i in range(2):n('cel',[76,83,82,79,78,79,75,71][(b*2+i)%8],t+i*q/2,q*.6,80)
    th(76,t0,q*1.8);th(75,t0+q*2,q*1.8)
def hit(t,ps=(40,52,59,64,67),v=122,d=.9):
    for p in ps:n('brass',p,t,d,v);n('organ',p,t,d*.8,100)
    for p in(40,47):n('low',p,t,d,v)
    n('bass',28,t,d,122);n('timp',40,t,d,125);dr(CR,t,115);dr(K,t,125)
DIM=(40,52,58,64,67,73);MIN=(40,52,59,64,67,71)
hit(.02,DIM,124,.7);sec(.0,'a2',150,rise);sec('a2','a3',112,creepy);hit(at['a3']+.02,DIM,127,1.1)
sec('b1','c1',126,quirky);sec('c1','c3',100,creepy);hit(at['c3']+.02,DIM,112,.5);sec('c3',at['c4'],126,probe);sec('c4','d1',120,quirky)
sec('d1','d2',112,creepy);hit(at['d2']+.02,DIM,112,.5);sec('d2','d4',120,probe);sec('d4',at['d4']+2.0,126,probe);sec(at['d4']+2.0,'e1',140,rise)
hit(at['e1']+.02,MIN,127,.5);sec('e1','e3',166,surf(0));sec('e3','e4',120,creepy);hit(at['e4']+.02,DIM,118,.6);sec('e4','f3',116,aliens);hit(at['f3']+.02,DIM,124,.5);sec('f3','g1',150,rise)
sec('g1','g4',172,surf(0,ther=True));sec('g4','g5',172,surf(2));sec('g5','h1',172,surf(3))
sec('h1',at['h1']+1.5,150,rise)
sec('h2','i1',84,dome);sec('i1','i2',120,tick);sec('i2','i4',132,rise);hit(at['i4']+.02,(45,57,61,64,69,73),127,.6)
sec('j1','j3',172,surf(5));hit(at['j3']+.02,DIM,126,.5);sec(at['j3']+.1,'k1',160,rise);sec('k1','k2',172,surf(0,ther=True));sec('k2','l1',124,comic)
sec('l1','l3',150,rise);sec('l3',at['l3']+1.9,84,mystery);hit(at['l3']+2.08,DIM,127,1.1)
sec('m1','n1',100,creepy);sec('n1','n2',170,surf(0));sec('n2',at['n2']+2.76,126,quirky);hit(at['n2']+2.84,MIN,127,1.)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=110 if k in('surf','twang','vibes','cel') else 45,time=0))
    tr.append(mido.Message('control_change',channel=c,control=10,value=dict(surf=44,twang=84,organ=78,vibes=50,brass=56,flute=80,pizz=40,cel=90,strs=60).get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True)
# teremim: seno com glissando entre notas e vibrato
import numpy as np,soundfile as sf
x,sr=sf.read('audio/music_raw.wav');N=max(len(x),int(end*sr)+sr);x=np.vstack([x,np.zeros((N-len(x),2))]);f=np.zeros(N);a=np.zeros(N)
TH_.sort();cur=TH_[0][2]
for t,d,p,v in TH_:
    i,j=int(t*sr),min(N,int((t+d)*sr));L=j-i
    if L<1000:continue
    u=np.arange(L)/sr;g=p+(cur-p)*np.exp(-u/.075);f[i:j]=g+.32*np.sin(2*np.pi*5.8*u)*np.minimum(1,u*5);a[i:j]=v*np.minimum(1,np.minimum(u/.07,(d-u)/.09)).clip(0);cur=p
ph=2*np.pi*np.cumsum(440*2**((f-69)/12))/sr;s=(np.sin(ph)+.28*np.sin(2*ph)+.10*np.sin(3*ph))*a*.085
import scipy.signal as sg
ir=np.random.default_rng(1).standard_normal((int(1.3*sr),2))*np.exp(-np.arange(int(1.3*sr))/sr*4.5)[:,None];w=np.stack([sg.fftconvolve(s,ir[:,c])[:N] for c in(0,1)],1);w*=.05/(np.abs(w).max()+1e-9)
sf.write('audio/music_raw.wav',(x+s[:,None]*np.array([.9,1.05])+w).astype(np.float32),sr);print('ok',round(float(np.abs(x).max()),2),round(float(np.abs(s).max()),2))
