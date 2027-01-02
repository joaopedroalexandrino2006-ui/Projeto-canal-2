import cv2,sys,numpy as np,glob;sys.path.insert(0,'src')
from cuts import C
N=sys.argv[2:] or list(C);cells=[]
for n in N:
    i=cv2.imread(f'assets/{n}.png',-1)
    if i is None:continue
    H=470;s=min(H/i.shape[0],420/i.shape[1]);i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(float)
    a=i[...,3:]/255 if i.shape[2]==4 else 1;o=i[...,:3]*a+np.array([255,0,255])*(1-a);q=np.full((H,o.shape[1]+4,3),40.);q[:o.shape[0],:o.shape[1]]=o
    q=q.astype(np.uint8).copy();cv2.putText(q,n,(2,H-6),0,.7,(0,255,0),2);cells.append(q)
rows=[];cur=[];w=0
for c in cells:
    if w+c.shape[1]>1950:rows.append(cur);cur=[];w=0
    cur.append(c);w+=c.shape[1]
rows.append(cur);rows=[cv2.copyMakeBorder(np.hstack(r),0,0,0,1960-sum(c.shape[1] for c in r),cv2.BORDER_CONSTANT) for r in rows]
for i in range(0,len(rows),4):cv2.imwrite(f'{sys.argv[1]}{i//4}.png',np.vstack(rows[i:i+4]));print(i//4)
