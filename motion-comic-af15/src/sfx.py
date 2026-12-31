import numpy as np,json,scipy.signal as sg,soundfile as sf
SR=48000;rg=np.random.default_rng(3);T=json.load(open('timeline.json'));SC={s['id']:s for s in T['scenes']};N=int((T['total'])*SR)+SR
bus=np.zeros((N,2))
tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rg.standard_normal(int(d*SR))
def bp(x,a,b,o=2):return sg.sosfilt(sg.butter(o,[a,min(b,23000)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x)
norm=lambda x:x/(np.abs(x).max()+1e-9)
def sweep(f0,f1,d,p=1):t=tt(d);f=f0*(f1/f0)**((t/d)**p);return np.sin(2*np.pi*np.cumsum(f)/SR)
def whoosh(d=.42,lo=300,hi=3800):
    n=nz(d);t=np.linspace(0,1,len(n));out=np.zeros(len(n));e=np.exp(-((t-.55)/.2)**2)
    for i,c in enumerate(np.geomspace(lo,hi,7)):out+=bp(n,c*.8,c*1.25)*np.exp(-((t-(.2+.6*np.sin(i/6*np.pi/2)))/.2)**2)
    return norm(out*e)
def boom(d=1.1,f=95,cr=.5):
    t=tt(d);x=sweep(f*2.2,f*.38,d,.35)*np.exp(-t*4.5)+cr*lp(nz(d),2600)*np.exp(-t*16)+.25*hp(nz(d),2500)*np.exp(-t*60)
    return norm(np.tanh(x*2.4))
def pop(f=520):t=tt(.11);return sweep(f,f*2.3,.11)*np.exp(-t*32)
def click(f=2200):t=tt(.05);return norm((np.sin(2*np.pi*f*t)+.7*bp(nz(.05),1500,7000))*np.exp(-t*130))
def debris(d=1.3,lo=200,hi=2400,n=46):
    x=np.zeros(int(d*SR))
    for i in range(n):
        p=int((rg.random()**1.7)*(d-.13)*SR);q=.05+.07*rg.random();e=tt(q);f=rg.uniform(lo,hi);b=bp(nz(q),f*.7,f*1.4)*np.exp(-e*50);x[p:p+len(b)]+=b*rg.uniform(.3,1)*(1-p/SR/d*.7)
    return norm(x)
def glass(d=1.2):
    x=hp(nz(d),3500)*np.exp(-tt(d)*18)*.8
    for i in range(60):
        p=int((rg.random()**1.8)*(d-.32)*SR);q=.3;t=tt(q);f=rg.uniform(2400,9500);b=np.sin(2*np.pi*f*t)*np.exp(-t*rg.uniform(18,45));x[p:p+len(b)]+=b*rg.uniform(.08,.3)
    return norm(x)
def roar(d=.95,f=74):
    t=tt(d);fm=f*(1+.35*np.sin(np.pi*t/d))*(1+.05*np.sin(2*np.pi*27*t));s=sg.sawtooth(2*np.pi*np.cumsum(fm)/SR)+.7*nz(d)
    x=bp(s,180,700)*1.4+bp(s,900,2100)*.8+lp(s,200)*.6
    return norm(np.tanh(x*2)*(.6+.4*np.sin(2*np.pi*31*t))*np.sin(np.pi*np.clip(t/d,0,1))**.5)
def laser(d=1.3):
    t=tt(d);f=170+900*np.exp(-t*9)+25*np.sin(2*np.pi*43*t);x=sg.sawtooth(2*np.pi*np.cumsum(f)/SR)+sg.square(2*np.pi*np.cumsum(f*1.503)/SR)*.5+.6*bp(nz(d),1500,8000)*(.5+.5*np.sign(np.sin(2*np.pi*50*t)))
    return norm(np.tanh(x)*np.minimum(1,(d-t)*5))
def ring(d=.7):
    t=tt(d);h=np.exp(-((t*22)%1)*3);return norm(sum(a*np.sin(2*np.pi*f*t) for f,a in((1180,1),(1490,.8),(2950,.4),(3710,.25)))*h*np.minimum(1,(d-t)*12))
def bubbles(d=2.6):
    x=lp(nz(d),320)*.8
    for i in range(34):
        q=.09;p=int(rg.random()*(d-q)*SR);f=rg.uniform(260,900);b=sweep(f,f*1.9,q)*np.hanning(int(q*SR));x[p:p+len(b)]+=b*rg.uniform(.1,.4)
    t=tt(d);return norm(x*np.minimum(1,np.minimum(t*8,(d-t)*8)))
def splash(d=.9):t=tt(d);return norm(bp(nz(d),500,7000)*np.minimum(1,t*30)*np.exp(-t*5)+.6*bubbles(d))
def beep(f=980,d=.11):t=tt(d);return np.sin(2*np.pi*f*t)*np.minimum(1,np.minimum(t*200,(d-t)*200))
def ping(f=1250,d=.9):t=tt(d);return np.sin(2*np.pi*f*t)*np.exp(-t*5)
def sense(d=1.3):
    t=tt(d);x=sum(np.sin(2*np.pi*f*(1+.012*np.sin(2*np.pi*9*t))*t)*(.5+.5*np.sin(2*np.pi*(13+i*2.3)*t)) for i,f in enumerate((1760,1865,2637,2794,3520)));return norm(x*np.minimum(1,t*9)*np.minimum(1,(d-t)*4))
def step(m=1.):t=tt(.55);x=boom(.55,70,.4)+.35*m*sum(np.sin(2*np.pi*f*t)*np.exp(-t*(11+i*4)) for i,f in enumerate((213,347,561,908,1423)));return norm(x)
def engine(d):t=tt(d);f=46+3*np.sin(2*np.pi*.8*t);x=lp(sg.sawtooth(2*np.pi*np.cumsum(f)/SR)+.5*sg.square(2*np.pi*np.cumsum(f*1.5)/SR),520)+.25*lp(nz(d),700);return norm(x*np.minimum(1,np.minimum(t*5,(d-t)*5)))
def horn():t=tt(.42);return norm(lp(sg.sawtooth(2*np.pi*311*t)+sg.sawtooth(2*np.pi*392*t),2500)*np.minimum(1,np.minimum(t*60,(.42-t)*30)))
def page():t=tt(.16);return norm(bp(nz(.16),1400,8000)*np.sin(np.pi*t/.16)**2)
def scrib(d=.45):t=tt(d);return norm(bp(nz(d),1800,5200)*(.35+.65*np.abs(np.sin(2*np.pi*5.5*t))))
def glitch(d=1.2):
    n=int(d*SR);x=np.zeros(n);p=0
    while p<n-100:
        L_=int(rg.uniform(.02,.09)*SR);L_=min(L_,n-p);t=np.arange(L_)/SR;m=rg.integers(4)
        x[p:p+L_]=[sg.square(2*np.pi*rg.uniform(60,1900)*t)*.6,np.round(rg.standard_normal(L_)*2)/4,np.zeros(L_),sg.sawtooth(2*np.pi*55*t)][m];p+=L_
    return norm(hp(x,90)*np.linspace(1,.35,n))
def down(d=1.):t=tt(d);return norm(lp(sg.sawtooth(2*np.pi*np.cumsum(420*np.exp(-t*3.2)+22)/SR),1800)*np.minimum(1,(d-t)*5))
def riser(d):t=tt(d);x=bp(nz(d),700,6000)*(t/d)**2+.5*sweep(140,950,d,1.6)*(t/d)**1.5;return norm(x)
def tear(d=.7):t=tt(d);return norm(np.tanh(3*bp(nz(d),500,5200)*(.3+.7*np.abs(np.sin(2*np.pi*(17+40*t)*t)))+.8*sweep(520,1500,d)*np.sin(2*np.pi*73*t))*np.minimum(1,(d-t)*5))
def crackle(d=.5):x=nz(d)*(rg.random(int(d*SR))>.985);return norm(bp(x,900,7000))
def kaching():return norm(np.pad(click(3000),(0,int(.65*SR)-int(.05*SR)))+.8*np.pad(ping(2637,.55)+ping(3322,.55),(int(.1*SR),0)))
def fizz(d=.5):t=tt(d);return norm(hp(nz(d),2500)*np.exp(-t*7)*(np.sin(2*np.pi*(26-30*t)*t)>0))
def heart(f=58):a=sweep(f*1.6,f*.7,.18)*np.hanning(int(.18*SR));b=np.zeros(int(.48*SR));b[:len(a)]+=a;b[int(.24*SR):int(.24*SR)+len(a)]+=.7*a;return norm(b)
def snore(d=.8):t=tt(d);return norm(bp(nz(d),160,900)*np.sin(np.pi*t/d)**2*(.5+.5*sg.sawtooth(2*np.pi*31*t)))
def put(x,t,g=.5,pan=0.):
    i=int(max(0,t)*SR);x=x[:max(0,N-i)];bus[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2*1)*1.2;bus[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.2
at=lambda id,o:SC[id]['s']+o
for s in T['scenes'][1:]:
    if s['tr'].startswith('whip') or s['tr']=='split':put(whoosh(.45),s['s']-.24,.42,{'whipL':-.3,'whipR':.3}.get(s['tr'],0))
    elif s['tr']=='zoom':put(whoosh(.55,200,2400),s['s']-.32,.5)
    elif s['tr']=='flash':put(boom(.6,140,.7),s['s'],.4);put(hp(nz(.3),3000)*np.exp(-tt(.3)*14)*.3,s['s'],.35)

def siren(d):t=tt(d);f=720+260*np.sin(2*np.pi*.55*t);return norm(lp(sg.sawtooth(2*np.pi*np.cumsum(f)/SR),1900)*np.minimum(1,np.minimum(t*2,(d-t)*3)))
def laugh(d=1.2,k_=1):
    x=np.zeros(int(d*SR))
    for i in range(int(d/.17)):
        q=.12;t=tt(q)
        for v in range(5):
            f=rg.uniform(150,330);s=sg.sawtooth(2*np.pi*f*(1-.12*t/q)*t)+.5*nz(q);b_=(bp(s,600,1100)+.6*bp(s,1700,2600))*np.hanning(len(t));p=int((i*.17+rg.uniform(0,.03))*SR)
            if p+len(b_)<len(x):x[p:p+len(b_)]+=b_
    return norm(x)
def cam():return norm(np.r_[click(2600),np.zeros(int(.05*SR)),click(1500)])
def cricket(d=.9):t=tt(d);return norm(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*34*t)>0)*((t*2.4)%1<.55))
def rew(d):t=tt(d);f=900+700*np.sin(2*np.pi*7*t)+500*t;return norm(lp(sg.square(2*np.pi*np.cumsum(f)/SR),5000)*.5+.5*bp(nz(d),1500,7000)*(.5+.5*np.sin(2*np.pi*18*t)))
def ding():return norm(np.pad(ping(1568,1),(0,0))+.7*ping(2349,1))
def thwip(d=.32):t=tt(d);return norm(hp(nz(d),2200)*np.exp(-((t-.05)/.05)**2)+.7*sweep(2600,500,d)*np.exp(-t*16)+.5*bp(nz(d),900,3000)*np.exp(-t*14))
def honk(d=.5):t=tt(d);return norm(lp(sg.sawtooth(2*np.pi*349*t)+sg.sawtooth(2*np.pi*440*t),3200)*np.minimum(1,np.minimum(t*60,(d-t)*25)))
def skid(d=.7):t=tt(d);return norm(bp(nz(d),1500,2600)*(.6+.4*np.sin(2*np.pi*70*t))*np.minimum(1,(d-t)*4))
def crowd(d):t=tt(d);x=sum(bp(nz(d),a,b)*(1+.5*np.sin(2*np.pi*rg.uniform(1,4)*t+i)) for i,(a,b) in enumerate(((300,700),(700,1400),(1500,2800))));return norm(x*np.minimum(1,np.minimum(t*5,(d-t)*4)))
def crunch(d=.6):return norm(np.tanh(3*debris(d,250,2600,60))+.5*sum(np.sin(2*np.pi*f*tt(d))*np.exp(-tt(d)*9) for f in(311,523,887)))
run_=lambda id,a,b,g,st=.23:[(id,a+i*st,step(.0),g) for i in range(int((b-a)/st))]
E_=run_('h1',.05,1.9,.35)+run_('e1',.2,2.1,.28,.39)+run_('e2',0,1.4,.25)+run_('b1',.1,1.3,.2,.14)+[
('h1',0,boom(.9,90,.8),.6),('h1',.25,scrib(.32),.4),('h2',.15,whoosh(.7,250,2800),.55),('h2',.96,pop(700),.4),('h3',.0,down(.7),.3),('h3',.7,cricket(.8),.22),
('h4',0,boom(1.6,60,.9),1),('h4',.72,glass(1.3),.6),('h4',1.9,riser(.62),.4),
('t1',.05,whoosh(.5),.5),('t1',.42,step(.0),.6),('t1',1.42,whoosh(.4),.45),('t1',1.5,boom(.7,110),.45),('t2',.08,boom(1,75,.7),.75),
('s1',1.15,pop(),.3),('s2',.25,laugh(1.45),.42),('s2',.35,pop(),.25),('s2',.6,pop(600),.25),('s3',.42,boom(.4,150),.4),('s3',.5,sweep(520,160,.9)*np.linspace(.8,0,int(.9*SR)),.22),('s3',.6,whoosh(.6),.25),
('s4',.12,whoosh(.25),.45),('s4',.32,boom(.9,100,.9),.9),('s4',.5,whoosh(.7,300,2600),.3),
('f2',0,whoosh(.4,200,1500),.2),('f3',0,whoosh(.4,200,1500),.2),('f4',0,cam(),.7),('f4',.16,boom(.7,90),.55),
('a1',.5,whoosh(.9,200,1500),.25),('a2',.1,whoosh(1.0,250,1400),.3),('a2',1.1,sense(.9),.14),('a3',0,laser(1.4),.38),('a3',.1,crackle(1.3),.45),('a3',.3,riser(1.2),.4),
('a4',0,boom(1,95,1),.95),('a4',.0,crackle(.6),.5),('a5',0,heart(),.7),('a5',.1,sense(.7),.25),('a5',.45,heart(),.6),('a6',0,sweep(300,620,1.3)*np.sin(2*np.pi*3*tt(1.3))*.8,.16),('a6',.1,laugh(1.1),.16),
('a7',.1,honk(.45),.38),('a7',.0,engine(1.9),.35),('a7',.7,honk(.8),.45),('a7',.9,skid(.9),.32),('a8',0,whoosh(.7,300,4200),.6),('a8',0,engine(.8),.3),('a9',.28,boom(.7,120,.8),.8),('a9',.32,thwip(),.3),
('b1',.15,whoosh(1.2,250,3500),.4),('b2',1.3,riser(.75),.3),('b2',2.05,crunch(),.8),('b2',2.05,boom(.9,110,.6),.7),('b3',0,sense(1.6),.22),('b3',.1,heart(),.5),('b3',.9,heart(),.5),('b4',0,whoosh(1.1,150,700),.25),
('b5',0,boom(1,75,1),1),('b5',.03,click(),.3),('b6',.42,kaching(),.6),('b6',.75,kaching(),.35),
('r1',0,crowd(2.6),.24),('r1',.95,whoosh(.6),.3),('r2',.32,boom(1.1,65,.8),.85),('r2',.95,step(),.6),('r2',0,crowd(1.5),.25),('r3',.05,whoosh(.4),.45),('r3',.47,boom(.8,95,.8),.85),('r4',.0,boom(.6,110,.6),.55),('r4',0,crowd(.65),.3),('r5',0,whoosh(1.3,250,3000),.35),('r5',0,crowd(1.6),.32),('r5',.8,pop(800),.35),
('p1',.5,sense(.4),.12),('p1',.7,pop(),.25),('p2',.6,beep(1200,.09),.3),('p2',.72,beep(1700,.16),.3),('p2',.15,kaching(),.25),
('u1',.3,whoosh(.9,250,1800),.25),('u2',.96,thwip(),.8),('u2',1.05,thwip(),.6),('u2',1.25,whoosh(.5),.35),('u3',0,riser(.74),.6),('u4',0,boom(1.4,65,1),.95),('u4',.05,crowd(1.2),.4),
('v1',.0,whoosh(.3),.35),('v1',.3,page(),.6),('v1',.34,whoosh(.3),.35),('v1',.64,page(),.6),('v1',.68,whoosh(.3),.35),('v1',.98,step(.0),.6),('v1',0,crowd(1.4),.25),('v2',0,crowd(1.7),.4),
('e1',.0,down(.8),.3),('e2',1.0,boom(.5,130),.4),('e3',.3,whoosh(.65,200,2200),.5),('e4',.45,whoosh(.8,120,700),.4),('e4',1.18,boom(.5,120,.7),.5),('e4',1.2,ding(),.35),('e5',.05,laugh(.75),.4),
('e6',1.3,whoosh(.4),.25),('e7',0,boom(.5,80),.4),('e8',0,boom(1.2,70,.6),.7),
('n1',1.5,siren(1.5),.12),('n2',0,siren(2.05),.2),('n2',.3,heart(),.55),('n2',1.2,heart(),.65),('n3',0,boom(1.8,48,.5),.8),('n4',.45,heart(),.7),('n5',.0,boom(1.8,55,1),.95),('n5',.55,heart(),.7),
('d1',0,siren(2.6),.1),('d1',.4,whoosh(1.4,120,800),.3),('d1',1.6,riser(1.2),.35),('d2',0,boom(.7,90,.8),.7),('d2',.3,tear(.5),.4),('d3',0,thwip(),.7),('d3',.15,whoosh(1.0,250,3800),.65),
('d4',.28,whoosh(.45,150,1500),.5),('d4',.6,sense(.35),.25),('d4',.88,boom(1.1,80,1),.9),('d5',.12,whoosh(.25),.4),('d5',.3,thwip(),.95),('d5',.36,boom(.6,130,.8),.6),('d5',.6,debris(.6,900,3500,12),.35),
('d6',.4,whoosh(.28),.55),('d6',.66,boom(1.5,75,1),1),('d6',.66,crunch(.4),.6),('d6',.68,debris(.9),.4),
('x1',.2,heart(),.75),('x1',1.0,heart(),.8),('x1',1.7,heart(),.85),('x1',1.3,riser(.94),.5),('x2',0,boom(2,52,1),1),('x2',.62,whoosh(.3),.4),('x2',.84,boom(1.1,85,1),.75),
('x3',0,rew(1.7),.3),('x3',1.5,whoosh(.3),.3),('g1',0,whoosh(1.4,120,600),.2),('g2',0,boom(1.6,60,.8),.85),('g2',.02,whoosh(.6),.4),('g3',0,whoosh(2.2,100,500),.25),('g3',.4,step(.0),.3),('g3',1.1,step(.0),.25),('g3',1.8,step(.0),.2),
('c1',.75,pop(500),.45),('c1',.95,pop(650),.45),('c2',.0,pop(800),.4),('c3',.1,pop(400),.4),('c3',1.15,click(),.7),('c3',1.2,ping(1568,.5),.35),('c3',1.29,ping(2093,.9),.4)]
E_+=[('v2',.05+i*.18,cam(),.4) for i in range(9)]+[('x4',.05+i*.31,click(1500 if i%2 else 1000),.55) for i in range(9)]
for id,o,x_,g in E_:put(x_,at(id,o),g,rg.uniform(-.15,.15))
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)

m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
g=np.ones(N);r=int(.05*SR)
def mute(a,b):
    a=int(a*SR);b=int(b*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r);g[b:b+r]=np.minimum(g[b:b+r],np.linspace(0,1,r))
mute(at('h3',.02),at('h4',-.02));mute(at('n3',-.25),at('n5',.05));mute(at('x1',2.0),at('x2',-.01));mute(at('x3',-.05),at('x4',0))
e=int(T['total']*SR);f=int(.5*SR);g[e-f:e]*=np.linspace(1,0,f);g[e:]=0
m=np.tanh(m*1.5)*g[:,None]
# voz: pausas dramaticas, limpeza, compressao
v,_=sf.read('audio/voz.wav');out=[];p=0;fd=int(.012*SR)
for a,d in T['gaps']+[[None,0]]:
    b=len(v) if a is None else int(a*SR);s=v[p:b].copy();s[:fd]*=np.linspace(0,1,fd);s[-fd:]*=np.linspace(1,0,fd);out+=[s,np.zeros(int(d*SR))];p=b
v=np.concatenate(out);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=sg.sosfilt(sg.butter(2,75,'high',fs=SR,output='sos'),v)
v=v+.22*bp(v,2500,6500,1)
ev=np.sqrt(sg.lfilter([1-np.exp(-1/(SR*.03))],[1,-np.exp(-1/(SR*.03))],v**2)+1e-9);th=.07;gc=np.minimum(1,(ev/th))**-.0*np.where(ev>th,(ev/th)**(-.55),1);v=v*gc
act=sg.fftconvolve((ev>.012).astype(float),np.hanning(int(.36*SR))/np.hanning(int(.36*SR)).sum(),'same').clip(0,1)
rms=np.sqrt((v[ev>.02]**2).mean());v=np.tanh(v*(.155/rms)*1.05)
env=sg.lfilter([1-np.exp(-1/(SR*.09))],[1,-np.exp(-1/(SR*.09))],np.abs(fx).max(1));duck=1/(1+2.*env)
fx*=(np.r_[np.ones(e-r),np.linspace(1,0,r),np.zeros(N-e)])[:,None]
mm=m*(duck*(1-.56*act))[:,None]*.62;ff=fx*(1-.38*act)[:,None]*.62
mix=(mm+ff+v[:,None])[:e]
for nme,z in(('mix',mix),('music',m[:e]*.6),('sfx',fx[:e]*.8),('voz_tratada',np.stack([v,v],1)[:e])):sf.write(f'audio/{nme}.wav',z.astype(np.float32),SR)
db=lambda z:round(10*np.log10((z**2).mean()+1e-12),1);w=act[:e]>.9
print('durante a fala: voz',db(v[:e][w]),'musica',db(mm[:e][w]),'fx',db(ff[:e][w]),'pico',round(np.abs(mix).max(),2))
