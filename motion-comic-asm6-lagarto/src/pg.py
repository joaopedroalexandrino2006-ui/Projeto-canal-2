import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import *
cells=[]
for n in (sys.argv[1:] or P):
    p,a,b,c,d=box(n);i=cv2.imread(f'pages/s{p}.png')[b:d,a:c];s=640/i.shape[0];i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=i.shape[:2]
    for k in range(1,10):
        o=i.copy();cv2.line(o,(k*w//10,0),(k*w//10,h),(255,0,255),1);cv2.line(o,(0,k*h//10),(w,k*h//10),(255,0,255),1);i=cv2.addWeighted(i,.35,o,.65,0)
        for q in ((k*w//10-4,9),(3,k*h//10+4)):
            cv2.putText(i,str(k),q,0,.4,(255,255,255),3);cv2.putText(i,str(k),q,0,.4,(200,0,0),1)
    cv2.putText(i,n,(4,h-6),0,.8,(255,255,255),5);cv2.putText(i,n,(4,h-6),0,.8,(0,0,255),2);cells.append(cv2.copyMakeBorder(i,0,4,0,4,0))
rows=[];cur=[];w=0
for c in cells:
    if w+c.shape[1]>1960:rows.append(cur);cur=[];w=0
    cur.append(c);w+=c.shape[1]
rows.append(cur);rows=[cv2.copyMakeBorder(np.hstack(r),0,0,0,1970-sum(c.shape[1] for c in r),0) for r in rows]
for i in range(0,len(rows),2):cv2.imwrite(f'grid/g{i//2}.png',np.vstack(rows[i:i+2]));print(i//2)
