# folhas dos quadros limpos
import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import P
T=[];H=480
for k in P:
    i=cv2.imread(f'clean/{k}.png')
    if i is None:print('falta',k);continue
    s=H/i.shape[0];i=cv2.resize(i,None,fx=s,fy=s,interpolation=3);cv2.putText(i,k,(3,470),0,.7,(255,0,255),2);T.append(cv2.copyMakeBorder(i,0,4,0,4,0))
rows=[];r=[];w=0
for t in T+[None]:
    if t is None or w+t.shape[1]>2000:rows.append(cv2.copyMakeBorder(np.hstack(r),0,0,0,2010-w,0));r=[];w=0
    if t is not None:r.append(t);w+=t.shape[1]
print(len(rows))
for i in range(0,len(rows),3):cv2.imwrite(f'grid/l{i//3}.png',np.vstack(rows[i:i+3]))
