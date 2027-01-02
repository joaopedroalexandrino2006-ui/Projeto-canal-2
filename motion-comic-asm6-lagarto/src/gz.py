# zoom com grade: python3 src/gz.py out.png cols W k,y0,y1 ... (o prefixo = original, a prefixo = assets com extensao)
import cv2,numpy as np,sys
sys.path.insert(0,'src')
from panels import P
out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for a in sys.argv[4:]:
    k,y0,y1=a.split(',');o=k[0]=='o';A=k[0]=='a';k=k.lstrip('oa');y0=float(y0);y1=float(y1)
    n,a0,b0,a1,b1=P[k];i=cv2.imread(f'pages/p{n}.png')[b0*3:b1*3,a0*3:a1*3] if o else (cv2.imread(f'assets/P{k}.png') if A else cv2.imread(f'clean/{k}.png'))
    h,w=i.shape[:2];i=i[int(y0*h/10):int(y1*h/10)];s=W/w;i=cv2.resize(i,(W,int(i.shape[0]*s)),interpolation=3)
    for a in range(1,10):i[::4,a*W//10]=(255,0,255);cv2.putText(i,str(a),(a*W//10,10),0,.4,(255,0,255),1)
    y=np.ceil(y0*2)/2
    while y<y1:
        q=int((y-y0)*h/10*s)
        if q<i.shape[0]:i[q,::4]=(255,0,255);cv2.putText(i,f'{y:g}',(0,q+10),0,.4,(255,0,0),1)
        y+=.5
    cv2.putText(i,k,(W-60,20),0,.6,(0,0,255),2);T.append(i)
R=[]
for s in range(0,len(T),cols):
    r=T[s:s+cols];H=max(i.shape[0] for i in r);x=np.hstack([cv2.copyMakeBorder(i,0,H-i.shape[0],0,4,0) for i in r]);R.append(cv2.copyMakeBorder(x,0,4,0,cols*(W+4)-x.shape[1],0))
cv2.imwrite(out,np.vstack(R))
