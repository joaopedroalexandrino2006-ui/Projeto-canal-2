import cv2,sys;sys.path.insert(0,'src')
from panels import *
import numpy as np
cells=[]
for k in P:
    p,a,b,c,d=box(k); im=cv2.imread(f'pages/s{p}.png')[b:d,a:c]
    H=560; s=H/im.shape[0]; im=cv2.resize(im,None,fx=s,fy=s)
    for i in range(1,10):
        x=int(im.shape[1]*i/10);y=H*i//10
        cv2.line(im,(x,0),(x,H),(255,0,255) if i==5 else (255,255,0),1);cv2.line(im,(0,y),(im.shape[1],y),(255,0,255) if i==5 else (255,255,0),1)
    cv2.putText(im,k,(4,26),0,.9,(0,0,0),5);cv2.putText(im,k,(4,26),0,.9,(0,255,0),2)
    cells.append(cv2.copyMakeBorder(im,0,6,0,6,cv2.BORDER_CONSTANT))
rows=[];cur=[];w=0
for c in cells:
    if w+c.shape[1]>1950: rows.append(cur);cur=[];w=0
    cur.append(c);w+=c.shape[1]
rows.append(cur)
rows=[cv2.copyMakeBorder(np.hstack(r),0,0,0,1960-sum(c.shape[1] for c in r),cv2.BORDER_CONSTANT) for r in rows]
for i in range(0,len(rows),3): cv2.imwrite(f'grid/g{i//3}.png',np.vstack(rows[i:i+3]))
print(len(rows))
