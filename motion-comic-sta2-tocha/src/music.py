import json,mido,subprocess,random
# funk quente do Tocha (baixo slap, clavinete, wah, metais) x jazz malandro do Raposa (baixo andante, sax, vibrafone, escovinha) e valsinha da velhinha
random.seed(7)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(slap=(0,36),clav=(1,7),wah=(2,28),brs=(3,61),tpt=(4,56),sax=(5,66),vib=(6,11),pizz=(7,45),org=(8,16),walk=(10,32),cel=(11,8),strs=(12,48),timp=(13,47),bari=(14,67),gtr=(15,29))
VOL=dict(slap=116,clav=96,wah=90,brs=106,tpt=98,sax=104,vib=92,pizz=100,org=78,walk=114,cel=98,strs=86,timp=110,bari=104,gtr=70)
PAN=dict(clav=40,wah=90,brs=70,tpt=54,sax=58,vib=86,pizz=46,org=84,cel=76,strs=64,bari=44,gtr=30)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,CR,RIM,COW,CLV,CO,CM,CL,TIH,TIL,MAR,SHK,GUI,CAS,TAM=36,38,42,49,37,56,75,63,62,64,65,66,70,82,73,85,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
# mi dorico: Em9 / A13 (funk) ; Dm6 / Gm / A7 (raposa)
OH=46;BR=40;RD=51
def funk(shift=0,lead='brs',big=False,wahon=True):
    B=((0,0),(.75,0),(1.25,12),(1.75,10),(2.5,0),(2.75,3),(3.25,5),(3.5,7));C2=((0,0),(.75,0),(1.25,12),(1.75,7),(2.5,5),(2.75,7),(3.25,10),(3.5,11))
    H=[((0,76,.2),(.5,74,.2),(.75,76,.3),(2,79,.2),(2.5,76,.2),(2.75,74,.4)),((.5,73,.2),(.75,74,.2),(1,76,.6),(2.75,71,.2),(3,69,.2),(3.25,71,.5)),((0,83,.2),(.5,81,.2),(.75,83,.3),(2,86,.3),(2.5,83,.2),(2.75,81,.4)),((0,79,.2),(.25,79,.2),(.75,78,.2),(1.25,76,.5),(2.5,74,.2),(2.75,76,.2),(3,78,.2),(3.25,79,.5))]
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=b//4;r=(28,33)[br%2]+shift;c=((64,67,71,74),(64,67,69,73))[br%2];c=[p+shift for p in c]
            for x,p in(B if br%2==0 else C2):
                if int(x)==m:n('slap',r+p+(0 if r+p>=28 else 12),t+(x-m)*q,q*.2,118 if x in(0,2.5) else 98)
            dr(K,t,118);dr(K,t+q*.75,74) if m in(0,2) else 0;dr(SN,t,112) if m in(1,3) else 0;dr(39,t,90) if m in(1,3) else 0
            for i in range(4):dr(HH if not(i==2) else OH,t+i*q/4,(70,40,74,44)[i])
            dr(SN,t+q*.75,38) if m==1 else 0;dr(54,t+q*.5,60)
            for x in((0,.75) if m%2==0 else(.25,.5)):[n('clav',p-12,t+x*q,q*.13,98) for p in c[:3]]
            if wahon:[n('wah',p,t+x*q,q*.1,84 if x in(.25,.75) else 62) for x in(0,.25,.5,.75) for p in c[1:3]]
            for x,p,d in H[br%4]:
                if int(x)==m:
                    n(lead,p+shift-(12 if lead in('bari',) else 0),t+(x-m)*q,q*d,114)
                    if big:n('tpt',p+shift-3-(p%12 in(1,4)),t+(x-m)*q,q*d,98);n('bari',p+shift-24,t+(x-m)*q,q*d,98);n('strs',p+shift+12,t+(x-m)*q,q*d*1.5,72)
            if m==0:[n('org',p,t,q*3.6,62) for p in c]
            if b%8==7:[dr((SN,48,45,43)[i],t+i*q/4,98+6*i) for i in range(4)]
            if big and b%8==0:dr(CR,t,100)
    return f
FX=[((0,62,.3),(.66,65,.3),(1,68,.55),(1.66,69,.3),(2,68,.3),(2.66,65,.3),(3,62,.9)),((0,62,.3),(.66,65,.3),(1,68,.55),(1.66,69,.3),(2,72,.3),(2.66,69,.3),(3,68,.9)),((0,74,.6),(.66,73,.3),(1,72,.6),(1.66,70,.3),(2,69,.6),(2.66,68,.3),(3,65,.9)),((0,64,.3),(.66,65,.3),(1,64,.3),(1.66,61,.3),(2,57,.9),(3,69,.3),(3.66,61,.3))]
def raposa(t0,q,beats,lead='sax'):
    W=((38,41,45,44),(38,36,34,33),(43,46,50,49),(45,43,40,37))
    for b in range(beats):
        t=t0+b*q;m=b%4;br=(b//4)%4
        n('walk',W[br][m],t,q*.9,116);n('walk',W[br][m],t+q*.66,q*.2,70) if m%2 else 0
        dr(RD,t,74);dr(RD,t+q*.66,58) if m%2 else 0;dr(44,t,70) if m%2 else 0;dr(BR,t+q*.33,34);dr(37,t,70) if m==3 else 0
        for i in(0,.5):dr(42,t+(0 if i==0 else .66)*q,48)
        if m in(1,3):[n('vib',p,t+q*.66,q*.5,84) for p in((62,65,69,71),(62,65,68,71),(62,65,70,74),(61,64,67,70))[br]]
        for x,p,d in FX[br]:
            if int(x)==m:n(lead,p,t+(x-m)*q,q*d,110);n('pizz',p+12,t+(x-m)*q,q*.25,62)
def vovo(t0,q,beats):
    # valsinha de caixinha de musica
    for b in range(beats):
        t=t0+b*q;m=b%3;br=(b//3)%4;r=(50,45,43,45)[br];c=((65,69),(64,67),(65,70),(64,67))[br]
        if m==0:n('walk',r-12,t,q*.9,104)
        else:[n('pizz',p,t,q*.3,92) for p in c];dr(75,t,34)
        M_=((77,0),(81,1),(86,2)),((85,0),(82,1),(79,2)),((82,0),(86,1),(89,2)),((88,0),(85,1),(81,2))
        for p,x in M_[br]:
            if x==m:n('cel',p,t,q*.9,104);n('cel',p-12 if m==0 else p-5,t+q*.5,q*.4,66)
def rise(t0,q,beats):
    N=beats*2;S_=(64,66,67,69,71,73,74,76,78,79,81,83)
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=64+52*u;p=S_[int(u*11.9)]
        for x in(0,.25):n('clav',p,t+x*q,q*.16,v);dr(HH,t+x*q,40+50*u)
        n('strs',p,t,q*.5,v);n('slap',28+(12 if i%2 else 0),t,q*.3,v);dr(39 if i%2 else K,t,50+66*u);dr(SN,t+q*.25,26+70*u);n('timp',40,t,q*.3,v)
def caixa(t0,q,beats):
    # so baixo, palmas e prato: respiro
    for b in range(beats):
        t=t0+b*q;m=b%4
        for x,p in((0,28),(.75,28),(1.5,38),(2.25,40),(3,35),(3.5,38)):
            if int(x)==m:n('slap',p,t+(x-m)*q,q*.3,112)
        dr(K,t,96) if m%2==0 else dr(39,t,104);dr(HH,t+q*.5,60);dr(HH,t+q*.75,40);[n('clav',p,t+q*.5,q*.12,84) for p in(59,62,67)] if m%2 else 0
def gelo(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;c=(76,79,83,86,88,86,83,79)
        for i in range(4):n('cel',c[(b*4+i)%8]+(0 if (b//4)%2==0 else -1),t+i*q/4,q*.5,96-5*(i%2));n('vib',c[(b*4+i+2)%8]-12,t+i*q/4,q*.6,60)
        if b%4==0:[n('strs',p,t,q*3.9,84) for p in(64,67,71,78)];n('walk',28+12,t,q*3.5,104)
        dr(81 if b%2==0 else 80,t,60);dr(37,t,46)
def hit(t,ps=(64,67,71,74,76),v=122,d=.9):
    for p in ps:n('brs',p,t,d*.7,v);n('tpt',p+12 if p<72 else p,t,d*.6,v-8);n('strs',p,t,d,96)
    n('bari',40,t,d*.8,v);n('slap',28,t,d,122);n('timp',40,t,d,125);dr(CR,t,112);dr(K,t,125);dr(39,t,110);dr(SN,t,112)
def fall(t,p=76,k=7,dt=.045):
    for i in range(k):n('brs',p-i,t+i*dt,dt*1.3,112-8*i);n('tpt',p-i+5,t+i*dt,dt*1.3,96-7*i)
SUS=(64,68,70,74,78);MAJ=(64,68,71,75,78);DIM=(61,64,67,70,76);A=at
sec(.0,A['a1']+.62,128,rise);hit(A['a1']+.62,SUS,127,.5);sec(A['a1']+.95,'a2',118,funk(0,'brs'));sec('a2',A['a2']+.72,128,rise);hit(A['a2']+.74,MAJ,127,.7);fall(A['a2']+1.15)
sec('a3','a4',112,raposa);sec('a4','b1',168,vovo);sec('b1','b4',120,raposa);hit(A['b4']+.03,DIM,127,.6);sec(A['b4']+.55,'c1',116,funk(0,'bari'))
sec('c1','c3',104,caixa);sec('c3','c4',112,funk(0,'bari',False,True));hit(A['c4']+.14,MAJ,127,.7);sec(A['c4']+.5,'d1',130,rise)
sec('d1','e1',126,funk(0,'brs',True));sec('e1','e2',140,rise);hit(A['e2']+.03,SUS,127,.5);sec(A['e2']+.45,'e3',126,funk(0,'brs',True));hit(A['e3']+.03,DIM,118,.25);fall(A['e3']+.35,71,9,.06)
sec('f1','f2',104,gelo);hit(A['f2']+.03,DIM,116,.6);sec(A['f2']+.55,'g1',104,gelo);sec('g1','g2',126,funk(0,'brs'));sec('g2','g3',124,raposa);sec('g3',A['g3']+.95,112,caixa);hit(A['g3']+.98,MAJ,124,.5)
sec('g4','h1',118,funk(2,'brs',True));sec('h1',A['h1']+.74,118,caixa);sec(A['h1']+.74,'h3',172,vovo);hit(A['h3']+.05,DIM,127,.6);sec('h4','h5',118,raposa);hit(A['h5']+.16,DIM,127,.7)
sec('i1',A['i1']+.53,140,rise);hit(A['i1']+.55,MAJ,127,.5);sec(A['i1']+.95,'i2',126,funk(0,'brs',True));sec('i2','i3',118,raposa);sec('i3','i4',140,rise)
sec('i4',A['j1']+.4,132,funk(2,'brs',True));hit(A['j1']+.42,SUS,122,.4);sec(A['j1']+.75,A['j2']+.5,140,rise);hit(A['j2']+.55,MAJ,127,.6)
sec('j3','j4',112,raposa);sec('j4','k1',112,gelo);sec('k1','k2',120,caixa);hit(A['k2']+.47,SUS,124,.5);sec(A['k2']+.7,'k3',120,caixa)
sec('k3','k4',124,funk(2,'brs',True));sec('k4','k5',160,vovo);hit(A['k5']+.03,MAJ,127,.5);sec(A['k5']+.35,A['k5']+1.75,136,funk(2,'brs',True));hit(A['k5']+1.8,MAJ,124,.45)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('vib','cel','strs','sax') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
