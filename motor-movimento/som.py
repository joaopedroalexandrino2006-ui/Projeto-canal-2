import re,numpy as np,soundfile as sf
src=open('src/sfx.py').read();exec('\n'.join(l for l in src.split('\nat=lambda')[0].split('\n')))
for n in('thwip','wind_','alrm','ding','kaching','page'):exec(re.search(r'^def %s\(.*$'%n,src,re.M).group(0))
D=9.44;n=int(D*SR)
put(alrm(.8),0,.10);put(click(1500),.46,.45);put(whoosh(.7,200,2400),.74,.5);put(wind_(1.4),1.0,.35);put(whoosh(.6,300,3000),2.1,.6)
put(engine(1.9),2.35,.22);put(whoosh(.4),3.32,.6);put(wind_(1.0),3.5,.2);put(thwip(),4.56,.6);put(whoosh(.8,250,2200),4.85,.35);put(boom(.7,90,.5),5.93,.5)
put(pop(420),6.42,.35);put(ding(),6.5,.2);put(kaching(),6.98,.28);put(pop(300),7.32,.4);put(whoosh(.3),7.58,.5);put(boom(1.,80,.8),7.80,.65);put(page(),7.95,.3);put(page(),8.25,.18)
fx=bus[:n];m,_=sf.read('audio/music.wav',always_2d=True);v,_=sf.read('audio/voz_tratada.wav',always_2d=True);m=m[:n];v=v[:n]
e=np.sqrt(sg.sosfiltfilt(sg.butter(2,6,'low',fs=SR,output='sos'),v.mean(1)**2).clip(0));a=np.clip(e/.05,0,1)[:,None]
x=v+m*.62*(1-.56*a)+fx*.62*(1-.38*a);f=int(.35*SR);x[-f:]*=np.linspace(1,0,f)[:,None];sf.write('seg2/a.wav',x,SR);print('pico',abs(x).max())
