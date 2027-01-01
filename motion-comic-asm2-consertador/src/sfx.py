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
    elif s['tr']=='cloud':put(whoosh(.7,150,1500),s['s']-.36,.45)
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
def alrm(d):t=tt(d);return norm(lp(sg.square(2*np.pi*np.where((t*5)%1<.5,880,660)*t),3000)*np.minimum(1,np.minimum(t*40,(d-t)*20)))
def wind_(d):t=tt(d);return norm((bp(nz(d),250,900)+.6*bp(nz(d),900,2600)*(.6+.4*np.sin(2*np.pi*1.7*t)))*np.minimum(1,np.minimum(t*6,(d-t)*6)))
def jet_(d):t=tt(d);return norm((bp(nz(d),120,900)+.5*bp(nz(d),1800,5200)+.25*sweep(700,1300,d))*np.minimum(1,np.minimum(t*3,(d-t)*4)))
def scratch():t=tt(.5);return norm(np.r_[bp(nz(.18),600,3500)*np.hanning(int(.18*SR)),sweep(1800,180,.32)*.7+bp(nz(.32),500,3000)[:len(sweep(1800,180,.32))]*np.linspace(1,0,int(.32*SR))])
def clap(d=1.):
    x=np.zeros(int(d*SR))
    for i in range(int(110*d)):
        q=.03;p=int(rg.random()*(d-q)*SR);b=bp(nz(q),900,3200)*np.exp(-tt(q)*160);x[p:p+len(b)]+=b*rg.uniform(.3,1)
    return norm(x*np.minimum(1,np.minimum(tt(d)*6,(d-tt(d))*5)))
def typ(d):
    x=np.zeros(int(d*SR));p=0.
    while p<d-.06:c=click(rg.uniform(1500,2400));i=int(p*SR);x[i:i+len(c)]+=c[:len(x)-i]*rg.uniform(.5,1);p+=rg.uniform(.07,.14)
    return norm(x)
stp=lambda:boom(.7,120,1)
twang=lambda d=.9:norm(sum(np.sin(2*np.pi*f*(1+.03*np.sin(2*np.pi*19*tt(d))*np.exp(-tt(d)*4))*tt(d))*np.exp(-tt(d)*(4+i*2)) for i,f in enumerate((196,392,588,784))))
zip_=lambda:norm(sweep(300,2200,.28)*np.minimum(1,(.28-tt(.28))*12))
def heli(d):t=tt(d);e=np.exp(-((t*13)%1)*7);return norm((bp(nz(d),90,700)*1.6*e+.3*lp(sg.sawtooth(2*np.pi*88*t),900)+.15*bp(nz(d),1500,4500)*e)*np.minimum(1,np.minimum(t*4,(d-t)*4)))
def fire_(d):return norm(bp(nz(d),120,1100)*np.minimum(1,np.minimum(tt(d)*6,(d-tt(d))*5))+.35*crackle(d))
def radio(d):t=tt(d);return norm(np.sin(2*np.pi*(900+500*np.sin(2*np.pi*3.1*t))*t*.2)*.4+bp(nz(d),900,2600)*(np.sin(2*np.pi*9*t)>0)*.6+.6*np.sin(2*np.pi*1040*t)*(np.sin(2*np.pi*7*t)>.2))*np.minimum(1,(d-t)*8)
def sniff():return norm(whoosh(.3,900,5000))
bird=lambda:norm(sweep(2400,3900,.12)*np.hanning(int(.12*SR)))
def tweet(f=3200):
    x=np.zeros(int(.42*SR))
    for i,(p,f0,f1) in enumerate(((0,f,f*1.35),(.14,f*1.2,f*.9),(.26,f,f*1.45))):y=sweep(f0,f1,.1)*np.hanning(int(.1*SR));q=int(p*SR);x[q:q+len(y)]+=y
    return norm(x)
def wing(d=.3):t=tt(d);return norm(bp(nz(d),160,1300)*np.sin(np.pi*t/d)**3)
def slide(d=.6):t=tt(d);return norm(bp(nz(d),1200,2600)*(.6+.4*np.sin(2*np.pi*38*t))+.5*sweep(1500,500,d))*np.minimum(1,(d-t)*6)
def meme():return norm(np.tanh(2.2*(np.pad(boom(1.3,62,.3),(0,0))+.35*sweep(210,58,1.3,.3)*np.exp(-tt(1.3)*3))))
def zap(d=.5):t=tt(d);return norm((sg.square(2*np.pi*118*t)*.5+crackle(d)+.6*bp(nz(d),1800,9000)*(np.sin(2*np.pi*60*t)>.2))*np.minimum(1,(d-t)*8))
def hum(d):t=tt(d);return norm((np.sin(2*np.pi*98*t)+.5*np.sin(2*np.pi*196*t)+.3*np.sin(2*np.pi*392*t))*(.6+.4*np.sin(2*np.pi*7*t))*np.minimum(1,np.minimum(t*5,(d-t)*5)))
def theremin(d,a=300,b=900):t=tt(d);f=a*(b/a)**(t/d)*(1+.02*np.sin(2*np.pi*6.5*t));return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,np.minimum(t*9,(d-t)*9)))
def suck(d):t=tt(d);return norm((bp(nz(d),500,2600)*(.35+.65*(t/d))+.35*sweep(900,300,d))*np.minimum(1,np.minimum(t*4,(d-t)*8)))
def ufo(d):t=tt(d);f=420+170*np.sin(2*np.pi*5*t)+500*(t/d)**2;return norm((np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*1.5)/SR))*np.minimum(1,np.minimum(t*6,(d-t)*3)))
def solder(d):t=tt(d);return norm((hp(crackle(d),1500)+.5*np.sin(2*np.pi*120*t)*(np.sin(2*np.pi*7*t)>-.3))*np.minimum(1,(d-t)*8))
def punch():return norm(boom(.6,105,1.)+.7*np.pad(crunch(.25),(0,int(.6*SR)-int(.25*SR))))
E_=[('a1',0,boom(1.,80,.8),.6),('a1',.06,laser(.9),.55),('a1',1.0,zap(.5),.35),('a1',1.85,kaching(),.4),('a2',0,boom(.8,70,.5),.5),('a2',.85,solder(1.05),.5),
('a3',0,boom(1.1,72,.8),.9),('a3',.05,theremin(1.1,500,1400),.25),
('b1',.3,pop(420),.3),('b1',1.5,ding(),.3),('b2',.45,page(),.5),('b2',1.3,radio(.5),.25),('b3',.05,laugh(.7),.30),
('c1',0,wind_(.8),.2),('c1',.15,ding(),.3),('c2',.15,theremin(.9,420,300),.14),('c2',.7,page(),.3),('c3',0,sense(1.9),.5),('c3',0,boom(.6,90,.4),.4),('c4',.5,pop(360),.3),('c4',1.45,kaching(),.55),
('d1',.0,bubbles(.9),.5),('d2',0,sense(1.),.55),('d2',0,boom(.6,90,.4),.4),('d3',.1,radio(.9),.3),('d3',.3,sense(.9),.2),('d4',.25,click(900),.6),('d4',.35,slide(.35),.25),('d4',1.25,hum(2.2),.4),('d4',1.3,theremin(1.5,300,900),.14),('d4',2.1,zap(.35),.25),
('e1',0,boom(1.,75,.9),.8),('e1',.1,whoosh(.4),.4),('e2',.0,wind_(.5),.35),('e2',.5,step(.3),.6),('e3',.1,step(0),.35),('e3',.4,step(0),.32),('e3',.7,step(0),.28),('e4',0,boom(1.,70,.5),.6),('e4',.3,theremin(1.1,700,500),.12),
('f1',.0,radio(1.8),.28),('f1',.4,beep(1250,.07),.25),('f1',1.3,cam(),.35),('f2',.05,boom(.9,62,.4),.6),('f2',.2,ufo(.9),.16),('f3',0,sense(.85),.45),('f3',.0,boom(.7,100,.7),.6),('f3',.3,step(.4),.5),
('g1',.08,laser(.6),.7),('g1',.42,crunch(.5),.5),('g1',.2,whoosh(.35),.5),('g2',.05,step(0),.3),('g2',.28,step(0),.3),('g2',.5,step(0),.3),
('g3',.1,punch(),.6),('g3',.55,punch(),.5),('g3',1.0,punch(),.6),('g3',1.3,punch(),.45),('g4',.1,pop(520),.5),('g4',.35,pop(620),.5),('g4',.6,pop(740),.55),('g5',.1,whoosh(.35),.4),('g5',.42,punch(),.9),('g5',.5,tweet(3000),.35),('g5',.9,tweet(3400),.3),
('h1',.9,riser(.66),.4),('h1',1.56,laser(.6),.7),('h1',1.58,zap(.65),.8),('h1',1.56,boom(1.,70,.9),1.),('h2',.0,down(.9),.4),('h2',.2,ring(.5),.2),('h2',.9,ping(900,.8),.14),('h3',.35,click(700),.8),('h3',.5,suck(1.5),.5),
('i1',.0,suck(.9),.25),('i1',.9,heart(),.5),('i1',1.42,ping(1900,.6),.3),('i1',1.6,heart(),.5),('i2',.2,beep(1100,.06),.3),('i2',.5,beep(1400,.06),.3),('i3',.2,click(2000),.5),('i3',.35,thwip(),.9),('i4',.0,thwip(),.5),('i4',.1,boom(.6,120,.7),.7),('i4',.16,zap(.5),.5),('i4',.2,ding(),.45),
('j1',.0,step(1.5),.7),('j1',.1,whoosh(.45),.6),('j1',.3,fizz(.5),.4),('j2',.05,whoosh(.3),.5),('j2',.24,punch(),1.),('j2',.72,laser(.55),.55),('j2',1.4,boom(1.1,70,1),.9),('j2',1.42,zap(.6),.5),('j2',1.45,debris(.7),.4),
('j3',0,boom(1.1,65,.9),.8),('j3',0,fire_(1.3),.5),('k1',.0,fire_(2.8),.28),('k1',.1,step(0),.3),('k1',.3,step(0),.3),('k1',.5,step(0),.3),('k1',.7,step(0),.25),('k1',1.1,whoosh(.4),.3),
('k2',.0,ufo(1.5),.3),('k2',.05,laugh(.6),.35),('k2',.7,jet_(.9),.4),('l1',.0,fire_(1.7),.38),('l1',.1,whoosh(.4),.5),('l2',.0,fire_(1.4),.45),('l2',.3,jet_(1.),.3),
('l3',1.2,riser(.84),.35),('l3',2.08,boom(1.3,62,.7),1.),('l3',2.1,theremin(.95,900,400),.2),('m1',.7,pop(420),.35),('m1',.95,pop(520),.35),('m1',1.2,pop(640),.35),('m2',.1,ping(1250,.8),.2),
('n1',.05,pop(380),.45),('n1',1.95,click(1500),.7),('n1',1.97,ding(),.45),('n2',.6,page(),.3),('n2',1.9,kaching(),.35),('n2',2.84,boom(1.1,68,.8),.8),('n2',2.9,theremin(.8,500,1200),.18)]
for id,o,x_,g in E_:put(x_,at(id,o),g,rg.uniform(-.15,.15))
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)

m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
g=np.ones(N);r=int(.05*SR)
def mute(a,b):
    a=int(a*SR);b=int(b*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r);g[b:b+r]=np.minimum(g[b:b+r],np.linspace(0,1,r))
mute(at('h1',1.46),at('h2',-.04));mute(at('l3',1.94),at('l3',2.06));mute(at('j2',.14),at('j2',.22));mute(at('a3',-.10),at('a3',-.01));mute(at('n2',2.68),at('n2',2.82))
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
