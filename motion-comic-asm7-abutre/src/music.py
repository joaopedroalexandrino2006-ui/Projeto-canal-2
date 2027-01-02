import json,mido,subprocess,random
# big band: swing de caca aerea, metais graves do Abutre, tema de voo em cordas e trompa, balada de vibrafone
random.seed(11)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(bass=(0,32),cla=(1,71),sax=(2,66),alt=(3,65),mut=(4,59),tpt=(5,56),tbn=(6,57),pno=(7,0),vib=(8,11),gtr=(10,26),strs=(11,48),trem=(12,44),timp=(13,47),horn=(14,60),harp=(15,46))
VOL=dict(bass=122,cla=108,sax=98,alt=96,mut=104,tpt=100,tbn=108,pno=100,vib=112,gtr=104,strs=96,trem=90,timp=120,horn=110,harp=110)
PAN=dict(bass=64,cla=80,sax=48,alt=42,mut=86,tpt=82,tbn=74,pno=50,vib=76,gtr=40,strs=60,trem=66,timp=64,horn=54,harp=88)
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
# re menor: baixo andando, prato de conducao, naipe de saxes e metais
WB=((38,41,45,48),(50,48,45,41),(43,46,50,53),(45,49,52,43))
CHD=((62,65,69,72),(62,65,69,74),(62,65,67,70),(61,64,67,69))
RF=[((0,74,.6),(.67,77,.3),(1,79,.9),(2.67,77,.3),(3,74,.8)),((.67,72,.3),(1,74,.6),(2,77,.6),(2.67,74,.9)),((0,79,.6),(.67,81,.3),(1,82,.9),(2.67,81,.3),(3,79,.8)),((.67,76,.3),(1,79,.5),(1.67,81,.3),(2,85,.5),(3,81,.7))]
def swing(lead='cla',br=1,toms=0):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;B=(b//4)%4;m=b%4;n('bass',WB[B][m],t,q*.9,112)
            if m%2:n('bass',WB[B][m],t+q*.67,q*.25,70)
            dr(RD,t,88);dr(K,t,54)
            if m%2:dr(RD,t+q*.67,72);dr(44,t,92)
            if toms:dr((45,45,47,43)[m],t,104);dr((45,47,48,43)[m],t+q*.67,88)
            elif m==3:dr(SN,t+q*.67,62)
            if br and m in(0,2):
                o=q*.67 if m==0 else 0
                for p in CHD[B]:n('sax',p-12,t+o,q*.3,92);n('tbn',p-12,t+o,q*.25,82)
                dr(SN,t+o,70)
            if m in(1,3):[n('gtr',p-12,t,q*.35,66) for p in CHD[B][:3]];[n('pno',p,t+q*.67,q*.2,62) for p in CHD[B][1:]] if m==1 else 0
            for x,p_,d in RF[B]:
                if int(x)==m:
                    n(lead,p_,t+(x-m)*q,q*d,110)
                    if br>1:n('tpt',p_,t+(x-m)*q,q*d*.8,92);n('alt',p_-3,t+(x-m)*q,q*d*.8,80)
    return f
# metais graves do Abutre
def abutre(t0,q,beats):
    L=(38,38,41,40,39,38,44,42)
    for b in range(beats):
        t=t0+b*q;p=L[b%8];n('tbn',p,t,q*.75,118);n('tbn',p+6,t,q*.75,96);n('pno',p-12,t,q*.9,108);n('bass',p,t,q*.8,112);n('timp',38 if b%2==0 else 44,t,q*.5,112)
        if b%2:n('timp',38,t+q*.5,q*.2,84);n('timp',38,t+q*.75,q*.2,96)
        for i in range(2):n('trem',62+(b%4)+i*6,t,q*.95,74)
        if b%4==3:[n('mut',74-i,t+i*q/4,q*.22,104) for i in range(4)]
        dr(43,t,80);dr(CR,t,60) if b%8==0 else 0
# voo: cordas em ondas, trompa por cima
VO=((62,1.5),(69,1.5),(67,.5),(65,.5),(69,2),(72,1.5),(74,2.5))
def voo(hi=0):
    def f(t0,q,beats):
        H=((50,57,62,65),(46,53,58,62),(53,57,60,65),(48,55,60,64))
        for b in range(beats):
            t=t0+b*q;h=H[(b//2)%4]
            for i,k_ in enumerate((0,1,2,3,2,1)):n('strs',h[k_]+12,t+i*q/6,q*.24,92+6*(i==0));n('harp',h[k_]+24,t+i*q/6,q*.3,66)
            n('bass',h[0]-12,t,q*.9,104);n('timp',h[0]-12 if h[0]-12>=36 else h[0],t,q*.4,92);dr(SN,t+q*.5,58);dr(SN,t+q*.83,46);dr(CL if 0 else 43,t,60)
        x=0;i=0
        while x<beats-.2:p_,d=VO[i%7];n('horn',p_+hi,t0+x*q,q*min(d,beats-x)*.95,114);n('tpt',p_+hi+12,t0+x*q,q*min(d,beats-x)*.9,72);x+=d;i+=1
    return f
# espreita: baixo, estalo de dedos e trompete com surdina
def surd(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;n('bass',(38,45,44,43)[b%4],t,q*.5,112);dr(37,t,70) if b%2 else dr(K,t,60)
        dr(RD,t,52);dr(RD,t+q*.67,40)
        if b%4 in(1,2):n('mut',(68,69)[b%4-1],t+q*.67,q*.3,108);n('cla',(56,57)[b%4-1],t+q*.67,q*.3,84)
        if b%4==0:[n('pno',p_,t+q*.67,q*.25,74) for p_ in(53,57,60,64)]
# graca: clarinete e piano saltitante
def graca(t0,q,beats):
    M_=(74,77,81,77,79,76,73,76,77,74,69,72,70,73,76,69)
    for b in range(beats):
        t=t0+b*q;B=(b//4)%2;n('bass',(38,45,38,45,43,38,45,40)[b%8],t,q*.4,104);[n('pno',p_,t+q*.5,q*.25,82) for p_ in((62,65,69) if b%8<4 else (61,64,67))]
        for i in(0,1):n('cla',M_[(b*2+i)%16],t+i*q*.5+(q*.08 if i else 0),q*.3,106)
        dr(CLV,t+q*.5,58);dr(44,t,60)
def balada(t0,q,beats):
    H=((53,57,60,64),(50,53,57,60),(55,58,62,65),(48,52,58,62));ME=(76,74,72,69,77,76,74,70)
    for b in range(beats):
        t=t0+b*q;h=H[(b//2)%4]
        if b%2==0:[n('strs',p_+12,t,q*1.95,74) for p_ in h];n('bass',h[0]-12,t,q*1.8,96)
        n('gtr',h[b%4],t,q*.9,88);n('gtr',h[(b+2)%4]+12,t+q*.5,q*.5,72);n('vib',ME[b%8],t,q*.95,112);n('vib',ME[b%8]-4,t,q*.95,82);dr(SHK,t,36);dr(SHK,t+q*.5,26)
# queda: tons inteiros descendo
def queda(t0,q,beats):
    N=beats*4
    for i in range(N):
        p_=86-2*int(i*20/N);t=t0+i*q/4;n('harp',p_,t,q*.3,108);n('strs',p_-12,t,q*.26,98);n('cla',p_,t,q*.22,80)
        if i%2==0:n('timp',45-int(i*8/N),t,q*.3,90);dr((50,48,47,45,43,41)[min(5,int(i*6/N))],t,86)
def rise(t0,q,beats):
    N=beats*2
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=66+54*u;p_=50+int(u*14)
        for x in(0,.25):dr(SN,t+x*q,44+66*u);n('timp',38,t+x*q,q*.2,v*.9)
        n('trem',p_+12,t,q*.5,v);n('tbn',p_-12,t,q*.4,v);n('sax',p_,t,q*.4,v*.9);n('bass',38,t,q*.35,v)
def hit(t,ps=(50,57,62,65),v=122,d=.8):
    for p in ps:n('tbn',p-12 if p>50 else p,t,d*.8,v);n('tpt',p+12,t,d*.6,v-6);n('sax',p,t,d*.7,v-12);n('horn',p,t,d,v-8)
    n('pno',26,t,d,125);n('timp',38,t,d,127);n('strs',ps[-1]+12,t,d,104);dr(CR,t,112);dr(K,t,125);dr(SN,t,110)
MIN=(50,57,62,65);MAJ=(53,57,60,65);DIM=(50,56,59,65);A=at
hit(.02,DIM,127,.4);sec(.4,'a2',200,swing('alt',2,1));hit(A['a2']+.06,MIN,122,.3);sec(A['a2']+.4,'a3',150,queda);hit(A['a3']+.03,DIM,127,.6);sec(A['a3']+.6,'a4',120,abutre);sec('a4','a5',116,abutre);sec('a5','b1',104,surd)
sec('b1','b3',126,surd);sec('b3','b4',150,rise);hit(A['b4']+.03,MAJ,122,.3);sec(A['b4']+.35,'b5',112,voo());sec('b5','c1',126,voo(3))
hit(A['c1']+.02,MIN,124,.3);sec(A['c1']+.3,'c3',208,swing('tpt',2));sec('c3','d1',120,abutre)
sec('d1','d2',176,swing('cla',0));sec('d2',A['d2']+.6,180,rise);sec(A['d2']+.72,'d3',196,swing('cla',1));sec('d3','d4',170,queda);sec('d4','e1',124,graca)
hit(A['e1']+.03,DIM,127,.4);sec(A['e1']+.42,'e2',118,abutre);sec('e2','e3',176,rise);hit(A['e3']+.03,DIM,127,.5);sec(A['e3']+.55,'f1',210,swing('alt',2,1))
sec('f1','f3',160,queda);sec('f3','f4',80,balada);sec('f4','g1',76,balada);sec('g1','h1',122,graca)
hit(A['h1']+.03,DIM,127,.45);sec(A['h1']+.48,'h2',126,abutre);hit(A['h2']+.03,MIN,118,.25);sec(A['h2']+.3,'i1',132,abutre)
sec('i1','i2',160,rise);hit(A['i2']+.03,MAJ,122,.3);sec(A['i2']+.32,'i3',208,swing('tpt',2));hit(A['i3']+.05,MAJ,125,.4)
hit(A['j1']+.03,MIN,126,.3);sec(A['j1']+.33,'j3',216,swing('tpt',2,1));sec('j3','j4',138,abutre);sec('j4','j5',132,voo(3));sec('j5','k1',150,rise)
sec('k1','k2',72,surd);hit(A['k2']+.08,MAJ,126,.35);sec(A['k2']+.45,'k3',212,swing('tpt',2));sec('k3','l1',176,queda);sec('l1','l3',180,queda)
hit(A['l3']+.05,MAJ,124,.5);sec(A['l3']+.5,'m1',104,voo(0));sec('m1','m2',118,graca);hit(A['m2']+.03,DIM,120,.25);sec(A['m2']+.3,'m3',112,abutre);hit(A['m3']+.15,MAJ,124,.35);sec(A['m3']+.5,'n1',188,swing('cla',1))
sec('n1','o1',78,balada);sec('o1','o3',104,voo(0));sec('o3',A['o3']+3.35,204,swing('tpt',2));hit(A['o3']+3.4,MAJ,127,.6)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('strs','trem','horn','harp','vib','timp') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
