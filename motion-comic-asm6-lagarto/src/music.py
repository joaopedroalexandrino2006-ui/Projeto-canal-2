import json,mido,subprocess,random
# blues do pantano (slide, gaita, tambores) e riff pesado do Lagarto x rockabilly do Aranha; banjo e clarinete na graca
random.seed(11)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(dob=(0,25),har=(1,22),ban=(2,105),od=(3,29),bass=(4,33),tbn=(5,57),tpt=(6,56),taiko=(7,116),mar=(8,12),cla=(10,71),org=(11,16),strs=(12,48),trem=(13,44),sax=(14,66),fx=(15,55))
VOL=dict(dob=112,har=110,ban=98,od=88,bass=118,tbn=108,tpt=98,taiko=118,mar=104,cla=106,org=84,strs=92,trem=92,sax=100,fx=104)
PAN=dict(dob=44,har=72,ban=86,od=36,tbn=78,tpt=54,mar=40,cla=84,org=60,strs=64,trem=64,sax=76,fx=64)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,CR,RIM,COW,CLV,CO,CM,CL,TIH,TIL,MAR,SHK,GUI,CAS,TAM=36,38,42,49,37,56,75,63,62,64,65,66,70,82,73,85,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
OH=46;RD=51
def bend(i,t,d,a=-2.,b=0.,k=8):
    # nota com slide de garrafa: entra por baixo e sobe ate a afinacao
    ch=CH[i][0]
    for j in range(k+1):u=j/k;ev.append((t+d*u,0 if j else -1,mido.Message('pitchwheel',channel=ch,pitch=int(max(-8191,min(8191,8191*(a+(b-a)*u)/2))))))
def sl(p,t,d,v=112,a=-1.6,i='dob'):bend(i,t,min(.16,d*.4),a,0);n(i,p,t,d,v)
# blues do pantano em mi: violao com slide, gaita, pe batendo e maraca
SW=[((0,52,.6),(.66,55,.3),(1,57,.9),(2,58,.3),(2.33,57,.6),(3,55,.9)),((0,52,1.4),(1.66,50,.3),(2,52,1.8)),((0,64,.6),(.66,67,.3),(1,69,.9),(2,70,.3),(2.33,69,.3),(2.66,67,.3),(3,64,.9)),((0,62,.9),(1,59,.9),(2,57,.3),(2.33,55,.6),(3,52,.9))]
def swamp(gaita=True,v=1):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=(b//4)%4
            n('bass',40 if m!=3 else 43,t,q*.5,112*v);n('bass',40,t+q*.66,q*.25,84*v);dr(K,t,112*v);dr(CO-25+2,t,0) if 0 else 0
            dr(39,t,104*v) if m%2 else 0;dr(MAR,t,54);dr(MAR,t+q*.66,66);n('taiko',40,t,q*.5,86*v) if m in(0,2) else n('taiko',47,t+q*.66,q*.3,64)
            for x,p,d in SW[br]:
                if int(x)==m:
                    sl(p,t+(x-m)*q,q*d,116*v)
                    if gaita:n('har',p+12,t+(x-m)*q,q*d,98)
            if m==0:n('org',40,t,q*3.9,60);n('org',47,t,q*3.9,52)
    return f
# tema do Lagarto: metais graves, guitarra distorcida e tambores, meio-tempo pesado
LZ=[((0,40),(.5,40),(1,43),(1.5,46),(2,45),(3,43),(3.5,39)),((0,40),(.5,40),(1,46),(1.5,45),(2,43),(2.5,39),(3,40))]
def lag(big=True,sh=0):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=(b//4)%2
            for x,y in((0,122),(.5,88),(.75,70)):n('taiko',(36 if m%2==0 else 41)+sh,t+x*q,q*.4,y)
            dr(K,t,120);dr(SN,t,118) if m==2 else 0;dr(41,t+q*.5,98);dr(43 if m%2 else 45,t+q*.75,90)
            for x,p in LZ[br]:
                if int(x)==m:
                    y=t+(x-m)*q;n('tbn',p+12+sh,y,q*.45,118);n('od',p+sh,y,q*.45,112);n('od',p+7+sh,y,q*.45,104);n('bass',p-12+sh,y,q*.45,116)
                    if big:n('strs',p+36+sh,y,q*.4,96);n('tpt',p+24+sh,y,q*.4,96)
            if b%8==0:dr(CR,t,108)
    return f
# Aranha: rockabilly de trem, guitarra, gaita e metais em mi maior com setima
RB=[((0,76,.3),(.5,76,.3),(1,80,.5),(1.5,83,.4),(2,85,.4),(2.5,83,.4),(3,80,.7)),((0,81,.3),(.5,81,.3),(1,85,.5),(1.5,88,.4),(2,86,.4),(2.5,85,.4),(3,81,.7)),((0,83,.3),(.5,83,.3),(1,87,.5),(1.5,86,.4),(2,83,.4),(2.5,81,.4),(3,78,.7)),((0,80,.3),(.5,83,.3),(1,86,.5),(1.5,85,.4),(2,83,.4),(2.5,80,.4),(3,76,.8))]
WB=((40,44,47,49),(45,49,52,54),(47,51,54,57),(40,44,47,50));CHD=((64,68,71),(64,69,73),(66,69,71),(64,68,74))
def rock(big=True,lead=True,sh=0):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;br=(b//4)%4
            n('bass',WB[br][m]+sh,t,q*.5,118);n('bass',WB[br][m]+sh,t+q*.5,q*.35,92)
            for i in range(4):dr(SN,t+i*q/4,112 if (m%2 and i==0) else (40,52,46,60)[i]);
            dr(K,t,112) if m%2==0 else 0;dr(HH,t+q*.5,70)
            for p in CHD[br]:n('dob',p+sh-12,t+q*.5,q*.3,100)
            if lead:
                for x,p,d in RB[br]:
                    if int(x)==m:
                        y=t+(x-m)*q;n('har',p+sh,y,q*d,110)
                        if big:n('tpt',p+sh,y,q*d,98);n('tbn',p+sh-12,y,q*d,100);n('sax',p+sh-12,y,q*d,92)
            if big:[n('ban',CHD[br][(0,2,1,2)[i]]+12+sh,t+i*q/4,q*.22,92-14*(i%2)) for i in range(4)]
            if big and b%8==0:dr(CR,t,104)
            if b%8==7:[dr((SN,48,45,43)[i],t+i*q/4,98+5*i) for i in range(4)]
    return f
# graca: banjo, clarinete e tuba de boca
CO_=[((0,59,.3),(.5,60,.2),(1,61,.4),(2,64,.3),(3,61,.5)),((0,57,.3),(.5,59,.2),(1,61,.4),(2,57,.3),(2.5,55,.2),(3,54,.5)),((0,59,.3),(1,63,.3),(1.5,66,.2),(2,69,.3),(3,66,.5)),((0,68,.3),(.5,66,.2),(1,64,.3),(2,59,.3),(3,52,.6))]
def graca(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4;br=(b//4)%4;r=(40,45,47,40)[br]
        n('bass',r if m%2==0 else r+7-(12 if br else 0),t,q*.35,112);[n('ban',p,t+q*.5+i*.008,q*.3,104) for i,p in enumerate(CHD[br])];n('ban',CHD[br][m%3]+12,t+q*.75,q*.2,80)
        dr(75 if m%2 else 76,t+q*.5,58);dr(K,t,70) if m%2==0 else dr(RIM,t,70)
        for x,p,d in CO_[br]:
            if int(x)==m:n('cla',p+5*0,t+(x-m)*q,q*d,116);n('mar',p+12,t+(x-m)*q,q*.25,92)
# tristeza: gaita sozinha com cordas
TR=[((0,67,1.5),(1.5,66,.5),(2,64,1.8)),((0,71,1.4),(1.5,69,.5),(2,67,1.8)),((0,72,1.4),(1.5,71,.5),(2,69,1),(3,67,.9)),((0,66,1.9),(2,63,1.8))]
def triste(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4;br=(b//4)%4;c=((52,55,59),(48,55,59),(45,52,60),(47,54,57))[br]
        if m==0:[n('strs',p+12,t,q*3.9,78) for p in c];n('bass',c[0]-12,t,q*3.5,96)
        n('dob',c[(0,2,1,2)[m]]+12,t,q*.9,92);n('dob',c[1]+12,t+q*.5,q*.5,72)
        for x,p,d in TR[br]:
            if int(x)==m:sl(p+5,t+(x-m)*q,q*d,108,-.6,'har')
def calor(t0,q,beats):
    M_=[((0,76,1.4),(1.5,78,.5),(2,80,1.8)),((0,81,1.4),(1.5,80,.5),(2,76,1.8)),((0,78,1),(1,80,.9),(2,83,1.8)),((0,80,1.9),(2,76,1.8))]
    for b in range(beats):
        t=t0+b*q;m=b%4;br=(b//4)%4;c=((52,56,59),(45,52,61),(47,54,63),(52,56,59))[br]
        if m==0:[n('strs',p+12,t,q*3.9,84) for p in c];n('bass',c[0]-12,t,q*3.5,100)
        for i in(0,1):n('dob',c[(0,2,1,2)[m] if i==0 else 2]+12,t+i*q/2,q*.6,96-18*i)
        dr(MAR,t+q*.5,40)
        for x,p,d in M_[br]:
            if int(x)==m:n('har',p,t+(x-m)*q,q*d,106)
# misterio no laboratorio: marimba e tremolo
def mist(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;br=(b//4)%2
        for i,p in enumerate((64,67,70,69) if br==0 else (64,68,71,70)):n('mar',p,t+i*q/4,q*.22,100-12*(i%2))
        if b%4==0:[n('trem',p,t,q*3.9,92) for p in((52,58,64) if br==0 else (51,57,63))];n('taiko',36,t,q,100)
        n('bass',40-br,t,q*.4,96);dr(MAR,t+q*.5,50);dr(CLV,t,40) if b%2 else 0
def espreita(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;n('bass',(40,43,45,46)[b%4],t,q*.35,112);n('cla',(52,55,57,58)[b%4],t,q*.3,104);dr(MAR,t,50);dr(MAR,t+q*.5,64);n('taiko',40,t+q*.5,q*.3,70);n('trem',64+(b%2),t,q*.95,72)
def rise(t0,q,beats):
    N=beats*2;S_=(52,55,57,58,59,62,64,67,69,70,71,74)
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=70+50*u;p=S_[int(u*11.9)]
        for x in(0,.25):n('od',p-12,t+x*q,q*.2,v*.9);dr(SN,t+x*q,40+70*u)
        n('trem',p+12,t,q*.5,v);n('taiko',36+(5 if i%2 else 0),t,q*.3,v);n('bass',40,t,q*.3,v);dr(K,t,56+60*u);n('tbn',p,t,q*.4,v*.9)
def hit(t,ps=(52,59,64,67),v=122,d=.8):
    for p in ps:n('tbn',p-12 if p>55 else p,t,d*.8,v);n('tpt',p+12,t,d*.6,v-10);n('od',p-12,t,d,110);n('strs',p+12,t,d,100)
    n('bass',28,t,d,125);n('taiko',36,t,d,127);n('taiko',43,t,d,120);n('fx',52,t,d,88);dr(CR,t,112);dr(K,t,125);dr(SN,t,112)
MIN=(52,59,64,67);MAJ=(52,56,59,64);DIM=(52,55,58,64);A=at
hit(.02,DIM,127,.4);sec(.42,'a2',112,lag());hit(A['a2']+.03,MIN,124,.35);sec(A['a2']+.4,'a3',112,lag());sec('a3','a4',150,rise);sec('a4','b1',88,triste)
sec('b1','b2',96,swamp());hit(A['b2']+.03,DIM,127,.4);sec(A['b2']+.43,'b4',116,lag());hit(A['b4']+.03,MIN,122,.3);sec(A['b4']+.35,'c1',124,lag())
sec('c1','c3',172,rock(False));sec('c3','c5',116,graca);sec('c5','c6',184,rock());hit(A['c6']+.03,MAJ,124,.5);sec(A['c6']+.52,'d1',122,graca)
sec('d1','d2',104,espreita);hit(A['d2']+.03,DIM,127,.35);sec(A['d2']+.4,'d4',132,lag());sec('d4','d5',186,rock());sec('d5','e1',176,rise);hit(A['e1']+.03,MAJ,122,.5);sec(A['e1']+.55,'e2',112,graca)
sec('e2','e4',84,triste);hit(A['e4']+.03,DIM,127,.9);sec('f1','f4',108,mist);hit(A['f4']+.03,MAJ,120,.4);sec(A['f4']+.45,'f5',100,calor);sec('f5','f6',150,rise);hit(A['f6']+.03,DIM,127,.75)
sec('g1','g2',172,rock(False));hit(A['g2']+.03,DIM,127,.35);sec(A['g2']+.4,'g3',128,lag());hit(A['g3']+.03,MIN,127,.3);sec(A['g3']+.35,'h1',136,lag(True,2))
sec('h1','h2',104,lag());hit(A['h2']+.03,DIM,127,.4);sec(A['h2']+.45,'i1',104,lag(True,1));sec('i1','i3',178,rock());sec('i3','i4',110,swamp());hit(A['i4']+.03,DIM,126,.4);sec(A['i4']+.45,'j1',120,lag())
sec('j1','j2',180,rock());sec('j2','k1',132,lag(True,2));hit(A['k1']+.22,MIN,127,.3);sec(A['k1']+.55,'k2',190,rock(True,True,2));sec('k2','k4',172,rise);hit(A['k4']+.08,MAJ,127,.45);sec(A['k4']+.55,'l1',100,mist)
hit(A['l1']+.03,DIM,127,.85);sec('l2','l3',80,triste);sec('l3',A['m1']-.25,150,rise);sec('m1','m2',84,triste);sec('m2','n1',88,calor)
sec('n1','n2',118,graca);hit(A['n2']+.03,DIM,122,.35);sec(A['n2']+.4,A['n3']+.7,128,graca);hit(A['n3']+.75,MIN,124,.5);sec('o1','o3',112,swamp());sec('o3','p1',180,rock())
sec('p1',A['p1']+.65,104,espreita);hit(A['p1']+.72,DIM,127,.4);sec(A['p1']+1.15,A['p1']+3.3,112,lag());hit(A['p1']+3.35,MIN,127,.7)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('har','dob','strs','trem','taiko') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
