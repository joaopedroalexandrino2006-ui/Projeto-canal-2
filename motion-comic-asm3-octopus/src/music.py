import json,mido,subprocess,random
# tango sombrio (bandoneon, violinos, piano) para o Octopus e mambo de acao (metais, congas, timbales, piano montuno) nas lutas, re menor
random.seed(7)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(bass=(0,32),low=(1,58),piano=(2,0),band=(3,23),vln=(4,40),strs=(5,48),trem=(6,44),pizz=(7,45),brass=(8,61),tpt=(10,56),mtpt=(11,59),flute=(12,73),vibes=(13,11),timp=(14,47),cello=(15,42))
VOL=dict(bass=118,low=98,piano=100,band=104,vln=88,strs=82,trem=86,pizz=98,brass=94,tpt=92,mtpt=96,flute=92,vibes=94,timp=112,cello=98)
PAN=dict(piano=44,band=80,vln=40,strs=70,pizz=46,brass=78,tpt=54,mtpt=54,flute=84,vibes=36)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,CR,RIM,COW,CLV,CO,CM,CL,TIH,TIL,MAR,SHK,GUI,CAS,TAM=36,38,42,49,37,56,75,63,62,64,65,66,70,82,73,85,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
D_=(62,65,69);G_=(62,67,70);A_=(61,64,67);Bb=(62,65,70)
CHR=[(38,D_),(43,G_),(45,A_),(38,D_)]
def tango(t0,q,beats,mel=True):
    M=[((0,74,.45),(.5,73,.2),(.75,74,.2),(1,77,.9),(2,76,.45),(2.5,74,.45),(3,73,.9)),((0,70,.45),(.5,69,.2),(.75,70,.2),(1,74,.9),(2,73,.45),(2.5,70,.45),(3,69,.9))]
    for b in range(beats):
        t=t0+b*q;m=b%4;r,c=CHR[(b//4)%4]
        n('bass',r if m!=3 else r+7,t,q*.5,118);n('low',r,t,q*.28,88)
        for p in c:n('piano',p-12,t,q*.3,98);n('strs',p,t,q*.25,92)
        if m==3:n('bass',r+6,t+q*.5,q*.35,112);[n('piano',p-12,t+q*.5,q*.25,102) for p in c];dr(SN,t+q*.5,66)
        dr(K,t,88);dr(CAS,t+q*.5,62);dr(CAS,t+q*.75,54)
        if mel:
            for x,p,d in M[(b//4)%2]:
                if int(x)==m:n('band',p,t+(x-m)*q,q*d,108);n('vln',p+12,t+(x-m)*q,q*d,74)
def stalk(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%8
        n('pizz',[50,53,57,56,55,53,52,49][m],t,q*.4,112);n('bass',[38,41,45,44,43,41,40,37][m],t,q*.6,112);n('cello',[38,41,45,44,43,41,40,37][m],t,q*.35,80)
        dr(CAS,t+q*.5,58);dr(MAR,t+q*.25,44);dr(MAR,t+q*.75,44);dr(RIM,t+q*.5,60)
        if m%4==0:[n('trem',p,t,q*3.8,74) for p in((62,65,68) if m==0 else (61,64,70))]
        if m%4==2:n('band',[74,73][m//4],t,q*.3,98);n('band',[77,76][m//4],t+q*.5,q*.9,102)
def mont(t,q,b,c):
    a,d,e=c
    for i,ps in enumerate([((a,a+12),(d,),(e,),(a,a+12)),((d,d+12),(e,),(a,a+12),(e,))][b%2]):
        for p in ps:n('piano',p,t+i*q/2*.5,q*.24,98)
def mambo(shift=0,mel='tpt',full=True):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;r,c=CHR[(b//4)%4];r+=shift;c=[p+shift for p in c]
            if m in(1,3):n('bass',r+(7 if m==1 else 0),t+q*.5*(m==1),q*.6,120)
            if m==0:n('bass',r,t,q*.4,112)
            mont(t,q,b,c);dr(COW,t,84);dr(COW,t+q*.5,58)
            for i,(p,v) in enumerate([((CL,60),(CM,90),(CL,58),(CO,84)),((CL,60),(CO,88),(CO,92),(CL,70))][b%2]):dr(p,t+i*q/4,v)
            dr(K,t,100);dr(SHK,t+q*.25,48);dr(SHK,t+q*.75,48)
            if b%8==7:[dr(TIH if i%2 else TIL,t+i*q/4,92+6*i) for i in range(4)]
            if m in(1,3):dr(SN,t,82)
            if full:
                for x in(0,.75,1.5,3,3.5):
                    if int(x)==m:[n('brass',p,t+(x-m)*q,q*.22,100) for p in c]
            M=[((0,74),(.5,74),(1,77),(1.5,81),(2.5,79),(3,77),(3.5,76)),((0,74),(.5,70),(1,74),(1.5,79),(2.5,77),(3,74),(3.5,70)),((0,73),(.5,76),(1,79),(1.5,82),(2.5,81),(3,79),(3.5,76)),((0,77),(.5,76),(1,74),(2,74),(2.5,69),(3,74))][(b//4)%4]
            for x,p in M:
                if int(x)==m:n(mel,p+shift,t+(x-m)*q,q*.38,106);n('flute',p+shift+12,t+(x-m)*q,q*.3,64)
    return f
def rise(t0,q,beats):
    N=beats*2
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=64+50*u
        [n('trem',50+int(u*12)+p,t,q*.48,v) for p in(0,6,12)];n('pizz',62+i%12,t,q*.25,v);dr(SN,t,40+70*u);dr(TIL,t+q*.25,40+60*u);n('timp',38,t,q*.3,v)
def sad(t0,q,beats):
    M=((0,69,1),(1,77,1.6),(2.66,76,.33),(3,74,1),(4,73,1),(5,70,1.6),(6.66,69,.33),(7,69,1))
    for b in range(beats):
        t=t0+b*q;c=((50,57,65),(43,58,62))[(b//4)%2]
        n('piano',c[0],t,q*.9,70);n('piano',c[1],t+q/3,q*.6,58);n('piano',c[2],t+q*2/3,q*.6,58)
        if b%4==0:[n('strs',p,t,q*3.9,70) for p in c]
        for x,p,d in M:
            if int(x)==b%8:n('vln',p,t+(x-b%8)*q,q*d,98);n('band',p-12,t+(x-b%8)*q,q*d,62)
def torch(t0,q,beats):
    # palestra do Tocha: sol maior, vibrafone e metais claros
    C=[(43,(62,67,71)),(48,(64,67,72)),(50,(62,66,69)),(43,(62,67,71))]
    for b in range(beats):
        t=t0+b*q;m=b%4;r,c=C[(b//2)%4]
        n('bass',r if b%2==0 else r+7,t,q*.6,110);[n('piano',p,t+q*.5,q*.25,84) for p in c];dr(HH,t,60);dr(HH,t+q*.5,50);dr(K if b%2==0 else SN,t,80);dr(TAM,t+q*.5,52)
        for x,p in((0,79),(.5,83),(1,86),(2,84),(2.5,83),(3,81),(3.5,78)):
            if int(x)==m:n('vibes',p,t+(x-m)*q,q*.5,104);n('flute',p,t+(x-m)*q,q*.35,80)
def epic(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;u=b/max(1,beats-1);c=((50,57,62,66),(55,59,62,67))[(b//2)%2]
        for p in c:n('strs',p+12,t,q*.95,84+24*u);n('tpt',p+12,t,q*.9,70+34*u)
        n('timp',38,t,q*.5,80+36*u);[dr(SN,t+i*q/4,46+46*u) for i in range(4)];n('low',c[0]-12,t,q*.9,90)
def comic(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4;n('bass',(38,45,38,45)[m],t,q*.4,104);n('pizz',(50,57,50,57)[m],t,q*.3,94);dr(CO if m%2 else CL,t,78);dr(GUI,t+q*.5,54);dr(CLV,t+q*.75,54)
        for x,p in((0,74),(.5,73),(1,74),(1.5,77),(2,76),(2.5,70),(3,69)):
            if int(x)==m:n('mtpt',p,t+(x-m)*q,q*.35,106);n('pizz',p,t+(x-m)*q,q*.3,90)
def hit(t,ps=(38,50,57,62,65),v=122,d=.9):
    for p in ps:n('brass',p,t,d,v);n('piano',p-12,t,d,v);n('strs',p+12,t,d*.8,96)
    for p in(38,45):n('low',p,t,d,v)
    n('bass',26,t,d,122);n('timp',38,t,d,125);dr(CR,t,112);dr(K,t,125);dr(TIL,t,116)
DIM=(38,50,56,62,65,71);MIN=(38,50,57,62,65,69);A=at
hit(.02,DIM,124,.5);sec(.25,A['a1']+1.5,150,rise);hit(A['a1']+1.62,DIM,127,.9);sec('a2','b1',84,sad)
sec('b1','c1',176,mambo(0,'mtpt',False));hit(A['c1']+.02,DIM,112,.6);sec('c1','c2',120,stalk);hit(A['c2']+.02,MIN,124,.5);sec('c2','d1',126,tango)
sec('d1',A['d2']-.05,150,rise);hit(A['d2']+.02,DIM,127,1.);sec('d3','d4',100,stalk);hit(A['d4']+.87,DIM,112,.5);sec('d4','e1',120,tango)
sec('e1','e4',180,mambo());sec('e4',A['e4']+.5,160,rise);hit(A['e4']+.57,DIM,127,.5);sec('e5','f1',132,comic)
sec('f1','g1',80,sad);sec('g1','g2',120,stalk);hit(A['g2']+.02,MIN,124,.5);sec('g2','h1',126,tango)
sec('h1',A['h2']+.9,138,torch);sec(A['h2']+1.05,'i1',132,epic)
sec('i1','j3',184,mambo());sec('j3',A['j4']-.12,160,rise);hit(A['j4']+.1,MIN,127,1.);sec(A['j4']+.95,'l1',184,mambo(2,'tpt'))
sec('l1','l2',138,torch);sec('l2','m1',132,comic);sec('m1','n1',126,tango);sec('n1','n2',180,mambo(0,'tpt'));sec('n2','n3',120,stalk)
sec('n3',A['n3']+1.5,126,lambda a,b,c:tango(a,b,c,False));hit(A['n3']+1.56,DIM,127,1.2)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('vln','vibes','strs') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
