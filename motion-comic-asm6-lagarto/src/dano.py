import cv2,numpy as np,sys
from ext import D
ks=sys.argv[3:];n=int(sys.argv[2]);W=200;cells=[]
for k in ks:
    d=D(k,1);o=d.o[:d.h];E=cv2.imread(f'assets/E{k}.png');P=cv2.imread(f'assets/P{k}.png');full=E if E.shape[0]>d.h*1.3 else np.vstack([E,P]);full=full if P is None or abs(full.shape[1]-d.w)<3 else cv2.resize(full,(d.w,int(full.shape[0]*d.w/full.shape[1])))
    a=full[-d.h:] if full.shape[0]>=d.h else cv2.resize(P,(d.w,d.h));o=o[:a.shape[0]]
    c=cv2.hconcat([cv2.resize(o,(W,int(W*o.shape[0]/o.shape[1]))),cv2.resize(a,(W,int(W*a.shape[0]/a.shape[1])))[:int(W*o.shape[0]/o.shape[1])]]) if True else 0
    cv2.putText(c,k,(3,14),0,.5,(255,0,255),2);cells.append(c)
R=[]
for i in range(0,len(cells),n):
    r=cells[i:i+n];H=max(c.shape[0] for c in r);r=[cv2.copyMakeBorder(c,0,H-c.shape[0],0,6,cv2.BORDER_CONSTANT) for c in r]
    while len(r)<n:r.append(np.zeros((H,2*W+6,3),np.uint8))
    R.append(cv2.hconcat(r))
cv2.imwrite(sys.argv[1],cv2.vconcat(R))
