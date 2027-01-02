import sys;sys.path.insert(0,'src')
import cv2,numpy as np,glob,os,json;from panels import *;from cuts import C
exec(open('src/post.py').read())
meta=json.load(open('meta.json')) if os.path.exists('meta.json') else {}
for k in (sys.argv[1:] or P):
    p,a,b,c,d=box(k);f=f'clean/{k}.png'
    im=cv2.imread(f) if os.path.exists(f) else cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
    H,W_=im.shape[:2];src=im.copy()
    for q,co in FL.get(k,[]):
        if len(co)==2:
            x,y=int(co[0]*W_/10),int(co[1]*H/10);co=np.median(src[y-15:y+15,x-15:x+15].reshape(-1,3),0)
        z=np.zeros((H,W_),np.uint8);cv2.fillPoly(z,[np.int32([(x*W_/10,y*H/10) for x,y in q])],255)
        z=cv2.GaussianBlur(z,(0,0),5)[...,None]/255.;im=(im*(1-z)+np.float32(co)*z).astype(np.uint8)
    for q in LN.get(k,[]):cv2.polylines(im,[np.int32([(x*W_/10,y*H/10) for x,y in q])],False,(10,10,12),11,cv2.LINE_AA)
    meta['P'+k]=[k,im.shape[1],im.shape[0]];cv2.imwrite(f'assets/P{k}.png',im,[cv2.IMWRITE_PNG_COMPRESSION,1])
json.dump(meta,open('meta.json','w'))
