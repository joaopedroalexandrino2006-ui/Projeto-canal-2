import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import *;from cuts import C
out=sys.argv[1];cells=[]
for n in sys.argv[2:]:
    k,bx,_,_=C[n];p,a,b,c,d=box(k);im=cv2.imread(f'pages/s{p}.png')[b:d,a:c];im=cv2.resize(im,None,fx=2,fy=2);h,w=im.shape[:2];m=cv2.resize(cv2.imread(f'cut/{n}_m.png',0),(w,h))>127
    o=im.copy();o[~m]=(im[~m]*.22+np.array([255,0,255])*.78)
    x0,x1,y0,y1=[int(max(0,min(10,v))*q/10) for v,q in((bx[0]-.4,w),(bx[2]+.4,w),(bx[1]-.4,h),(bx[3]+.4,h))]
    for j in range(1,10):cv2.line(o,(j*w//10,0),(j*w//10,h),(255,255,0),1);cv2.line(o,(0,j*h//10),(w,j*h//10),(255,255,0),1);cv2.putText(o,str(j),(j*w//10+2,y0+22),0,.7,(0,0,0),2);cv2.putText(o,str(j),(x0+3,j*h//10+8),0,.7,(0,0,0),2)
    o=o[y0:y1,x0:x1];s=min(480/o.shape[1],480/o.shape[0]);o=cv2.resize(o,None,fx=s,fy=s,interpolation=3);q=np.zeros((484,484,3),np.uint8);q[:o.shape[0],:o.shape[1]]=o;cv2.putText(q,n,(4,476),0,.8,(0,255,0),2);cells.append(q)
while len(cells)%4:cells.append(np.zeros_like(cells[0]))
cv2.imwrite(out,np.vstack([np.hstack(cells[i:i+4]) for i in range(0,len(cells),4)]))
