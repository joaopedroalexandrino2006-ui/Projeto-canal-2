import sys;sys.path.insert(0,'src')
import cv2,numpy as np,os
from panels import *
T=[]
for a in sys.argv[2:]:
    k,x0,y0,x1,y1=a.split(',');x0,y0,x1,y1=map(float,(x0,y0,x1,y1));org=k[0]=='o';k=k.lstrip('o')
    if k[0]=='s':i=cv2.imread(f'assets/{k[1:]}.png',-1);al=i[...,3:]/255.;im=(i[...,:3]*al+np.array([200,0,200])*(1-al)).astype(np.uint8)
    elif org:p,A,b,c,d=box(k);im=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,A*KS:c*KS]
    else:
        im=cv2.imread(f'assets/P{k}.png')
    h,w=im.shape[:2];c=im[int(y0*h/10):int(y1*h/10),int(x0*w/10):int(x1*w/10)].copy();Z=900/c.shape[1];c=cv2.resize(c,None,fx=Z,fy=Z,interpolation=3)
    st=.5 if x1-x0>2.5 else .2
    for i in np.arange(0,10.01,st):
        X=int((i-x0)*w/10*Z);Y=int((i-y0)*h/10*Z)
        if 0<X<900:cv2.line(c,(X,0),(X,c.shape[0]),(255,0,255),1);cv2.putText(c,f'{i:.1f}',(X+1,12),0,.42,(0,0,255),1)
        if 0<Y<c.shape[0]:cv2.line(c,(0,Y),(900,Y),(255,0,255),1);cv2.putText(c,f'{i:.1f}',(1,Y+12),0,.42,(0,0,255),1)
    T.append(c)
H=max(c.shape[0] for c in T);T=[cv2.copyMakeBorder(c,0,H-c.shape[0],0,6,0) for c in T]
n=int(os.environ.get('CO',2));T+=[np.zeros_like(T[0])]*(-len(T)%n);cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))
