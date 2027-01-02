# encurta os silencios da narracao (sem mexer na voz)
import numpy as np,soundfile as sf,os
x,sr=sf.read('audio/voz0.wav');e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));q=e<10**(-38/20)*.75
KEEP=.28;cuts=[];i=0;n=len(x)
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        L=(j-i)/sr
        if j<n-10 and L>KEEP+.03:cuts.append((i/sr+KEEP*.55,j/sr-KEEP*.45))
        i=j
    else:i+=1
out=[];p=0;fd=int(.008*sr)
for a,b in cuts+[(n/sr,n/sr)]:
    s=x[int(p*sr):int(a*sr)].copy();s[:fd]*=np.linspace(0,1,fd);s[-fd:]*=np.linspace(1,0,fd);out.append(s);p=b
y=np.concatenate(out);sf.write('audio/voz.wav',y,sr);print(len(cuts),'cortes',len(y)/sr)
os.system('ffmpeg -v error -y -i audio/voz.wav -ar 16000 audio/n16.wav')
