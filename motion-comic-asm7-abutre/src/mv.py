# mascaras sobre os quadros
import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import *
T=[]
for k in(sys.argv[2:] or P):
    p,a,b,c,d=box(k);i=cv2.imread(f'pages/s{p}.png')[b:d,a:c].copy();m=cv2.imread(f'clean/{k}_M.png',0)>0;i[m]=(i[m]*.35+np.array([255,0,255])*.65).astype(np.uint8);s=300/i.shape[0];i=cv2.resize(i,None,fx=s,fy=s,interpolation=3);cv2.putText(i,k,(3,295),0,.6,(0,0,255),2);T.append(cv2.copyMakeBorder(i,0,4,0,4,0))
R=[];r=[];w=0
for t in T+[None]:
    if t is None or w+t.shape[1]>2000:R.append(cv2.copyMakeBorder(np.hstack(r),0,0,0,2010-w,0));r=[];w=0
    if t is not None:r.append(t);w+=t.shape[1]
cv2.imwrite(sys.argv[1],np.vstack(R))
