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
E_=[('a1',0,whoosh(.45),.5),('a1',.05,boom(.8,80,.6),.6),('a1',.55,pop(480),.45),('a1',1.10,pop(700),.3),('a2',.34,ding(),.45),('a2',1.12,whoosh(.45),.45),('a3',.28,fizz(.5),.5),('a3',.34,pop(330),.5),('a3',.36,boom(.6,100,.5),.4),
('a4',.75,pop(620),.35),('a4',1.05,whoosh(.35,250,2000),.4),('a4',1.36,boom(1.,85,.9),.85),('a4',1.36,crunch(.6),.45),
('b1',1.05,page(),.5),('b1',1.5,bird(),.12),('b1',1.75,bird(),.10),('b2',.14,pop(600),.35),('b2',.86,ding(),.5),('b2',1.3,whoosh(.6,200,3000),.45),
('b3',.05,whoosh(.4),.35),('b3',.58,whoosh(.4),.45),('b3',1.05,page(),.45),('b3',1.2,ding(),.35),
('c1',.02,page(),.5),('c1',.78,scrib(.3),.45),('c1',1.30,thwip(),.75),('c1',1.45,whoosh(.45),.5),('c1',1.6,twang(.5),.18),('c2',.3,wind_(.8),.35),('c2',.55,whoosh(.5,300,4000),.6),('c2',1.22,pop(560),.35),
('c3',.45,sweep(1500,350,.62)*.6,.25),('c3',1.08,boom(1.2,70,1),1),('c3',1.1,ring(.6),.22),('c4',0,glass(.7),.75),('c4',0,boom(.7,120,.8),.6),('c5',.2,whoosh(.6,200,2600),.6),('c5',.70,boom(1.,60,1),.95),('c5',.72,debris(.5),.3),
('c6',.25,thwip(),.85),('c6',.42,fizz(.5),.4),('c6',.98,twang(.8),.28),('c6',1.45,twang(.6),.2),('c7',0,fire_(1.75),.6),('c7',.1,whoosh(.8,200,2400),.4),
('d1',.0,boom(.6,110,.7),.45),('d1',.42,pop(430),.45),('d1',.66,pop(560),.35),('d2',1.55,kaching(),.6),('d2',1.7,ping(2637,.5),.15),('d2',1.9,ping(2093,.5),.13),('d3',0,boom(1.,75,1),.85),('d3',0,roar(.6,86),.35),
('d4',.38,whoosh(.3),.4),('d4',.62,boom(.7,110,.8),.75),('d4',.75,down(.8),.25),('d5',.35,pop(330),.4),('d5',.0,skid(.35),.18),('d5',.95,whoosh(.6),.5),
('e1',.05,page(),.6),('e1',.2,page(),.4),('e1',1.72,whoosh(.4),.5),('e2',.0,boom(1.2,62,.8),.8),('e2',.02,hp(crackle(.5),1000),.2),
('f1',1.0,whoosh(.45),.45),('f1',1.08,page(),.6),('f1',1.12,tear(.35),.35),('f2',.5,pop(420),.4),('f2',1.0,whoosh(.4),.35),('f2',1.52,boom(.7,120,1),.85),('f2',1.52,scrib(.2),.3),
('g1',.42,click(1300),.9),('g1',.55,radio(.75),.32),('g2',.0,radio(.9),.28),('g2',.5,bird(),.15),('g3',0,sense(.85),.38),('g4',.98,boom(.5,160,.7),.5),('g4',1.12,pop(300),.25),('g4',1.5,pop(420),.35),('g4',1.55,typ(.45),.35),('g4',2.0,ping(988,.7),.4),('g5',.1,whoosh(.5,300,2500),.4),('g5',.35,ping(2093,.6),.2),('g5',.9,ping(2637,.6),.16),
('h1',.18,thwip(),.7),('h1',.35,whoosh(.8,250,2600),.5),('h1',1.1,whoosh(.6,400,4000),.45),('i1',1.38,riser(.22),.25),('i1',1.6,pop(260),.45),('i1',1.6,tear(.35),.4),('i1',1.72,boom(.8,80,.6),.6),
('i2',.0,whoosh(.35),.5),('i2',.26,page(),.7),('i2',.3,boom(.4,150,.6),.35),('i3',.24,cam(),.6),('i3',.26,thwip(),.8),('i3',.5,pop(560),.35),('i4',0,heli(1.5),.6),
('k1',.0,whoosh(.8,250,2400),.5),('k1',1.02,boom(.9,75,.8),.8),('k1',1.05,debris(.4),.2),('k2',.0,skid(.35),.3),('k2',.42,horn(),.22),('k2',.45,pop(400),.4),('k2',.55,cam(),.5),
('l1',.05,thwip(),.6),('l1',.2,thwip(),.6),('l1',.4,riser(1.75),.45),('l1',.9,skid(.4)*.5,.15),('l2',.0,twang(1.1),.85),('l2',.02,boom(.8,90,.8),.75),('l2',.05,whoosh(.9,300,4500),.6),('l3',.0,whoosh(.5,150,1600),.55),('l3',.05,boom(.4,150,.4),.3),('l3',0,wind_(1.6),.4),('l4',0,engine(1.1),.4),('l4',.1,splash(.8),.35),('l4',.55,thwip(),.8),('l4',.98,boom(.9,70,.9),.75),('l4',1.2,click(1200),.9),('l4',1.22,ring(.4),.25),
('l5',0,heli(1.1),.55),('l5',.1,zip_(),.25),('l6',0,heli(1.8),.5),('l6',.15,skid(.5),.25),('l6',.62,crunch(.8),.9),('l6',.62,boom(1.,75,1),.85),
('m1',.92,ding(),.45),('m2',.2,boom(.8,95,1),.85),('m3',0,scratch(),.6),('m3',.02,tear(.4),.5),('m3',.95,fizz(1.2),.75),('m3',.97,whoosh(1.1,150,1500),.55),('m3',2.02,pop(240),.4),('m4',.1,whoosh(.4),.3),('m4',.90,fizz(.5),.55),('m4',1.42,pop(520),.4),
('n1',.55,click(900),1),('n1',.6,down(.8),.35),('n1',.62,boom(.7,60,.4),.4),('n2',.62,thwip(),.95),('n3',.15,fizz(.6),.45),('n3',.45,fizz(.5),.35),('n3',.80,beep(330,.16),.4),('n3',1.08,beep(262,.24),.4),
('o1',0,crowd(.9),.5),('o1',.05,whoosh(.7,250,2500),.55),('o1',.78,boom(.8,95,1),.9),('o1',.78,crunch(.4),.25),('o2',.75,whoosh(.6,200,2200),.35),('o3',.0,pop(300),.45),('o3',.02,horn(),.14),('o3',1.6,whoosh(.25),.4),('o3',1.72,boom(.6,130,1),.8),
('o4',0,crowd(2.),.55),('o4',.05,boom(.6,100,.8),.55),('o4',.62,skid(.3)*.5,.2),('o4',.75,pop(520),.35),('p1',1.55,pop(560),.35),('p2',1.32,tear(.6),.85),('p2',1.7,whoosh(.4),.3),
('p3',.3,riser(1.4),.25),('p3',.9,heart(),.6),('p3',1.6,heart(),.7),('p3',2.75,whoosh(.45),.45),('p4',.21,whoosh(.35,200,1800),.45),('p4',.51,boom(1.2,75,1),1),('p4',.51,ring(.7),.28),('p4',.72,pop(300),.4),
('q1',0,wind_(1.5),.25),('q2',0,cricket(1.8),.12),('q2',1.55,pop(420),.3),('q2',2.55,scrib(.3),.45),('r1',1.35,whoosh(.6,200,1500),.3),('r2',.13,pop(380),.35),('r2',1.6,boom(1.2,55,.5),.75),('r2',1.65,laugh(1.),.18),
('s1',.0,page(),.6),('s1',.05,whoosh(.45),.35),('s1',.95,whoosh(.8,200,2200),.45),('s1',2.05,scrib(.4),.55),('s2',0,page(),.45),('s2',1.15,scrib(.5),.55),('s2',1.7,pop(420),.4),('s2',1.72,down(.6),.22),
('t1',.0,boom(.7,100,.5),.45),('t1',.12,pop(400),.45),('t1',.86,click(),.9),('t1',.88,ping(1568,.5),.35),('t1',.97,ping(2093,.9),.4),('t2',.05,boom(1.,65,.7),.65),('t2',.25,whoosh(.4),.4),('t2',.5,sense(.9),.2),('t2',2.5,whoosh(.6,150,1500),.45)]
E_+=[('p1',i/3.1,step(.0),.22) for i in range(9)]
E_+=[('q1',i*.24,step(.0),.22) for i in range(6)]+[('q2',i*.285,step(.0),.22) for i in range(13)]+[('i4',i*.12,step(0),.25) for i in range(4)]+[('d5',i*.24,step(0),.25) for i in range(4)]
E_+=[('e3',o,fizz(.35),.6) for o in(.38,.76,1.08,1.40,1.68)]+[('e3',o+.02,pop(300+i*90),.4) for i,o in enumerate((.40,.78,1.10,1.42,1.70))]
for id,o,x_,g in E_:put(x_,at(id,o),g,rg.uniform(-.15,.15))
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)

m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
g=np.ones(N);r=int(.05*SR)
def mute(a,b):
    a=int(a*SR);b=int(b*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r);g[b:b+r]=np.minimum(g[b:b+r],np.linspace(0,1,r))
mute(at('d3',-.12),at('d3',-.01));mute(at('d3',.5),at('d4',-.01));mute(at('m2',.72),at('m3',-.02));mute(at('n3',.98),at('o1',-.03));mute(at('p4',.36),at('p4',.5))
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
