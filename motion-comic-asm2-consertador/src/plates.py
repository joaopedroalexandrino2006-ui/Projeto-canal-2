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
    if k=='68b':
        F=lambda q:np.int32([(x*W_/10,y*H/10) for x,y in q]);cv2.fillPoly(im,[F([(5.3,3.06),(5.0,3.08),(4.7,3.2),(4.45,3.38),(4.3,3.62),(4.6,3.75),(5.3,3.5)])],(0,0,238),cv2.LINE_AA);cv2.polylines(im,[F([(5.35,3.06),(5.0,3.08),(4.7,3.2),(4.45,3.38),(4.3,3.6),(4.22,3.8)])],False,(10,10,12),10,cv2.LINE_AA)
        for q in([(4.95,3.1),(4.98,3.35),(5.12,3.6)],[(4.62,3.27),(4.72,3.5),(4.9,3.7)]):cv2.polylines(im,[F(q)],False,(10,10,12),5,cv2.LINE_AA)
    if k=='61a':z=int(.212*H);im[:z]=im[z:2*z][::-1]
    if k=='70a':
        y=(im[...,2]>150)&(im[...,1]>150)&(im[...,0]<200);X=np.linspace(0,10,W_)[None];Y=np.linspace(0,10,H)[:,None];g=np.where((Y<8.42)&(X>4.1)&(X<6.3)&((im[...,0]<215)&(im.max(2)>70)|(Y<6.9)),0,1).astype(np.float32);g=cv2.erode(g,np.ones((5,5)));g=cv2.GaussianBlur(g,(0,0),1.5)[...,None];b=src[int(.5*H),int(.1*W_)].astype(float);im=(im*g+b*(1-g)).astype(np.uint8)
    if k in('70a','68h'):X=np.linspace(0,10,W_)[None];Y=np.linspace(0,10,H)[:,None]
    if k=='70a':
        d=((im.max(2)<110)&(Y>6.6)&(Y<8.4)&(X>4.1)&(X<6.3)).astype(np.uint8);o=cv2.dilate(cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((11,11))),np.ones((25,25)));z=(d>0)&(o==0);im[cv2.dilate(z.astype(np.uint8),np.ones((7,7)))>0]=src[int(.5*H),int(.1*W_)];[cv2.line(im,(int(a*W_/10),int(b*H/10)),(int(c*W_/10),int(d_*H/10)),(6,6,8),w,cv2.LINE_AA) for a,b,c,d_,w in((5.0,8.1,5.03,8.7,20),(4.75,8.2,5.0,8.45,9),(5.3,8.2,5.03,8.5,9))]
    if k=='68h':
        z=((X>7.3)&(X<9.05)&(Y>1.4)&(Y<3.75)&(im[...,0]>62)&(im.max(2)>90)).astype(np.uint8);z=cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5)))*255,(0,0),1.5)[...,None]/255.;im=(im*(1-z)+src[int(.23*H),int(.15*W_)]*z).astype(np.uint8)
    meta['P'+k]=[k,im.shape[1],im.shape[0]];cv2.imwrite(f'assets/P{k}.png',im,[cv2.IMWRITE_PNG_COMPRESSION,1])
json.dump(meta,open('meta.json','w'))
