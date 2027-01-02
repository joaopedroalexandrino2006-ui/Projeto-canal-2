import numpy as np,wave
sr=44100;D=31;N=sr*D;L=np.zeros(N);Rr=np.zeros(N);rng=np.random.default_rng(3)
def add(x,t,g=1,p=0):
    i=int(t*sr);x=x[:max(0,N-i)];L[i:i+len(x)]+=x*g*(1-max(0,p));Rr[i:i+len(x)]+=x*g*(1+min(0,p))
tt=lambda d:np.arange(int(d*sr))/sr
def pad(f,d):
    t=tt(d);e=np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6);return sum(np.sin(2*np.pi*f*k*t*(1+dt)+k)/k**1.6 for k in range(1,7) for dt in(-.003,.003))*e*.12
def kick(d=.35):t=tt(d);return np.sin(2*np.pi*(45*t+9*(1-np.exp(-t*28))))*np.exp(-t*11)
def whoosh(d=.6):
    x=np.convolve(rng.normal(size=int(d*sr)),np.ones(14)/14,'same');t=tt(d);return x*np.sin(np.pi*t/d)**3
def bell(f,d=.9):t=tt(d);return(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*5)
def pluck(f,d=.3):t=tt(d);return sum(np.sin(2*np.pi*f*k*t)/k for k in(1,2,3,4))*np.exp(-t*13)*np.minimum(1,t*300)
ch=[(0,5,[73.4,110,146.8,174.6]),(5,3.4,[58.3,87.3,116.5,174.6]),(8.4,3.6,[65.4,98,130.8,155.6]),(12,5.6,[61.7,92.5,123.5,174.6]),(17.6,5.4,[73.4,110,146.8,174.6]),(23,4,[58.3,116.5,146.8,174.6]),(27,4,[65.4,130.8,164.8,196])]
for s,d,fs in ch:
    for i,f in enumerate(fs):add(pad(f,d+.5),s,.6,(-1)**i*.3)
    for k in range(int(d/.25)):
        add(pluck(fs[[0,2,1,3][k%4]]*2),s+k*.25,.10 if s<8 else .17,.4*(-1)**k)
for s in np.arange(0,12,1.0):add(kick(),s,.6);add(kick(),s+.25,.35)
for s in np.arange(12,23,.5):add(kick(),s,.75)
for s in np.arange(25,30.6,.5):add(kick(),s,.8);add(whoosh(.09),s+.25,.5)
for s in(5,8.4,12,17.6,23,24.6):add(whoosh(),s-.25,1.0)
t=tt(1.6);add(np.sin(2*np.pi*(38*t+6*(1-np.exp(-t*9))))*np.exp(-t*2.6)+rng.normal(size=len(t))*np.exp(-t*12)*.25,14.2,1.1)
for k in range(14):add(pluck(300+k*35,.1),19.1+k*.1,.2)
add(kick(.5),20.5,1)
sc=[587,698,880,1047,1175,1397]
for k in range(34):add(bell(sc[rng.integers(6)]),24.8+k*.16,.13,rng.uniform(-.7,.7))
t=tt(3);add(np.sin(2*np.pi*(110*t+60*t*t))*(t/3)**2*.16,27.5)
x=np.stack([L,Rr],1);x=np.tanh(x*1.1/np.percentile(abs(x),99.7));e=np.ones(N);e[-sr//2:]=np.linspace(1,0,sr//2);x*=e[:,None]*.85
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes())
