import json,mido,subprocess,random
random.seed(4)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]  # absolute seconds events
CH=dict(bass=(0,33),gtr=(1,27),brass=(2,61),strs=(3,48),trem=(4,44),pizz=(5,45),vib=(6,11),piano=(7,0),tuba=(8,58),clar=(10,71),mute=(11,59),marim=(12,12),timp=(13,47),od=(14,29),low=(15,57))
VOL=dict(bass=112,gtr=92,brass=96,strs=78,trem=84,pizz=100,vib=92,piano=100,tuba=105,clar=88,mute=88,marim=100,timp=115,od=70,low=92)
def n(i,p,t,d,v=95):
    ch=CH[i][0]; ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=max(1,min(127,int(v+random.randint(-5,5)))))));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100): ev.append((t+random.uniform(-.003,.003) if t>.01 else t,1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((t+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,OH,CR,RD,TL,TM,TH,CLAP,RIM,SHK,CONGH,CONGL,COW,CHINA=36,38,42,46,49,51,41,45,48,39,37,70,62,64,56,52
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2); q=(b-a)/(bars*4); f(a,q,int(bars*4))
def drums(t0,q,beats,kind,fill=True):
    for b in range(beats):
        t=t0+b*q
        if kind=='groove':
            if b%2==0:dr(K,t,112)
            else: dr(SN,t,105)
            if b%4==2: dr(K,t+q/2,95)
            for h in(0,.5):dr(HH,t+h*q,80 if h==0 else 62)
            if b%4==3: dr(OH,t+q/2,70)
        elif kind=='fast':
            dr(K,t,115);dr(SN,t+q/2,108)
            for h in range(4):dr(HH,t+h*q/4,78 if h%2==0 else 55)
            if b%4==3: dr(SN,t+q*3/4,85)
        elif kind=='jungle':
            pat=[(0,TL,115),(.5,TM,80),(.75,TM,90)] if b%2==0 else [(0,TH,100),(.25,CONGL,80),(.5,CONGH,95),(.75,TL,85)]
            for o,p,v in pat:dr(p,t+o*q,v)
            dr(SHK,t,70);dr(SHK,t+q/2,60)
        elif kind=='sneak':
            dr(HH,t+q/2,58); dr(RIM,t,80) if b%2 else dr(K,t,85)
            dr(RD,t,55); dr(RD,t+q*.66,40)
        elif kind=='swing':
            dr(RD,t,80); 
            if b%2: dr(RD,t+q*.66,62); dr(HH,t,80); dr(SN,t+q*.66,45)
            else: dr(K,t,80)
    if fill and beats>=4:
        t=t0+(beats-1)*q
        for i,p in enumerate((SN,TH,TM,TL)):dr(p,t+i*q/4,95+i*6)
    dr(CR,t0,96)
Em=[40,40,43,45,46,45,43,38]
def spy(kind,riff='brass',up=0,gt=True):
    def f(t0,q,beats):
        drums(t0,q,beats,kind)
        for b in range(beats):
            r=[0,0,0,0,5,5,3,2][(b//2)%8]+up; t=t0+b*q
            line=[40,40,47,50] if b%2==0 else [52,50,47,45]
            for i,p in enumerate(line if kind=='fast' else line[::2]):
                n('bass',p+r-(12 if p+r>52 else 0),t+i*q/(4 if kind=='fast' else 2),q/(4.4 if kind=='fast' else 2.3),108)
            if gt:
                mel=[64,67,71,70,69,67,66,63][b%8]+up
                if kind=='fast':
                    for i in range(4): n('gtr',mel+(0 if i%2==0 else -12),t+i*q/4,q/5,96 if i==0 else 78)
                else: n('gtr',mel,t,q*.8,100); n('gtr',mel-12,t+q/2,q*.35,70)
            if riff=='brass' and b%4 in(0,3):
                o=0 if b%4==0 else q/2
                for p in(52,59,64,67,71 if b%8<4 else 73):n('brass',p+r,t+o,q*(.35 if b%4 else .28),112)
                n('low',40+r,t+o,q*.4,112)
    return f
def jungle(t0,q,beats):
    drums(t0,q,beats,'jungle')
    for b in range(beats):
        t=t0+b*q
        for i in range(2):n('marim',[52,59,55,62,52,59,57,58][(b*2+i)%8],t+i*q/2,q/3,96)
        if b%4==0:
            for p in(40,47,52):n('low',p+[0,1,3,1][(b//4)%4],t,q*2.6,100)
            for p in(64,67,71):n('trem',p+[0,1,3,1][(b//4)%4],t,q*3.8,70+b)
        if b%2==0:n('timp',40,t,q,105)
def tense(t0,q,beats):
    for b in range(beats):
        t=t0+b*q
        for i in range(2):n('pizz',[52,55,59,58,52,55,60,59][(b*2+i)%8],t+i*q/2,q/3,95)
        if b%4==0:
            for p in(52,59,64):n('strs',p+[0,-2][(b//4)%2],t,q*3.9,72)
            n('vib',76,t,q*3,88);n('vib',75,t+q*1.5,q*2,78)
        dr(HH,t+q/2,48); dr(K,t,75) if b%2==0 else dr(RIM,t,62)
def sneak(t0,q,beats):
    drums(t0,q,beats,'sneak')
    walk=[40,43,45,46,47,46,45,43]
    ml=[(0,71,.4),(.66,70,.3),(1,71,.4),(2,67,.8),(4,69,.4),(4.66,68,.3),(5,69,.4),(6,64,1)]
    for b in range(beats):
        n('bass',walk[b%8],t0+b*q,q*.85,108)
        for o,p,d in ml:
            if int(o)==b%8:n('mute',p,t0+(b+o-int(o))*q,d*q,92);n('pizz',p-12,t0+(b+o-int(o))*q,q*.3,75)
def soft(t0,q,beats):
    ch=[(52,59,64,67),(48,55,64,67),(45,52,60,64),(47,54,63,66)]
    for b in range(beats):
        c=ch[(b//2)%4];t=t0+b*q
        for i in range(2):n('piano',c[(b*2+i)%4]+12,t+i*q/2,q*1.4,74)
        if b%2==0:
            n('piano',c[0]-12,t,q*2,80)
            for p in c:n('strs',p,t,q*2.05,66)
def comic(t0,q,beats):
    drums(t0,q,beats,'swing')
    for b in range(beats):
        t=t0+b*q;r=[0,0,5,5][(b//2)%4]
        n('tuba',(40 if b%2==0 else 35)+r,t,q*.6,108)
        if b%2:[n('pizz',p+r,t,q*.3,88) for p in(55,59,64)]
        o=[(0,64),(.66,67),(1,71),(1.66,70),(2,69),(3,66),(3.66,67)]
        for x,p in o:
            if int(x)==b%4:n('clar',p+r,t+(x-int(x))*q,q*.45,96)
def rise(t0,q,beats):
    for b in range(beats):
        t=t0+b*q
        n('timp',40,t,q*.5,85+b*3);n('timp',40,t+q/2,q*.4,70+b*3);dr(K,t,95)
        for i in range(4):n('low' if i==0 else 'pizz',40+b//2 if i==0 else 64+b//2+(i%2),t+i*q/4,q/5,80+b*3);dr(SN,t+i*q/4,30+b*7)
        if b%4==0:[n('trem',p+b//2,t,q*4,85) for p in(64,65,71)]
def drone(t0,q,beats):
    for p in(28,35,40):n('strs',p+12,t0,q*beats,78)
    for b in range(beats):
        t=t0+b*q
        dr(RIM,t,70);dr(RIM,t+q/2,45)
        if b%4==0:n('vib',[76,75,79,75][(b//4)%4],t,q*3,92);[n('trem',p,t,q*4,68) for p in(70,71)]
        n('timp',28+12,t,q*.4,80);n('timp',40,t+q*.28,q*.3,60)

def hook(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;dr(K,t,110)
        if b%2:dr(SN,t,95)
        for i in range(4):n('bass',28+12+[0,0,3,1][(b//2)%4],t+i*q/4,q/5,100);n('trem' if i==0 else 'pizz',[64,67,70,71][i],t+i*q/4,q/5,92);dr(HH,t+i*q/4,62)
        if b%4==0:
            for p in(40,47,52):n('low',p,t,q*3,108)
def sad(t0,q,beats):
    ch=[(52,59,64,67),(48,55,64,67),(45,52,60,64),(47,54,63,66)]
    for b in range(beats):
        c=ch[(b//4)%4];t=t0+b*q
        if b%2==0:n('piano',[76,74,71,67][(b//2)%4],t,q*2.4,78)
        if b%4==0:
            n('piano',c[0]-12,t,q*4,72)
            for p in c:n('strs',p,t,q*4.1,64)
def triumph(t0,q,beats):
    drums(t0,q,beats,'groove');ch=[(52,56,59,64),(57,61,64,69),(49,56,61,64),(59,63,66,71)]
    for b in range(beats):
        c=ch[(b//2)%4];t=t0+b*q
        for i in range(2):n('bass',c[0]-12,t+i*q/2,q/2.3,110);n('gtr',c[(b*2+i)%4]+12,t+i*q/2,q/3,88)
        if b%2==0:
            for p in c:n('brass',p+12,t,q*(1.5 if b%4==0 else .5),108);n('strs',p,t,q*2,80)
def heroic(t0,q,beats):
    ch=[(52,59,64,67),(48,55,60,64),(55,62,67,71),(50,57,62,66)]
    for b in range(beats):
        c=ch[(b//2)%4];t=t0+b*q
        if b%2==0:
            for p in c:n('strs',p+12,t,q*2.1,92);n('brass',p,t,q*2,84);n('strs',p,t,q*2.1,88)
            n('timp',c[0]-12+(12 if c[0]<50 else 0),t,q*2,110);dr(CR,t,70)
        for i in range(2):n('piano',c[(b*2+i)%4]+12,t+i*q/2,q,80)
def tick(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;dr(RIM,t,100);dr(RIM,t+q/2,60);n('timp',40,t,q*.5,80)
        if b%4==0:[n('trem',p+b//4,t,q*4,78) for p in(52,64,65,71)]
def hit(t,ps=(40,52,59,64),v=120,d=1.):
    for p in ps:n('brass',p,t,d,v)
    for p in(28,40):n('low',p+12,t,d,v)
    n('timp',40,t,d,125);dr(CR,t,115);dr(K,t,125)
def cham(kind):
    # tema do Camaleao: vamp cromatico de espionagem + surdina e guitarra
    def f(t0,q,beats):
        drums(t0,q,beats,kind)
        up=[59,60,61,60]
        for b in range(beats):
            t=t0+b*q;c=up[(b//2)%4]
            n('bass',[40,40,47,40,43,42,47,46][b%8],t,q*.8,112)
            if b%2==0:
                for p in(52,c,64):n('strs',p,t,q*2,80)
                n('vib',c+12,t,q*1.8,84)
            n('gtr',c+12,t+q/2,q*.3,90);n('gtr',[64,67,66,64,71,70,67,66][b%8],t,q*.45,102)
            ml={0:[(0,76,.6),(.66,75,.3)],1:[(0,79,.9)],3:[(.5,78,.4)],4:[(0,76,.4),(.5,71,1.2)],6:[(.5,70,.3)],7:[(0,71,.8)]}
            for o,p,d in ml.get(b%8,[]):n('mute',p,t+o*q,d*q,100)
    return f
D={s['id']:s['d'] for s in T['scenes']}
sec('a1','a4',150,hook);hit(at['a3']+.3,(40,46,52,58),105,.4);sec('a4',at['a4']+1.3,150,rise);hit(at['a4']+1.36,(40,46,52,58),125,.6)
sec('b1','b3',122,comic);hit(at['b2']+.86,(55,59,62,67),100,.35);sec('b3','c1',132,triumph)
sec('c1','c2',118,sneak);sec('c2','c4',152,spy('fast'));hit(at['c3']+1.08,(40,46,52),120,.6);sec('c4','d1',160,spy('fast',up=2));hit(at['c4'],(42,54,61,66),120,.5)
sec('d1','d3',112,tense);hit(at['d3'],(40,46,52,58),125,.55);sec('d4','e1',124,comic)
sec('e1','e2',100,tense);hit(at['e2'],(40,47,52,59,61),122,.9);sec('e2','g1',118,cham('sneak'))
sec('g1','g4',124,tense);sec('g4','h1',118,cham('sneak'));sec('h1',at['h1']+D['h1'],150,spy('groove'))
sec('i1','i4',126,cham('swing'));hit(at['i1']+1.45,(40,46,52,58),112,.4);sec('i4','k1',150,rise)
sec('k1','k2',138,triumph);hit(at['k2']+.05,(40,46,52,58),125,.6);sec('k2','l1',110,tense)
sec('l1',at['l2']-.08,126,rise);hit(at['l2'],(43,55,62,67),127,.8);sec('l2','l6',158,spy('fast',up=3));sec('l6','m1',164,spy('fast',up=5));hit(at['l6']+.62,(45,52,57,61),122,.5)
sec('m1','m2',128,triumph);hit(at['m2']+.2,(43,55,62,67),115,.6)
hit(at['m3'],(40,46,52,58),127,.7);sec('m3','n1',150,spy('fast'));sec('n1','o1',88,drone)
sec('o1','p1',154,spy('fast',up=1));hit(at['o1']+.78,(41,53,60,65),120,.5);hit(at['o3']+1.7,(40,46,52,58),118,.4)
sec('p1','p2',112,comic);sec('p2','p3',118,cham('sneak'));sec('p3',at['p4']+.5,126,rise);hit(at['p4']+.55,(43,55,62,67),127,.8);sec('p4','q1',132,triumph)
sec('q1','r1',74,sad);sec('r1','r2',96,tense);sec('r2','s1',84,drone)
sec('s1','t1',124,comic);sec('t1',T['total']-1.0,132,triumph)
E9=T['total']-1.0
for p in(40,52,56,59,64,68,71,76):n('brass',p,E9,.9,120)
n('bass',28,E9,1,120);dr(CR,E9,120);dr(K,E9,125)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=10,value=dict(gtr=88,brass=52,vib=84,pizz=44,clar=80,mute=76,marim=48,strs=60,trem=70).get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True)
