# folha de conferencia: 5 quadros/s dos segmentos pedidos
import cv2,numpy as np,sys
out,segs=sys.argv[1],sys.argv[2:];R=[]
for s in segs:
    c=cv2.VideoCapture(f'seg/{s}.mp4');i=0;row=[]
    while True:
        ok,f=c.read()
        if not ok:break
        if i%5==2:row.append(cv2.resize(f,(190,338),interpolation=cv2.INTER_AREA))
        i+=1
    for k in range(0,len(row),10):
        r=np.hstack(row[k:k+10]);R.append(cv2.copyMakeBorder(r,0,3,0,1900-r.shape[1],0))
cv2.imwrite(out,np.vstack(R))
