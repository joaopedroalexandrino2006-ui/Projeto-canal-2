import sys;sys.path.insert(0,'src')
import cv2,numpy as np,glob,os,json;from panels import *;from cuts import C
exec(open('src/post.py').read())
meta=json.load(open('meta.json')) if os.path.exists('meta.json') else {}
for n in (sys.argv[1:] or C):
    if n not in C or not os.path.exists(f'cut/{n}_m.png'):continue
    p,a,b,c,d=box(C[n][0]);im=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS];h,w=im.shape[:2]
    m=cv2.resize(cv2.imread(f'cut/{n}_m.png',0),(w,h));o=POST.get(n,{})
    for u in o.get('uni',[]): m|=cv2.resize(cv2.imread(f'cut/{u}_m.png',0),(w,h))
    F=lambda q:np.array([[x*w/10,y*h/10] for x,y in q],np.int32)
    for q in o.get('add',[]):cv2.fillPoly(m,[F(q)],255)
    for q in o.get('sub',[]):cv2.fillPoly(m,[F(q)],0)
    for col in o.get('rm',[]):
        q=(np.abs(im.astype(int)-np.array(col[::-1])).max(2)<o.get('tol',48)).astype(np.uint8);nn,L,st,_=cv2.connectedComponentsWithStats(q)
        kill=np.isin(L,[i for i in range(1,nn) if st[i,4]>o.get('mn',900)]).astype(np.uint8);m[cv2.dilate(kill,np.ones((5,5)))>0]=0
    if 'heal' in o:
        im=im.copy();H_=np.zeros((h,w),np.uint8)
        for q in o['heal']:cv2.fillPoly(H_,[F(q)],1)
        im[cv2.dilate(H_,np.ones((9,9)))>0]=o['hc'][::-1];m[H_>0]=255
    if o.get('dark'):
        m=((im.max(2)<90)*255).astype(np.uint8);m[int(h*.302):]=0;m[:,:int(w*.712)]=0;m[:16]=0;m[:,-16:]=0;o['big']=1;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7)))
    nn,L,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8));mx=st[1:,4].max()
    for i in range(1,nn):
        if st[i,4]<mx*(1 if o.get('big') else .03):m[L==i]=0
    cv2.imwrite(f'cut/{n}_f.png',cv2.resize(m,(w//KS,h//KS),interpolation=cv2.INTER_AREA))
    g=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.6);A=np.clip((g/255-.5)*4,0,1)
    ys,xs=np.where(A>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    cv2.imwrite(f'assets/{n}.png',np.dstack([im,(A*255).astype(np.uint8)])[y0:y1,x0:x1],[cv2.IMWRITE_PNG_COMPRESSION,1]);meta[n]=[C[n][0],int(x0),int(y0)]
for k in P:
    p,a,b,c,d=box(k);f=f'clean/{k}.png'
    im=cv2.imread(f) if os.path.exists(f) else cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
    if k=='20h':
        h,w=im.shape[:2];y0,y1,y2=int(h*.302),int(h*.688),int(h*.722)
        top=np.repeat(im[y0:y0+1],700,0);gr=cv2.resize(im[y1:y2],(w,420),interpolation=cv2.INTER_CUBIC);im=np.vstack([top,im[y0:y1],gr]);meta['ext20h']=[700-y0,im.shape[0],h]
    if k in('11e','12e','12f','14c'): im[:]=np.median(im[int(im.shape[0]*.2):int(im.shape[0]*.45)].reshape(-1,3),0)
    if k=='20g': im[:]=np.median(cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS][int(im.shape[0]*.7):int(im.shape[0]*.8),60:300].reshape(-1,3),0)
    if k=='16a':
        h,w=im.shape[:2];X0=int(w*.4445);y5=int(h*.985);im[16:y5,X0:-16]=255;q=im[16:y5,X0:-16].copy();cv2.circle(q,(int(w*.719)-X0,int(h*.607)-16),int(w*.279),(0,241,255),-1,cv2.LINE_AA);cv2.circle(q,(int(w*.719)-X0,int(h*.607)-16),int(w*.279),(15,11,11),5,cv2.LINE_AA);im[16:y5,X0:-16]=q
    if k=='cov':
        cv2.imwrite('assets/covfull.png',cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS])
    if k=='18a':
        h,w=im.shape[:2]
        for i,q in enumerate([[(0,7.35),(2.62,6.55),(2.98,9.95),(0,9.95)],[(0,5.55),(2.28,5.2),(2.6,6.6),(0,7.2)],[(0,3.95),(1.9,3.55),(2.08,5.2),(0,5.45)]]):
            m=np.zeros((h,w),np.uint8);Q=np.array([[x*w/10,y*h/10] for x,y in q],np.int32);cv2.fillPoly(m,[Q],255);x,y,ww,hh=cv2.boundingRect(Q)
            cv2.imwrite(f'assets/news{i}.png',np.dstack([im,m])[y:y+hh,x:x+ww])
    meta['P'+k]=[k,im.shape[1],im.shape[0]];cv2.imwrite(f'assets/P{k}.png',im,[cv2.IMWRITE_PNG_COMPRESSION,1])
json.dump(meta,open('meta.json','w'))
