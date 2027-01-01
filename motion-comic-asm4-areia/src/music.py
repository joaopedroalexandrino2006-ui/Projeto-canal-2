import json,mido,subprocess,random
# faroeste de deserto: guitarra twang, assobio, trompete mariachi, sinos e coro em la frigio dominante (escala arabe), galope na acao
random.seed(7)
T=json.load(open('timeline.json'));at={s['id']:s['s'] for s in T['scenes']};end=T['total']
PPQ=480;ev=[]
CH=dict(bass=(0,34),twang=(1,26),mute=(2,28),sitar=(3,104),whis=(4,78),tpt=(5,56),tpt2=(6,56),strs=(7,48),trem=(8,44),choir=(10,52),bell=(11,14),harm=(12,22),tuba=(13,58),timp=(14,47),banjo=(15,105))
VOL=dict(bass=112,twang=108,mute=92,sitar=92,whis=92,tpt=100,tpt2=88,strs=82,trem=84,choir=92,bell=92,harm=96,tuba=104,timp=112,banjo=92)
PAN=dict(twang=44,mute=84,sitar=36,whis=70,tpt=54,tpt2=76,strs=70,choir=60,bell=90,harm=50,banjo=40)
def n(i,p,t,d,v=95):
    ch=CH[i][0];v=max(1,min(127,int(v+random.randint(-6,6))));ev.append((t,1,mido.Message('note_on',channel=ch,note=p,velocity=v)));ev.append((t+d,0,mido.Message('note_off',channel=ch,note=p)))
def dr(p,t,v=100):
    ev.append((max(0,t+random.uniform(-.003,.003)),1,mido.Message('note_on',channel=9,note=p,velocity=max(1,min(127,int(v+random.randint(-7,5)))))));ev.append((max(0,t)+.1,0,mido.Message('note_off',channel=9,note=p)))
K,SN,HH,CR,RIM,COW,CLV,CO,CM,CL,TIH,TIL,MAR,SHK,GUI,CAS,TAM=36,38,42,49,37,56,75,63,62,64,65,66,70,82,73,85,54
def sec(a,b,bpm,f):
    a=at.get(a,a);b=at.get(b,b) if isinstance(b,str) else b
    bars=max(1,round((b-a)/(240/bpm)*2)/2);q=(b-a)/(bars*4);f(a,q,int(bars*4))
# acordes: La maior / Sib (cor arabe) / Re menor
CHD=[(45,(57,61,64)),(46,(58,62,65)),(45,(57,61,64)),(43,(58,62,67))]
TH=[((0,69,.45),(.5,70,.22),(.75,73,.22),(1,76,1.4),(2.5,74,.25),(2.75,73,.2),(3,70,.9)),((0,73,.45),(.5,74,.22),(.75,76,.22),(1,77,1.4),(2.5,76,.25),(2.75,74,.2),(3,73,.9)),
    ((0,76,.45),(.5,77,.22),(.75,79,.22),(1,81,1.4),(2.5,79,.25),(2.75,77,.2),(3,76,.9)),((0,74,.3),(.33,73,.3),(.66,70,.3),(1,73,.9),(2,70,.9),(3,69,.95))]
def gallop(shift=0,lead='twang',big=False):
    def f(t0,q,beats):
        for b in range(beats):
            t=t0+b*q;m=b%4;r,c=CHD[(b//4)%4];r+=shift;c=[p+shift for p in c]
            for x in(0,.5,.75):n('bass',r-12 if x else r,t+x*q,q*.22,112);[n('mute',p,t+x*q,q*.16,88) for p in c[:2]]
            dr(K,t,108);dr(K,t+q*.75,70);dr(SN if m in(1,3) else TIL,t+q*.5,88);dr(TAM,t+q*.25,46);dr(TAM,t+q*.75,54);dr(HH,t+q*.5,58)
            if m in(1,3):dr(SN,t,92);dr(37,t+q*.25,50)
            for x,p,d in TH[(b//4)%4]:
                if int(x)==m:
                    n(lead,p+shift-(12 if lead=='twang' else 0),t+(x-m)*q,q*d,112)
                    if big:n('tpt2',p+shift-(4 if p%12 in(1,4) else 3),t+(x-m)*q,q*d,92);n('whis',p+shift+12,t+(x-m)*q,q*d,72)
            if b%4==0:[n('choir' if big else 'strs',p+(12 if big else 0),t,q*3.8,88 if big else 66) for p in c]
            if big and m==0:n('bell',r+24,t,q*3,92);dr(CR,t,84) if b%8==0 else 0
            if b%8==7:[dr(TIH if i%2 else TIL,t+i*q/4,90+6*i) for i in range(4)]
    return f
def duel(t0,q,beats):
    # duelo no deserto: arpejo de sitar, sinos, assobio
    for b in range(beats):
        t=t0+b*q;m=b%4;c=((57,61,64,61),(58,62,65,62))[(b//4)%2]
        for i in range(4):n('sitar',c[i]+(0 if i<3 else 12),t+i*q/4,q*.3,88-6*(i%2))
        n('bass',33+(b//4)%2 if m%2==0 else 40,t,q*.8,104);dr(MAR,t+q*.5,50);dr(85,t+q*.75,60);dr(65,t,70)
        if m==0:n('bell',69 if b%8==0 else 70,t,q*3.5,96);[n('trem',p,t,q*3.8,70) for p in c[:3]]
        for x,p,d in TH[(b//4)%4]:
            if int(x)==m:n('whis',p+12,t+(x-m)*q,q*d,98)
def rise(t0,q,beats):
    N=beats*2;S_=(57,58,61,62,64,65,67,69,70,73,74,76)
    for i in range(N):
        u=i/N;t=t0+i*q/2;v=62+52*u;p=S_[int(u*11.9)]
        for x in(0,.25):n('mute',p,t+x*q,q*.16,v)
        n('trem',p+12,t,q*.5,v);n('bass',33,t,q*.4,v);dr(SN,t,40+72*u);dr(SN,t+q*.25,30+66*u);n('timp',45,t,q*.3,v)
def boogie(t0,q,beats):
    # rockabilly da escola: baixo andante, banjo e guitarra
    for b in range(beats):
        t=t0+b*q;m=b%4;r=(45,45,50,52)[(b//4)%4]
        n('bass',r-12+(0,4,7,9)[m],t,q*.45,116);n('bass',r-12+(0,4,7,9)[m],t+q*.5,q*.35,84)
        dr(K,t,96 if m%2==0 else 50);dr(SN,t,100 if m%2 else 0) if m%2 else 0;dr(HH,t,64);dr(HH,t+q*.5,54)
        for i,p in enumerate((12,16,19,16)):n('banjo',r+p,t+i*q/4,q*.22,86)
        [n('mute',r+p,t+q*.5,q*.15,92) for p in(12,16,19)]
        for x,p in((0,0),(.5,3),(1,4),(1.5,7),(2.5,9),(3,7),(3.5,4)):
            if int(x)==m:n('twang',r+12+p,t+(x-m)*q,q*.35,108)
def march(t0,q,beats):
    # formatura: tuba e trompete em la maior
    for b in range(beats):
        t=t0+b*q;m=b%4;n('tuba',(45,40)[b%2],t,q*.5,112);[n('mute',p,t+q*.5,q*.2,80) for p in(57,61,64)];dr(K if m%2==0 else SN,t,86);dr(SN,t+q*.5,48);dr(SN,t+q*.75,44)
        for x,p,d in((0,69,.9),(1,73,.45),(1.5,74,.45),(2,76,.9),(3,73,.9)):
            if int(x)==m:n('tpt',p,t+(x-m)*q,q*d,102);n('tpt2',p-5,t+(x-m)*q,q*d,84);n('strs',p,t+(x-m)*q,q*d,70)
def sad(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;c=((50,57,62,65),(45,57,61,64))[(b//4)%2]
        for i in range(2):n('twang',c[(b*2+i)%4],t+i*q/2,q*.9,74)
        if b%4==0:[n('strs',p,t,q*3.9,72) for p in c[1:]]
        for x,p,d in((0,74,.9),(1,77,1.4),(2.5,76,.45),(3,74,.9),(4,73,1.4),(5.5,74,.45),(6,76,.9),(7,69,.9)):
            if int(x)==b%8:n('harm',p,t+(x-b%8)*q,q*d,100)
def sneak(t0,q,beats):
    for b in range(beats):
        t=t0+b*q;m=b%8
        n('mute',(45,49,52,49,46,50,53,50)[m],t,q*.3,106);n('bass',(33,37,40,37,34,38,41,38)[m],t,q*.4,104);dr(85,t+q*.5,62);dr(MAR,t+q*.25,44);dr(MAR,t+q*.75,44)
        if m%2==0:n('banjo',(69,70,73,70)[m//2],t+q*.5,q*.3,96);n('sitar',(57,58,61,58)[m//2],t+q*.5,q*.5,86)
def hit(t,ps=(45,57,61,64,69),v=122,d=.9):
    for p in ps:n('tpt',p+12,t,d*.8,v-10);n('twang',p,t,d*1.3,v);n('strs',p,t,d,98);n('choir',p+12,t,d,84)
    n('tuba',33,t,d,v);n('bass',33,t,d,122);n('bell',69,t,d*2,100);n('timp',45,t,d,125);dr(CR,t,110);dr(K,t,125);dr(TIL,t,116)
DIM=(46,57,58,62,65,70);MAJ=(45,57,61,64,69);A=at
sec(.02,A['a1']+1.0,160,rise);hit(A['a1']+1.12,DIM,127,.4);hit(A['a2']+.24,MAJ,127,.8);sec(A['a2']+.9,'a5',96,sneak)
hit(A['a5']+.02,MAJ,127,.6);sec(A['a5']+.3,'b1',164,gallop(0,'tpt',True));sec('b1','b3',100,duel);sec('b3',A['b4']-.1,150,rise)
hit(A['b4']+.02,DIM,127,1.3);sec('b5','c1',92,duel);sec('c1','d1',126,sneak)
sec('d1','d4',160,gallop());hit(A['d4']+.03,MAJ,122,.5);sec(A['d4']+.4,'e1',160,gallop());sec('e1','f1',176,boogie)
sec('f1','f3',120,duel);sec('f3','f4',112,sneak);hit(A['f4']+.02,MAJ,112,.4);sec('f4','f6',112,march);hit(A['f6']+.1,DIM,118,.5);sec(A['f6']+.6,A['g1']-.05,150,rise)
sec('g1','g5',172,gallop(0,'tpt'));sec('g5','h1',150,rise);sec('h1','h2',126,sneak);sec('h2',A['h3']+.3,150,rise)
hit(A['h3']+.42,MAJ,127,.6);sec(A['h3']+.7,'i1',172,gallop(2,'tpt',True));sec('i1','i3',84,sad);sec('i3','j1',100,duel)
sec('j1','j2',126,sneak);sec('j2','j3',172,boogie);sec('j3',A['j4']-.1,150,rise);sec('j4',A['j4']+2.2,168,gallop(0,'tpt',True));hit(A['j4']+2.24,MAJ,124,.6)
mf=mido.MidiFile(ticks_per_beat=PPQ);tr=mido.MidiTrack();mf.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
for k,(c,p) in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=p,time=0));tr.append(mido.Message('control_change',channel=c,control=7,value=VOL[k],time=0))
    tr.append(mido.Message('control_change',channel=c,control=91,value=95 if k in('whis','bell','strs','harm','choir') else 45,time=0));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(k,64),time=0))
last=0
for t,_,m in sorted(ev,key=lambda x:(x[0],x[1])):
    tk=int(max(0,t)*960);tr.append(m.copy(time=max(0,tk-last)));last=max(last,tk)
mf.save('audio/m.mid')
subprocess.run('fluidsynth -ni -q -r 48000 -g 0.55 -R 1 -C 0 -F audio/music_raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/m.mid',shell=True);print('ok')
