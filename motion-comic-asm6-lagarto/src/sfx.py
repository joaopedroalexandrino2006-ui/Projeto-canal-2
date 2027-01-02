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
slap=lambda:norm(np.pad(hp(nz(.12),900)*np.exp(-tt(.12)*55),(0,int(.5*SR)-int(.12*SR)))+.6*bp(nz(.5),700,2600)*np.exp(-tt(.5)*26)+.35*boom(.5,130,.2))
def servo(d=.5,a=180,b=420):t=tt(d);return norm((lp(sg.sawtooth(2*np.pi*np.cumsum(a*(b/a)**np.sin(np.pi*t/d))/SR),2200)+.25*bp(nz(d),1200,4200)*(np.sin(2*np.pi*34*t)>0))*np.minimum(1,np.minimum(t*25,(d-t)*12)))
clank=lambda d=.45:norm(sum(np.sin(2*np.pi*f*tt(d))*np.exp(-tt(d)*(10+k*4)) for k,f in enumerate((287,612,1043,1711,2630)))+.6*hp(nz(d),2000)*np.exp(-tt(d)*70))
sand=lambda d=1.:norm(hp(nz(d),1800)*np.minimum(1,tt(d)*25)*np.exp(-tt(d)*2.6/d)+.6*bp(nz(d),500,1800)*np.exp(-tt(d)*4/d))
drill=lambda d:norm((lp(sg.sawtooth(2*np.pi*np.cumsum(190+60*np.minimum(1,tt(d)*4))/SR)+.6*sg.sawtooth(2*np.pi*np.cumsum(383+120*np.minimum(1,tt(d)*4))/SR),3800)+.3*bp(nz(d),2500,7000))*np.minimum(1,np.minimum(tt(d)*25,(d-tt(d))*12)))
def vac(d,up=.5):t=tt(d);r=np.minimum(1,t/up);f=90+230*r;return norm((lp(sg.sawtooth(2*np.pi*np.cumsum(f)/SR),1500)*.6+.35*np.sin(2*np.pi*np.cumsum(f*4)/SR)+.9*bp(nz(d),350,4200)*r)*np.minimum(1,np.minimum(t*8,(d-t)*6)))
rip=lambda:tear(.5)
jato=lambda d:norm(jet_(d)+.4*fire_(d))
def croc(d=.7,f=58):t=tt(d);return norm(np.tanh(2*(bp(nz(d),90,900)+lp(sg.sawtooth(2*np.pi*f*(1+.1*np.sin(2*np.pi*3*t))*t),600)))*(.35+.65*(np.sin(2*np.pi*23*t)>0))*np.sin(np.pi*np.clip(t/d,0,1))**.6)
def snap():return norm(np.pad(click(900),(0,int(.25*SR)-int(.05*SR)))+.8*boom(.25,170,.9))
def shot():t=tt(.5);return norm(nz(.5)*np.exp(-t*26)+.9*boom(.5,140,1.)+.3*lp(nz(.5),900)*np.exp(-t*8))
def ric(d=.45):t=tt(d);return norm(np.sin(2*np.pi*np.cumsum(3300*np.exp(-t*2.6)+500)/SR)*np.exp(-t*7)+.3*hp(nz(d),4000)*np.exp(-t*40))
def frog(f=190):
    t=tt(.34);return norm(lp(sg.sawtooth(2*np.pi*f*t),1600)*(np.sin(2*np.pi*31*t)>-.2)*np.sin(np.pi*t/.34)**.7)
def swampamb(d):
    x=.5*np.pad(cricket(min(d,.9)),(0,max(0,int(d*SR)-int(min(d,.9)*SR))))[:int(d*SR)]
    for i in range(int(d*2.2)):q=frog(rg.uniform(120,260));p=int(rg.random()*max(1,len(x)-len(q)));e=min(len(q),len(x)-p);x[p:p+e]+=q[:e]*rg.uniform(.3,.8)
    return norm(x)
def wood(d=1.1):return norm(debris(d,120,1500,54)+.6*np.pad(crunch(.5),(0,int(d*SR)-int(.5*SR)))+.5*bp(nz(d),90,500)*np.exp(-tt(d)*4))
def sob(d=.5):t=tt(d);f=520*(1-.25*t/d)*(1+.03*np.sin(2*np.pi*8*t));return norm((np.sin(2*np.pi*np.cumsum(f)/SR)+.25*bp(nz(d),700,2500))*np.sin(np.pi*t/d)**2)
gulp=lambda:norm(np.pad(sweep(260,110,.14)*np.hanning(int(.14*SR)),(0,int(.45*SR)-int(.14*SR)))+np.pad(sweep(300,90,.2)*np.hanning(int(.2*SR)),(int(.2*SR),int(.45*SR)-int(.2*SR)-int(.2*SR))))
def magic(d=1.3):
    x=np.zeros(int(d*SR))
    for i in range(14):q=ping(rg.choice([1319,1661,1976,2637,3322]),.5);p=int(i/14*(d-.5)*SR);x[p:p+len(q)]+=q*.5
    return norm(x+.25*hum(d))
hiss=lambda d=.6:norm(hp(nz(d),3200)*np.sin(np.pi*tt(d)/d)**1.2+.25*roar(d,90))
E_=[('a1',0,boom(1.1,60,.7),.8),('a1',0,roar(.85,70),.75),('a1',.1,hiss(.6),.3),('a2',.02,boom(.8,80,.9),.6),('a2',.15,roar(.8,62),.45),('a2',.5,crowd(1.),.28),*[('a3',.05+.22*i,step(.05),.28) for i in range(6)],('a3',.3,hiss(.5),.25),('a4',.35,sob(.5),.22),('a4',.95,sob(.45),.2),('a5',.1,boom(.9,55,.3),.4),('a5',.35,ping(1480,.8),.2),
('b1',0,swampamb(1.44),.3),('b1',.55,hiss(.7),.4),('b2',0,boom(.9,70,.9),.7),('b2',.05,roar(.95,66),.7),('b2',.3,splash(.8),.25),('b3',.1,croc(.6,70),.45),('b4',0,wood(1.1),.95),('b4',.1,roar(.8,60),.45),('b4',.55,boom(.8,60,1.),.6),*[('b5',x,shot(),.75) for x in(.08,.34,.58)],*[('b5',x+.11,ric(),.5) for x in(.08,.34,.58)],('b5',.95,hiss(.5),.35),
('c1',.0,crowd(.5),.3),('c1',.12,horn(),.25),('c2',.05,page(),.6),('c2',.15,page(),.45),('c2',.4,sense(1.),.3),('c3',.1,pop(480),.3),('c4',.35,down(.6),.3),('c4',.55,pop(420),.35),('c4',.72,pop(360),.3),('c5',.0,thwip(),.8),('c5',.3,wind_(.7),.4),('c6',0,thwip(),.7),('c6',.05,twang(.8),.45),('c6',.35,laugh(.5),.0),('c7',.1,kaching(),.55),('c7',.5,page(),.35),('c8',0,jet_(.73),.55),
('d1',0,swampamb(.8),.4),('d1',.2,step(.05),.22),('d1',.5,step(.05),.22),('d2',0,splash(1.),.9),('d2',.05,roar(.6,80),.35),('d2',.1,snap(),.5),('d2',.5,splash(.7),.4),('d2',.3,sense(.8),.2),('d3',0,splash(.8),.8),('d3',.03,boom(.7,60,.5),.5),('d3',.05,bubbles(.9),.5),('d4',.1,slap(),.5),('d4',.5,croc(.7),.4),('d4',1.1,riser(.5),.35),('d5',0,whoosh(.55,200,4200),.9),('d5',.2,whoosh(.45),.6),('d6',0,wind_(1.25),.8),('d6',.15,down(1.),.45),
('e1',0,wood(.9),.6),('e1',0,boom(.9,90,.9),.7),('e1',.15,crunch(.5),.4),('e1',1.2,tweet(3000),.15),('e2',.35,sob(.5),.3),('e2',.85,sob(.4),.25),('e3',.1,ping(988,.6),.2),('e4',0,boom(1.2,58,.8),.85),('e4',.0,glass(1.),.65),('e4',.1,roar(.9,70),.65),
('f1',0,boom(.8,50,.4),.3),('f1',.9,debris(.6,80,500,20),.25),('f2',0,bubbles(.88),.5),('f2',.4,ding(),.25),('f3',.1,croc(.5,90),.35),('f3',.5,frog(150),.3),('f4',.05,magic(1.4),.5),('f4',.05,zip_(),.35),('f5',0,zap(1.),.45),('f5',.2,crackle(.8),.4),('f6',0,boom(1.,56,.8),.7),('f6',.0,zap(.8),.4),('f6',.15,roar(.7,85),.5),
('g1',0,bubbles(1.6),.45),('g1',.95,ding(),.4),('g2',0,wood(.9),.85),('g2',0,boom(1.,66,1.),.85),('g2',.3,roar(1.,68),.6),('g3',0,wood(1.1),.9),('g3',.03,boom(.9,80,1.),.8),('g3',.15,glass(1.),.6),('g3',.5,crunch(.5),.5),
('h1',0,swampamb(2.3),.2),('h1',.25,croc(.9,52),.5),('h1',1.1,croc(.8,60),.45),('h1',1.55,snap(),.4),('h1',1.75,hiss(.5),.3),('h2',0,boom(1.2,52,.8),.85),('h2',.1,debris(1.,120,1400,40),.45),('h2',.35,roar(.8,60),.4),
('i1',.05,thwip(),.7),('i1',.45,thwip(),.6),('i1',.85,thwip(),.55),('i1',.3,splash(.6),.3),('i2',0,splash(.6),.5),('i2',.45,splash(.5),.45),('i2',0,whoosh(.6),.4),('i3',.1,boom(.9,54,.3),.4),('i3',.3,croc(.6),.3),('i4',0,croc(.7,55),.6),('i4',.25,snap(),.5),('i4',.5,croc(.7,66),.5),('i4',.95,snap(),.45),
*[('j1',.1+.25*i,step(.05),.3) for i in range(5)],('j1',.4,snap(),.5),('j1',.85,snap(),.45),('j2',.1,slide(.5),.3),('j2',.5,hiss(.7),.4),*[('j2',.1+.26*i,slap(),.18) for i in range(5)],('k1',.18,thwip(),.6),('k1',.25,whoosh(.5),.6),('k1',.3,roar(.9,80),.5),('k1',1.0,slide(.5),.3),('k2',0,down(1.1),.6),('k2',0,wind_(1.1),.7),('k2',.1,roar(.8,90),.3),('k3',.05,ping(2637,.6),.4),('k3',.1,riser(.55),.4),('k4',.06,punch(),.7),('k4',.3,gulp(),1.),('k4',.7,gulp(),.9),('k4',.8,bubbles(.5),.3),
('l1',.02,punch(),1.),('l1',.02,boom(1.,62,.9),.8),('l1',.1,roar(.8,64),.5),('l2',.1,heart(),.7),('l2',.65,heart(),.7),('l2',.3,hiss(.7),.3),('l3',0,zap(.5),.3),('l3',.2,magic(1.4),.5),('l3',.0,riser(1.6),.35),('m1',.05,down(.7),.2),('m1',.9,sob(.4),.0),('m2',.2,step(.03),.2),('m2',.55,step(.03),.2),('m2',.7,croc(.4),.15),('m3',.15,ding(),.3),('m3',.4,magic(.9),.18),
('n1',.02,cam(),.8),('n1',.63,cam(),.8),('n1',1.25,cam(),.7),('n2',.05,rip(),.95),('n2',.48,rip(),.85),('n2',.8,page(),.4),('n3',.1,laugh(.6),.0),('n3',.75,stp(),.9),('o1',.2,gulp(),.6),('o1',.3,pop(520),.35),('o2',.1,magic(1.),.35),('o2',.1,hum(1.),.2),('o3',.1,pop(420),.4),('o3',1.35,click(1500),.8),('o3',1.37,kaching(),.4),
('p1',0,wind_(1.6),.35),('p1',.72,boom(1.3,54,.9),.9),*[('p1',.75+.32*i,wing(.34),.75) for i in range(6)],('p1',.95,sense(1.2),.25),('p1',1.5,laugh(1.1),.25),('p1',3.35,boom(.8,50,.9),.9)]
E_=[e for e in E_ if e[3]>0]
for id,o,x_,g in E_:put(x_,at(id,o),g,rg.uniform(-.15,.15))
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)

m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
g=np.ones(N);r=int(.05*SR)
def mute(a,b):
    a=int(a*SR);b=int(b*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r);g[b:b+r]=np.minimum(g[b:b+r],np.linspace(0,1,r))
mute(at('b2',-.07),at('b2',.0));mute(at('g2',-.07),at('g2',0));mute(at('k4',-.05),at('k4',.05));mute(at('l1',-.06),at('l1',0));mute(at('n3',.66),at('n3',.73));mute(at('p1',.62),at('p1',.7))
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
