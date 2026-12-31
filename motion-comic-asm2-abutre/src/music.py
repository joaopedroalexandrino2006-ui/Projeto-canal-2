import json,mido,subprocess,random
# perseguicao funk/espionagem anos 70 em re menor: baixo, clavinete, orgao, flauta, congas e metais
random.seed(9)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(bass=(0,33),clav=(1,7),brass=(2,61),strs=(3,48),trem=(4,44),org=(5,17),flute=(6,73),bari=(7,67),ep=(8,4),wah=(10,28),trb=(11,57),pizz=(12,45),timp=(13,47),harp=(14,46),tpt=(15,59))
VOL=dict(bass=118,clav=88,brass=98,strs=80,trem=84,org=70,flute=100,bari=98,ep=92,wah=80,trb=96,pizz=98,timp=115,harp=90,tpt=94)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,OH,CR,RD,TL,TM,TH,RIM,SHK,CH_,CO,CL,BH,BL,TAMB=36,38,42,46,49,51,41,45,48,37,70,62,63,64,60,61,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
def kit(t0,q,beats,lv=1.,fill=True):
    kp=[0,.75,2.5,3.75];sp=[1,3];gh=[1.75,2.25]
    for b in range(beats):
        t=t0+b*q;m=b%4
        for x in kp:
            if int(x)==m:dr(K,t+(x-m)*q,112*lv)
        if m in sp:dr(SN,t,108*lv)
        for x in gh:
            if int(x)==m:dr(SN,t+(x-m)*q,42*lv)
        for h in range(4):dr(HH if not(m==3 and h==2) else OH,t+h*q/4,(78,42,60,46)[h]*lv)
        for h,p,v in((0,CO,85),(.5,CH_,60),(.75,CO,78),(.25,CL,50)):dr(p,t+h*q,v*lv)
    if fill and beats>=8:
        t=t0+(beats-1)*q
        for i,p in enumerate((SN,TH,TM,TL)):dr(p,t+i*q/4,98+i*6)
    dr(CR,t0,92)
D_=38
RIFF=[(0,0),(.75,0),(1,12),(1.5,10),(2,7),(2.75,5),(3,6),(3.5,7)]
def bassl(t0,q,beats,up,v=112):
    for b in range(beats):
        for x,p in RIFF:
            if int(x)==b%4:n('bass',D_-(0 if p<8 else 12)+p+up,t0+(b+x-int(x))*q,q*.38,v)
def chase(up=0,mel=True,lv=1.):
    def f(t0,q,beats):
        kit(t0,q,beats,lv);bassl(t0,q,beats,up)
        for b in range(beats):
            t=t0+b*q;m=b%4
            for h,p in((0,62),(.25,65),(.75,69 if m%2 else 67)):n('clav',p+up,t+h*q,q*.18,98 if h==0 else 78)
            if m==1 or m==3:
                for p in(65,69,72):n('wah',p+up,t+q/2,q*.15,86)
            if mel:
                for x,p,d in((0,74,.7),(.75,77,.2),(1,79,.7),(2.5,80,.2),(2.75,79,.2),(3,77,.4),(3.5,74,.45)) if (b//4)%2==0 else ((0,72,.4),(.5,74,1.3),(2.5,69,.4),(3,68,.4),(3.5,67,.4)):
                    if int(x)==m:
                        n('tpt',p+up,t+(x-m)*q,d*q,108);n('trb',p-12+up,t+(x-m)*q,d*q,96)
            if m==3:
                for p in(50,57,62,65,69):n('brass',p+up,t+q/2,q*.3,112)
    return f
def strut(up=0):
    # apresentacao do Abutre: sax baritono pesado + flauta
    def f(t0,q,beats):
        kit(t0,q,beats,.9)
        for b in range(beats):
            t=t0+b*q;m=b%4
            for x,p,d in((0,38,.5),(.75,38,.2),(1.5,41,.4),(2,43,.5),(2.75,44,.2),(3,43,.3),(3.5,41,.3)):
                if int(x)==m:n('bari',p+up,t+(x-m)*q,d*q,112);n('bass',p+up,t+(x-m)*q,d*q,108)
            for x,p,d in((0,81,.4),(.5,80,.4),(1,81,.8),(2.5,77,.4),(3,74,.9)):
                if int(x)==m:n('flute',p+up,t+(x-m)*q,d*q,104)
            if m==0:[n('org',p+up,t,q*3.6,80) for p in(62,65,69)]
    return f
def sneak(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%8
        n('bass',[38,41,43,44,45,44,43,41][m],t,q*.8,108);dr(RIM,t+q/2,70);dr(SHK,t,64);dr(SHK,t+q/2,48);dr(CO if b%2 else CL,t+q*.75,72)
        if m in(0,4):[n('ep',p,t,q*3.4,82) for p in((62,65,69,72) if m==0 else (61,65,69,71))]
        for x,p,d in((0,74,.4),(.66,73,.3),(1,74,.5),(2,81,.9),(4,80,.4),(4.66,77,.3),(5,74,.5),(6,69,1.2)):
            if int(x)==m:n('flute',p,t+(x-m)*q,d*q,98)
def comic(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%4
        n('bari',(38,33,43,33)[m],t,q*.5,104);dr(K if m%2==0 else RIM,t,88);dr(HH,t+q/2,60)
        for x,p in((0,74),(.5,77),(1,76),(1.5,73),(2,74),(3,69),(3.5,70)):
            if int(x)==m:n('pizz',p,t+(x-m)*q,q*.3,104);n('flute',p+12,t+(x-m)*q,q*.25,72)
def water(t0,q,beats):
    # preso na caixa d'agua: tensao
    for b in range(beats):
        t=t0+b*q
        for i in range(4):n('harp',[50,57,62,65,68,65,62,57][(b*4+i)%8]+12,t+i*q/4,q*.6,84);n('bass',26+12+[0,0,1,1][(b//2)%4],t+i*q/4,q/5,96)
        dr(K,t,105);dr(HH,t+q/2,64);dr(CO,t+q*.75,74)
        if b%2:dr(SN,t,88)
        if b%4==0:
            for p in(50,57,62,68):n('trem',p,t,q*4,84)
            for p in(38,45,50):n('trb',p,t,q*2.5,96)
def rise(t0,q,beats):
    for b in range(beats):
        t=t0+b*q
        n('timp',38,t,q*.5,88+b*3);dr(K,t,100)
        for i in range(4):n('clav',62+b+(i%2)*3,t+i*q/4,q/5,84+b*3);dr(SN,t+i*q/4,34+b*8);n('bass',38+b//2,t+i*q/4,q/5,100)
        if b%4==0:[n('trem',p+b//2,t,q*4,88) for p in(62,65,68)]
def science(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%8
        for i in range(4):n('ep',[62,69,74,77,81,77,74,69][(b*4+i)%8]+[0,0,-1,-1][(b//2)%4],t+i*q/4,q*.5,88)
        n('bass',[38,38,37,37,36,36,43,45][m],t,q*.9,108);dr(K,t,90);dr(HH,t+q/2,62);dr(CO,t+q*.25,60)
        if b%2:dr(RIM,t,92)
        if b%4==0:[n('strs',p,t,q*4,78) for p in(62,65,69)];n('tpt',81,t,q*1.4,86);n('tpt',80,t+q*1.5,q*1.4,80)
def warm(t0,q,beats):
    ch=[(50,57,62,66),(55,59,62,67),(47,54,62,66),(57,61,64,69)]
    kit(t0,q,beats,.8,False)
    for b in range(beats):
        c=ch[(b//2)%4];t=t0+b*q
        n('bass',c[0]-12,t,q*.7,108)
        for i in range(2):n('ep',c[(b*2+i)%4]+12,t+i*q/2,q*.8,92)
        if b%2==0:
            for p in c:n('strs',p+12,t,q*2,84);n('org',p,t,q*1.9,72)
        n('flute',[78,81,79,78,76,74,76,73][b%8],t,q*.85,96)
def jail(t0,q,beats):
    for p in(26,38,45):n('strs',p+12,t0,q*beats,82)
    for b in range(beats):
        t=t0+b*q;dr(RIM,t,78);n('timp',38,t,q*.4,78)
        for x,p,d in((0,74,.8),(1,73,.8),(2,74,.5),(2.5,77,.5),(3,76,.9)):
            if int(x)==b%4:n('flute',p-12,t+(x-b%4)*q,d*q,96)
        if b%4==0:[n('trem',p,t,q*4,74) for p in(62,65,68)]
def hit(t,ps=(38,50,57,62,65),v=122,d=.9):
    for p in ps:n('brass',p,t,d,v)
    for p in(38,45):n('trb',p,t,d,v)
    n('bass',26+12,t,d,122);n('timp',38,t,d,125);dr(CR,t,115);dr(K,t,125)
D={s['id']:s['d'] for s in T['scenes']}
hit(0.02,(38,50,56,62,68),120,1.2);sec('a1','a3',132,water);sec('a3','a4',140,rise);hit(at['a4']+.02,(38,50,57,62,65),124,.6);sec('a4','b1',116,comic)
sec('b1','c1',120,strut());sec('c1',at['c2']+.86,116,warm)
sec('c3',at['d1'],138,chase(0));sec('d1',at['d1']+1.62,112,sneak);sec('d2','d3',150,rise)
hit(at['d3']+.02,(38,50,56,62,68),127,.5);sec(at['d3']+.5,'e1',148,chase(0));hit(at['d4']+1.0,(41,53,60,65),120,.4)
sec('e1','e3',126,water);sec('e3','e5',140,rise);hit(at['e5']+.03,(43,55,62,67,71),124,.35);hit(at['e6']+.05,(45,57,64,69,73),127,.6)
sec('f1','f2',114,warm);sec('f2','g1',116,comic)
sec('g1','g3',108,sneak);sec('g3','g4',132,rise);hit(at['g4']+.02,(38,50,56,62,68),124,.5);sec(at['g4']+.36,'h1',122,strut());sec('h1','i1',140,chase(0))
sec('i1','i2',146,chase(1));sec('i2','i3',150,rise);sec('i3','i4',148,chase(3));sec('i4','i5',116,science);sec('i5',at['i5']+.42,140,rise);hit(at['i6']+.02,(41,53,60,65,69),127,.7);sec(at['i6']+.6,'j1',150,chase(3,False))
sec('j1','k1',112,science);sec('k1','k2',150,chase(5));hit(at['k2']+.44,(43,55,62,67,71),124,.45);sec('k3',at['k3']+1.6,112,comic)
sec('l1','m1',116,warm);sec('m1','n1',84,jail);sec('n1','n2',132,chase(0,False));sec('n2',at['n2']+1.3,140,rise);sec(at['n2']+1.32,T['total']-.95,150,chase(2))
E9=T['total']-.93
hit(E9,(40,52,59,64,67,74),124,.75)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=10,value=dict(clav=92,brass=52,flute=80,pizz=44,wah=36,tpt=76,org=46,strs=60,ep=84,harp=40).get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True)
