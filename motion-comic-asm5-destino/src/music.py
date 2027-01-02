import json,mido,subprocess,random
# marcha gotica do Destino (orgao, coro, cravo, timpanos) x ska-punk do Aranha; fagote nas pegadinhas
random.seed(7)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(org=(0,19),cho=(1,52),hps=(2,6),gst=(3,30),gtr=(4,27),bass=(5,34),tpt=(6,56),tbn=(7,57),pizz=(8,45),fag=(10,70),timp=(11,47),strs=(12,48),tuba=(13,58),cel=(14,8),fx=(15,14))
VOL=dict(org=104,cho=100,hps=104,gst=84,gtr=92,bass=116,tpt=100,tbn=106,pizz=104,fag=112,timp=116,strs=92,tuba=104,cel=92,fx=100)
PAN=dict(org=64,cho=70,hps=44,gst=34,gtr=92,tpt=52,tbn=78,pizz=46,fag=80,strs=60,tuba=56,cel=88,fx=64)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,CR,RIM,COW,CLV,CO,CM,CL,TIH,TIL,MAR,SHK,GUI,CAS,TAM=36,38,42,49,37,56,75,63,62,64,65,66,70,82,73,85,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
OH=46;RD=51;r1=lambda:0
# marcha do Destino (do menor harmonico: orgao de tubos, coro, cravo, timpanos)
MEL=[((0,60,.75),(.75,62,.25),(1,63,1),(2,67,1),(3,68,1)),((0,67,1.5),(1.5,65,.5),(2,63,1),(3,59,1)),((0,72,.75),(.75,71,.25),(1,72,1),(2,75,1),(3,74,1)),((0,71,1),(1,67,1),(2,68,.5),(2.5,67,.5),(3,65,.5),(3.5,62,.5))]
HAR=((48,55,60,63),(44,51,56,60),(53,56,60,65),(43,50,55,59))
def doom(big=True):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=(b//4)%4;c=HAR[br]
            if m==0:
                for p in c:n('org',p,t,q*3.9,88);n('cho',p+12,t,q*3.9,92 if big else 70)
                n('org',c[0]-12,t,q*3.9,100);n('tuba',c[0]-12,t,q*.8,112)
            n('timp',c[0]-12 if m%2==0 else c[0]-5,t,q*.5,118);n('bass',c[0]-12,t,q*.45,112);n('bass',c[0]-12,t+q*.5,q*.2,80)
            dr(K,t,116);dr(SN,t,104) if m in(1,3) else 0
            for x,v in((.5,70),(.66,62),(.83,78)) if m%2 else ((.5,58),):dr(SN,t+x*q,v)
            for i,p in enumerate((c[0]+12,c[2]+12,c[3]+12,c[2]+12)):n('hps',p,t+i*q/4,q*.24,96-14*(i%2));n('strs',p-12,t+i*q/4,q*.2,74) if big else 0
            for x,p,d in MEL[br]:
                if int(x)==m:
                    n('org',p+12,t+(x-m)*q,q*d*.95,112)
                    if big:n('tbn',p,t+(x-m)*q,q*d*.9,112);n('tpt',p+12,t+(x-m)*q,q*d*.9,90)
            if big and m==0 and br%2==0:dr(CR,t,96)
    return f
# ska-punk do Aranha (fa maior: guitarra no contratempo, baixo andante, metais)
LN=[((0,77,.4),(.66,77,.3),(1,81,.6),(2,84,.5),(2.66,82,.3),(3,81,.6)),((0,79,.4),(.66,79,.3),(1,82,.6),(2,86,.9),(3,84,.6)),((0,84,.4),(.66,86,.3),(1,84,.3),(1.66,81,.3),(2,77,.6),(3,79,.3),(3.66,81,.3)),((0,82,.4),(.66,81,.3),(1,79,.6),(2,76,.5),(2.66,79,.3),(3,77,.7))]
SK=((65,69,72),(67,70,74),(65,69,72),(64,67,70));WB=((41,45,48,50),(43,46,50,48),(50,48,45,41),(36,40,43,46))
def ska(big=True,lead=True,sh=0):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=(b//4)%4
            n('bass',WB[br][m]+sh,t,q*.55,118);n('bass',WB[br][m]+sh+(12 if m==1 else 0),t+q*.66,q*.25,88)
            for p in SK[br]:n('gtr',p+sh,t+q*.66,q*.15,106);n('org',p+sh,t+q*.66,q*.12,60)
            dr(K,t,112) if m%2==0 else dr(SN,t,116);dr(HH,t,52);dr(OH,t+q*.66,66);dr(K,t+q*.66,84) if m==2 else 0
            if lead:
                for x,p,d in LN[br]:
                    if int(x)==m:n('tpt',p+sh,t+(x-m)*q,q*d,114);n('tbn',p+sh-12-(3 if p%12 in(0,7,2) else 4),t+(x-m)*q,q*d,104)
            if big:dr(54,t+q*.66,70);n('strs',SK[br][m%3]+12+sh,t,q*.9,66)
            if b%8==7:[dr((SN,48,45,43)[i],t+i*q/4,100+5*i) for i in range(4)]
            if big and b%8==0:dr(CR,t,104)
    return f
# briga: punk rapido com o orgao por cima
def punk(org=False,sh=0):
    P=(41,41,37,39)
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;r=P[(b//4)%4]+sh
            for i in(0,.5):n('gst',r+12,t+i*q,q*.42,108);n('gst',r+19,t+i*q,q*.42,100);n('bass',r,t+i*q,q*.42,118);dr(HH,t+i*q,78)
            dr(K,t,122);dr(SN,t+q*.5,116);dr(K,t+q*.25,70) if m in(1,3) else 0
            L=((0,68),(.5,67),(1,65),(1.5,60),(2,63),(2.5,65),(3,68),(3.5,72))
            for x,p in L:
                if int(x)==m:
                    y=t+(x-m)*q;n('org' if org else 'tpt',p+12+sh,y,q*.45,112);n('tbn',p+sh,y,q*.4,104)
                    if org:n('hps',p+12+sh,y,q*.2,104);n('hps',p+24+sh,y+q*.25,q*.2,84)
            if org and m==0:[n('cho',r+u,t,q*3.8,92) for u in(24,27,31)]
            if b%8==0:dr(CR,t,108)
            if b%8==7:[dr((SN,SN,45,43)[i],t+i*q/4,104+5*i) for i in range(4)]
    return f
# pegadinha: fagote e pizzicato na ponta dos pes
TP=[((0,53,.3),(1,56,.3),(1.5,55,.2),(2,53,.3),(3,48,.5)),((0,53,.3),(1,58,.3),(1.5,56,.2),(2,55,.3),(3,52,.5)),((0,60,.3),(.5,61,.2),(1,60,.3),(2,56,.3),(2.5,55,.2),(3,53,.5)),((0,55,.3),(1,58,.3),(2,52,.3),(3,53,.6))]
def ponta(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4;br=(b//4)%4;r=(41,43,41,36)[br]
        n('tuba',r if m%2==0 else r+7-(12 if br==1 else 0),t,q*.3,100);[n('pizz',p,t+q*.5,q*.2,98) for p in((68,72),(70,73),(68,72),(67,70))[br]]
        dr(CLV if m%2 else COW,t+q*.5,52);dr(SHK,t,46);dr(SHK,t+q*.5,60);dr(CAS,t+q*.75,54) if m==3 else 0
        for x,p,d in TP[br]:
            if int(x)==m:n('fag',p,t+(x-m)*q,q*d,118);n('pizz',p+24,t+(x-m)*q,q*.2,80)
# relogio: tique-taque, cravo e coro baixinho
def tique(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;u=b/max(1,beats);dr(76 if b%2==0 else 77,t,104);dr(77,t+q*.5,54)
        for i,p in enumerate((60,63,67,68)):n('hps',p+(1 if (b//4)%2 and i in(1,3) else 0),t+i*q/4,q*.2,88+16*u)
        if b%4==0:[n('cho',p,t,q*3.9,78+20*u) for p in(48,55,63,68)];n('timp',36,t,q,92+20*u);n('strs',80,t,q*3.9,60+30*u)
        n('bass',36,t,q*.3,84+20*u)
# toccata: orgao sozinho
def toc(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;br=(b//4)%2;S_=((72,71,72,67),(68,67,68,63),(65,63,65,62),(63,62,60,59))[b%4]
        for i,p in enumerate(S_):n('org',p+(5 if br else 0),t+i*q/4,q*.24,112);n('hps',p+12+(5 if br else 0),t+i*q/4,q*.2,92)
        if b%4==0:n('org',36+(5 if br else 0),t,q*3.9,112);n('timp',36+(5 if br else 0),t,q,112);[n('cho',p+(5 if br else 0),t,q*3.8,78) for p in(48,55,63)]
        dr(K,t,70) if b%2==0 else dr(37,t,60)
# valsinha triste de fanfarra
def azar(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%3;br=(b//3)%4;c=((65,68),(64,70),(65,68),(64,67))[br]
        if m==0:n('tuba',(41,36,41,36)[br],t,q*.7,108);dr(K,t,70)
        else:[n('pizz',p,t,q*.25,92) for p in c];dr(75,t,30)
        for p,x,d in(((72,0,1.9),(68,2,.9)),((70,0,1.9),(67,2,.9)),((68,0,.9),(67,1,.9),(65,2,.9)),((64,0,2.8),))[br]:
            if x==m:n('tbn',p-12,t,q*d,112);n('fag',p-12,t,q*d,92)
def rise(t0,q,beats):
    N=beats*2;S_=(60,62,63,65,67,68,71,72,74,75,77,79)
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=66+50*u;p=S_[int(u*11.9)]
        for x in(0,.25):n('hps',p,t+x*q,q*.16,v);dr(SN,t+x*q,36+70*u)
        n('strs',p,t,q*.5,v);n('org',p-12,t,q*.45,v);n('bass',36,t,q*.3,v);dr(K,t,50+66*u);n('timp',36+(7 if i%2 else 0),t,q*.3,v)
def hit(t,ps=(60,63,67,72),v=122,d=.9):
    for p in ps:n('org',p,t,d,118);n('cho',p+12 if p<66 else p,t,d,112);n('tbn',p-12,t,d*.7,v);n('tpt',p,t,d*.6,v-8);n('strs',p+12,t,d,96)
    n('org',36,t,d,120);n('tuba',36,t,d*.8,v);n('timp',36,t,d,125);n('fx',48,t,d,110);dr(CR,t,112);dr(K,t,125);dr(SN,t,110)
MIN=(60,63,67,72);MAJ=(60,65,69,72);DIM=(60,63,66,69);A=at
hit(.02,MIN,127,.5);sec(.5,'a3',132,doom());hit(A['a3']+.03,DIM,112,.4);sec(A['a3']+.45,'a4',120,ponta);sec('a4','a5',150,ska(False));hit(A['a5']+.04,MAJ,122,.35);sec(A['a5']+.4,'b1',156,ska())
sec('b1','b5',112,doom(False));sec('b5',A['b5']+.5,150,rise);hit(A['b5']+.54,DIM,120,.7);sec(A['b5']+1.1,'c1',120,tique)
sec('c1','c3',96,toc);sec('c3','c4',152,ska(False));hit(A['c4']+.25,MAJ,122,.4);sec(A['c4']+.6,A['c6']+.25,184,punk());hit(A['c6']+.3,DIM,125,.7)
sec('d1','d4',188,punk());hit(A['d4']+.42,MIN,122,.5);sec('e1','e4',116,ponta);sec('e4','e5',112,tique);sec('e5',A['e6']+1.1,138,rise);hit(A['e6']+1.15,DIM,126,.8)
sec('f1','f3',116,doom());sec('f3','f5',104,tique);hit(A['f5']+.04,MAJ,126,.5);sec(A['f5']+.5,'g1',160,ska())
sec('g1','g3',118,ponta);sec('g3','h1',168,ska(True,True,2));sec('h1','h4',192,punk(True));hit(A['h4']+.03,DIM,126,.4);sec(A['h4']+.45,'i1',192,punk(True))
sec('i1',A['i2']+1.1,128,tique);hit(A['i2']+1.15,MIN,127,.5);sec(A['i2']+1.6,'j1',192,punk(False,2));sec('j1','j2',160,rise);hit(A['j2']+.03,DIM,122,.6)
sec('j3',A['j4']+.28,150,rise);hit(A['j4']+.34,MIN,127,.65);hit(A['j5']+.04,MAJ,127,.45);sec(A['j5']+.48,'j6',164,ska(True,True,2));sec('j6','k1',184,punk())
sec('k1','k2',118,ponta);hit(A['k2']+.03,MAJ,122,.35);sec(A['k2']+.4,A['k3']+1.2,158,ska());sec(A['k3']+1.25,'k4',190,punk());sec('k4','l1',132,azar)
sec('l1','l2',148,ska(False));sec('l2','l3',164,ska(True,True,2));sec('l3','l4',104,toc);hit(A['l4']+.03,MIN,127,.5);sec(A['l4']+.5,A['l4']+2.0,126,doom());hit(A['l4']+2.05,MIN,125,.5)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('org','cho','strs','timp') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
