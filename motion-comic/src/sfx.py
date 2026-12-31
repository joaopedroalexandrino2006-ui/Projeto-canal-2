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
E_=[('hook',.0,pop(300),.4),('hook',1.32,step(),.75),('hook',1.4,kaching(),.38),('hook',2.05,whoosh(.4),.35),('hook',2.65,beep(1500,.07),.3),('hook',2.8,beep(1500,.07),.3),('hook',2.95,beep(2000,.16),.3),
('visor',.95,beep(1300,.08),.3),('visor',1.07,beep(1700,.14),.3),('visor',1.1,pop(),.35),
('kazar',0,bubbles(2.7),.5),('kazar',2.5,splash(),.5),('kazar2',.1,whoosh(.9,200,1500),.4),('kazar2',1.2,whoosh(.8,200,1500),.3),
('zabu',.12,roar(.95,66),.5),('zabu',1.05,whoosh(.4),.45),('zabu',1.3,roar(1.3,88),.75),('zabu',1.25,boom(.7),.4),
('roof',.95,whoosh(.25),.35),('roof',1.38,splash(.5),.3),('memory',.18,riser(1.1),.3),('memory',.2,sense(1.2),.22),
('ock',.15,pop(400),.35),('ock',1.52,pop(520),.35),('ock',2.38,pop(700),.4),('ock',3.15,boom(.7,120),.6),
('jjj',1.62,boom(1.2,85),.8),('jjj',.0,riser(1.6),.32),('phone',.0,ring(.7),.45),('phone',.8,ring(.12),.2),('phone',1.27,pop(),.35),
('plan',.2,scrib(.6),.3),('plan',1.12,riser(.35),.4),('plan',1.42,boom(1.2,80),.75),('radar',.08,pop(400),.35),('radar',.35,step(),.45),('radar',.55,sweep(300,900,.3)*np.hanning(int(.3*SR)),.25),
('radar',1.2,ping(),.35),('radar',1.5,ping(1250),.35),('radar',1.9,ping(1400),.38),('radar',2.3,ping(1600),.4),
('fists',.12,step(),.45),('fists',.38,step(),.6),('fists',.62,boom(1.4,75,.8),.95),('fists',.64,debris(1.4),.6),
('ball',.4,whoosh(.7,200,2000),.35),('ball',.62,pop(700),.35),('ball',1.17,pop(1000),.4),
('may',2.45,pop(400),.3),('fall',.0,whoosh(1.0,250,1600),.4),('fall',.65,pop(),.3),('fall',.78,fizz(),.45),('fall',1.1,beep(220,.25),.35),('fall',1.5,sense(.7),.2),
('bus',.0,engine(2.5),.36),('bus',.25,horn(),.22),('bus',.9,snore(),.3),('bus',1.75,snore(.7),.26),
('home',0,whoosh(.3),.3),('home',.72,whoosh(.5),.45),('home',1.02,pop(300),.3),('sense',.55,sense(1.6),.5),('sense',.96,pop(900),.4),('sense',.1,riser(.7),.3),
('meet',.14,step(),.7),('meet',.9,whoosh(.6,200,2200),.45),('meet',1.32,boom(.8),.5),
('kick',.15,whoosh(.35),.45),('kick',.95,boom(1.1,100,.9),.95),('kick',1.05,sweep(1500,240,1.4)*np.linspace(.9,.1,int(1.4*SR)),.2),
('punch',.25,whoosh(.25),.45),('punch',.42,boom(1.3,75,.9),1),('punch',.44,debris(1.1),.6),('push',.4,whoosh(.3),.45),('push',.55,boom(.6,130),.6),('push',.96,pop(),.35),
('beam',.05,riser(.47),.5),('beam',.5,laser(1.5),.55),('beam',.5,boom(1,90),.7),('versus',.72,pop(400),.35),('versus',.95,step(),.6),('versus',2.35,boom(1,70),.65),
('garage',.35,debris(.6,500,3000,60),.35),('garage',.95,boom(.9,75,.8),.8),('garage',1.6,step(),.4),('garage',2.05,step(),.6),
('rip',.12,step(),.5),('rip',.35,tear(.7),.6),('rip',.75,boom(1,85,.9),.8),('rip',.77,debris(.9,500,3000),.5),
('taunt',.22,pop(),.4),('taunt',.95,pop(650),.4),('taunt',.5,whoosh(.5),.25),('viga',.12,laser(.8),.5),('viga',.42,boom(.9,110,.9),.8),('viga',.98,tear(.35),.3),('viga',1.32,boom(1.6,60,1),1),('viga',1.4,debris(1.7,120,1500,90),.9),('viga',1.75,boom(1.1,70),.7),
('book',.1,debris(.9,200,1800,16),.25),('book',.4,whoosh(.6),.3),('book',1.55,step(.0),.6),
('list',.1,scrib(1.6),.12),('list',2.12,scrib(.5),.45),('list',2.62,ping(1568,.5),.4),('list',2.7,ping(2093,.7),.4),
('crash',.1,whoosh(.25),.45),('crash',.3,boom(1.2,85,.9),.95),('crash',.3,glass(1.4),.75),('escape',0,whoosh(.8,250,2500),.4),('escape',.62,page(),.5),
('lab',.08,glass(1.1),.5),('lab',.4,step(.3),.45),('burst',.12,step(),.6),('burst',.42,boom(1.5,65,1),1),('burst',.44,debris(1.5),.8),
('grab',.05,step(),.55),('grab',.1,riser(1.4),.4),('freeze',.02,whoosh(.6),.35),('freeze',.72,glitch(1.3),.45),('freeze',.75,down(1.2),.5),('freeze',.74,crackle(1.2),.5),('freeze',.97,beep(180,.45),.4),
('eyes',.1,heart(),.7),('eyes',1.05,heart(),.75),('eyes',1.95,heart(),.8),('eyes',2.2,riser(.85),.4),
('cta',.05,pop(500),.4),('cta',.5,pop(650),.4),('cta',1.32,pop(350),.4),('cta',2.2,click(),.6),('cta',2.27,ping(1568,.5),.35),('cta',2.36,ping(2093,.9),.4),
('end',.0,boom(2,60,1),1),('end',.02,debris(1.2),.4),('end',.55,step(),.5)]
for id,o,x,g in E_:put(x,at(id,o),g,rg.uniform(-.15,.15))
for i in range(6):put(step(),at('wall',i*.42+.02),.45+.08*i)
for i in range(12):
    for q in(.0,):pass
o=.0
for i in range(6): # monitor beeps synced w/ drawing
    x=(i*360+.52*360-20)/560
    if x<SC['may']['d']:put(beep(),at('may',x),.22)
for i in range(9):put(page(),at('book',1.6+i*.19),.4,(-1)**i*.3)
for i in range(26):put(click(1500+40*i),at('list',.1+1.45*(i/26)**1.7),.16)
for i in range(9):put(click(900 if i%2 else 1500),at('panic',.15+i*.18),.5,(-1)**i*.4)
for i in range(4):put(crackle(.3),at('hook',1.4+i*.3),.05)
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)
m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
# music level leveler, silence gap at the freeze, duck under sfx
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
env=sg.lfilter([1-np.exp(-1/(SR*.09))],[1,-np.exp(-1/(SR*.09))],np.abs(fx).max(1));duck=1/(1+2.2*env)
g=np.ones(N);a=int(at('freeze',.72)*SR);b=int(at('panic',0)*SR);r=int(.05*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r)
e=int(T['total']*SR);g[e-int(.35*SR):e]*=np.linspace(1,0,int(.35*SR));g[e:]=0
m=np.tanh(m*1.5)*g[:,None];sf.write('audio/music.wav',m[:e].astype(np.float32),SR)
fx*= (np.r_[np.ones(e-r),np.linspace(1,0,r),np.zeros(N-e)])[:,None]
mix=(m*duck[:,None]*.72+fx*.85)[:e];sf.write('audio/mix.wav',mix.astype(np.float32),SR);sf.write('audio/sfx.wav',fx[:e].astype(np.float32),SR)
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())),1);print('music',db(m[:e]*.72),'fx',db(fx[:e]*.85),'peak',np.abs(mix).max())
