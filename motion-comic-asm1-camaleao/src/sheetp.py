import cv2,numpy as np,glob,re
F=sorted(glob.glob('assets/P*.png'));H=430
for s in range(0,len(F),15):
    T=[]
    for f in F[s:s+15]:
        i=cv2.imread(f);i=cv2.resize(i,(min(640,int(i.shape[1]*H/i.shape[0])),H),interpolation=3);cv2.putText(i,f[8:-4],(6,30),0,1,(0,255,0),3);T.append(i)
    rows=[];cur=[];w=0
    for i in T:
        if w+i.shape[1]>1900:rows.append(cur);cur=[];w=0
        cur.append(i);w+=i.shape[1]+4
    rows.append(cur);o=np.zeros((len(rows)*(H+4),1900,3),np.uint8)
    for r,q in enumerate(rows):
        x=0
        for i in q:o[r*(H+4):r*(H+4)+H,x:x+i.shape[1]]=i;x+=i.shape[1]+4
    cv2.imwrite(f'grid/p{s//15}.png',o)
