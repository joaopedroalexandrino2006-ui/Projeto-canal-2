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
papr=lambda d=.6:norm(sum(np.pad(page(),(int(rg.random()*(d-.17)*SR),0))[:int(d*SR)] if False else np.r_[np.zeros(k_),page(),np.zeros(int(d*SR))][:int(d*SR)] for k_ in (int(rg.random()*(d-.17)*SR) for _ in range(6))))
prensa=lambda d:norm(sum(np.r_[np.zeros(int(i*.16*SR)),clank(.3)*(.6+.4*(i%2)),np.zeros(int(d*SR))][:int(d*SR)] for i in range(int(d/.16)))+.5*engine(d))
vela=lambda:norm(boom(.7,80,1.)+.9*np.pad(wing(.45),(0,int(.7*SR)-int(.45*SR)))+.4*bp(nz(.7),300,2500)*np.exp(-tt(.7)*6))
bola=lambda:norm(boom(.3,190,.25)+.5*np.pad(slap()[:int(.2*SR)],(0,int(.3*SR)-int(.2*SR))))
voa=lambda id,a,b,g,st=.42:[(id,a+i*st,wing(.36),g) for i in range(max(1,int((b-a)/st)))]
bjo=lambda:norm(sweep(900,2300,.09)*np.hanning(int(.09*SR)))
E_=[('a1',0,boom(1.,62,.7),.7),('a1',0,wind_(2.1),.6),('a1',.05,down(1.2),.3),('a2',0,thwip(),.7),('a2',.10,slide(.6),.4),('a2',.2,wind_(1.8),.5),('a2',1.2,sweep(900,260,.8)*np.hanning(int(.8*SR)),.16),
('a3',0,punch(),1.),('a3',.02,boom(1.1,48,1.),.9),('a3',.06,debris(1.1,150,1600,50),.5),('a4',.05,wind_(1.3),.3),*voa('a4',.1,1.7,.55),('a6',.02,ding(),.15),
('b1',.05,clank(.7),.5),('b1',.9,step(.3),.25),('b1',1.25,step(.3),.22),('b2',.35,ding(),.3),*[('b3',.1+.27*i,clank(.35),.35) for i in range(6)],('b3',.3,solder(1.4),.3),('b4',0,servo(.7,120,520),.45),('b4',.2,hum(1.7),.35),('b4',.05,whoosh(.7),.45),
('b5',0,jet_(1.),.6),('b5',.1,alrm(.85),.22),('b6',0,wind_(1.2),.45),('b6',.3,tweet(3000),.25),('b6',.8,tweet(3500),.2),
('c1',0,boom(.6,80,.6),.4),*voa('c1',.0,.9,.7),('c1',.1,heli(.85),.35),('c2',0,heli(1.25),.6),('c2',.15,whoosh(.6),.6),('c2',.7,whoosh(.5),.5),('c3',0,alrm(1.4),.28),('c3',.1,glass(.9),.4),('c3',.6,ping(2637,.6),.2),('c3',.9,ping(3322,.5),.18),
('d1',.1,sense(1.),.35),('d2',.1,servo(.3),.2),('d2',.62,cam(),.8),('d2',.64,zap(.6),.4),('d3',0,down(1.2),.5),('d3',.1,wind_(1.4),.5),*voa('d3',.1,1.3,.4,.25),('d4',.45,pop(480),.35),('d4',.1,slide(.4),.2),
('e1',0,boom(1.,55,.6),.75),('e1',.05,laugh(1.),.0),('e1',.5,heart(),.4),('e2',0,jet_(1.05),.55),*voa('e2',.05,1.,.6,.3),('e3',.02,punch(),1.),('e3',.02,boom(1.1,58,1.),.9),('e3',.12,punch(),.8),('e3',.5,debris(.7,300,2400,20),.2),
('f1',0,down(1.),.35),('f1',0,wind_(1.1),.5),('f2',0,whoosh(.45),.6),('f2',.35,whoosh(.45),.6),('f3',.0,boom(.8,60,.7),.55),('f3',.1,debris(.7,150,900,26),.3),('f4',.1,heart(),.5),('f4',.75,heart(),.45),('f4',.4,crackle(.5),.2),
('g1',.4,pop(520),.35),('g1',.05,ping(988,.5),.12),('g2',.02,bola(),.55),('g2',.54,bola(),.55),('g2',1.07,bola(),.5),
('h1',0,glass(1.2),.8),('h1',0,boom(.9,70,.9),.65),('h1',.1,papr(.9),.4),*voa('h1',.3,1.9,.55),('h2',.05,cam(),.7),('h2',.05,clank(.4),.35),('h3',.1,papr(1.2),.35),('h3',.5,kaching(),.45),
('i1',.05,heart(),.45),('i1',.6,heart(),.45),('i2',0,whoosh(.6),.6),('i2',.5,step(.1),.3),('i3',0,thwip(),.95),('i3',.10,slap(),.5),
('j1',0,punch(),.85),('j1',.15,papr(.8),.45),('j1',.45,wood(.7),.5),('j1',.7,punch(),.6),('j2',0,wood(.7),.7),('j2',.1,clank(.5),.5),('j2',.15,glass(.55),.4),('j3',0,prensa(1.65),.5),('j3',.05,thwip(),.45),('j3',.2,down(.9),.25),
('j4',0,jet_(1.8),.45),*voa('j4',0,1.9,.65,.36),('j4',.2,wind_(1.6),.4),('j5',0,wind_(1.9),.55),*voa('j5',.1,1.8,.45,.5),
('k1',0,wind_(1.8),.35),('k1',.2,boom(1.,50,.3),.4),('k2',.06,thwip(),.85),('k2',.36,thwip(),.8),('k2',.66,thwip(),.75),('k2',.9,slide(.7),.35),('k2',1.5,servo(.6),.0),('k3',0,down(1.1),.55),('k3',0,wind_(1.15),.75),
('l1',0,wind_(1.6),.6),('l1',.05,sweep(1500,500,1.4)*np.hanning(int(1.4*SR)),.12),('l2',.05,thwip(),.7),('l2',.4,thwip(),.6),('l2',0,wind_(.9),.5),('l3',0,vela(),1.),('l3',.05,twang(.8),.3),('l3',.4,wind_(1.1),.25),
('m1',.5,pop(480),.35),('m1',.1,crowd(1.2),.12),('m2',.05,slap(),.35),*[('m2',.35+.5*i,kaching(),.3) for i in range(3)],('m3',.05,thwip(),.9),('m3',.16,slap(),.75),('m4',.02,boom(.7,90,.6),.4),*[('m4',.1+.3*i,croc(.26,120),.25) for i in range(4)],
('n1',.1,tweet(2800),.15),('n2',.1,magic(1.5),.35),('n2',.85,bjo(),.45),('o1',0,wind_(1.4),.3),('o1',.3,pop(520),.25),('o2',.15,pop(420),.3),('o2',.0,wind_(1.),.25),('o3',.1,pop(420),.4),('o3',1.35,click(1500),.8),('o3',1.37,kaching(),.4)]
E_=[e for e in E_ if e[3]>0]
for id,o,x_,g in E_:put(x_,at(id,o),g,rg.uniform(-.15,.15))
t=np.arange(int(.9*SR))/SR;ir=rg.standard_normal((len(t),2))*np.exp(-t*7)[:,None];wet=np.stack([sg.fftconvolve(bus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=.10*np.abs(bus).max()/np.abs(wet).max()*2
fx=np.tanh((bus+wet)*.9);sf.write('audio/sfx.wav',fx.astype(np.float32),SR)

m,_=sf.read('audio/music_raw.wav');m=m[:N];m=np.vstack([m,np.zeros((N-len(m),2))]) if len(m)<N else m
lev=np.sqrt(sg.fftconvolve((m**2).mean(1),np.ones(SR*2)/(SR*2),'same').clip(1e-7));m=m*(np.clip(.13/lev,.5,2.4))[:,None]
g=np.ones(N);r=int(.05*SR)
def mute(a,b):
    a=int(a*SR);b=int(b*SR);g[a:b]=0;g[a-r:a]=np.linspace(1,0,r);g[b:b+r]=np.minimum(g[b:b+r],np.linspace(0,1,r))
mute(at('a3',-.07),at('a3',0));mute(at('a5',-.05),at('a5',.03));mute(at('d2',.63),at('d2',.72));mute(at('e3',-.08),at('e3',0));mute(at('j1',-.06),at('j1',0));mute(at('k2',-.07),at('k2',0));mute(at('l3',-.10),at('l3',0));mute(at('m3',.02),at('m3',.12))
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
