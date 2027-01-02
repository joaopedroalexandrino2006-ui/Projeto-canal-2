# mostra quadro estendido com regua: python3 src/ver.py saida.png 62b 62c ...   (P+sprites; original ao lado)
import sys;sys.path.insert(0,'src')
import cv2,numpy as np,json,os
from panels import *
M=json.load(open('meta.json'));out=sys.argv[1];T=[]
for k in sys.argv[2:]:
    im=cv2.imread(f'assets/P{k}.png');h,w=im.shape[:2]
    e=cv2.imread(f'assets/E{k}.png')[:-22] if os.path.exists(f'assets/E{k}.png') else None
    top=e if e is not None else np.full((h//2,w,3),(230,200,230),np.uint8)
    c=np.vstack([top,im]);y0=top.shape[0]
    for n,m in M.items():
        if n[0]!='P' and m[0]==k and os.path.exists(f'assets/{n}.png') and not os.environ.get('NS'):
            s=cv2.imread(f'assets/{n}.png',-1);a=s[...,3:]/255.;x,y=m[1],m[2]+y0;hh=min(s.shape[0],c.shape[0]-y);ww=min(s.shape[1],w-x);
            if x>=0 and hh>0:c[y:y+hh,x:x+ww]=(c[y:y+hh,x:x+ww]*(1-a[:hh,:ww])+s[:hh,:ww,:3]*a[:hh,:ww]).astype(np.uint8)
    Z=620/w;c=cv2.resize(c,None,fx=Z,fy=Z,interpolation=3)
    if not os.environ.get('NG'):
        for i in range(-5,11):
            y=int((y0+i*h/10)*Z)
            if 0<=y<c.shape[0]:cv2.line(c,(0,y),(620,y),(255,0,255),1);cv2.putText(c,str(i),(1,y+12),0,.42,(0,0,255),1)
        for i in range(1,10):cv2.line(c,(62*i,0),(62*i,c.shape[0]),(255,0,255),1);cv2.putText(c,str(i),(62*i+1,11),0,.42,(0,0,255),1)
    p,A,b,cc,d=box(k);o=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,A*KS:cc*KS];o=cv2.resize(o,(310,int(310*o.shape[0]/o.shape[1])),interpolation=3)
    if not os.environ.get('NG'):c[0:0]=0
    q=np.zeros((1020,(620 if os.environ.get('NO') else 935),3),np.uint8);hh=min(1020,c.shape[0]);q[:hh,:620]=c[:hh]
    if not os.environ.get('NO'):q[:o.shape[0],622:932]=o
    cv2.putText(q,k,(640,990),0,1,(0,255,255),2);T.append(q)
n=int(os.environ.get('CO',2));T+=[np.zeros_like(T[0])]*(-len(T)%n)
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))
