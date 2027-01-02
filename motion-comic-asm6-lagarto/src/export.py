import sys;sys.path.insert(0,'src')
import cv2,numpy as np,glob,os,json;from panels import *;from cuts import C
exec(open('src/post.py').read())
meta=json.load(open('meta.json')) if os.path.exists('meta.json') else {}
for n in ([a for a in sys.argv[1:] if a!='-'] or ([] if '-' in sys.argv else C)):
    if n not in C or not os.path.exists(f'cut/{n}_m.png'):continue
    p,a,b,c,d=box(C[n][0]);im=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS];h,w=im.shape[:2]
    m=cv2.resize(cv2.imread(f'cut/{n}_m.png',0),(w,h));o=POST.get(n,{})
    for u in o.get('uni',[]): m|=cv2.resize(cv2.imread(f'cut/{u}_m.png',0),(w,h))
    for u in o.get('subm',[]): m[cv2.dilate(cv2.resize(cv2.imread(f'cut/{u}_m.png',0),(w,h)),np.ones((9,9)))>127]=0
    F=lambda q:np.array([[x*w/10,y*h/10] for x,y in q],np.int32)
    for q in o.get('add',[]):cv2.fillPoly(m,[F(q)],255)
    for q in o.get('sub',[]):cv2.fillPoly(m,[F(q)],0)
    for col in o.get('rm',[]):
        q=(np.abs(im.astype(int)-np.array(col[::-1])).max(2)<o.get('tol',48)).astype(np.uint8);nn,L,st,_=cv2.connectedComponentsWithStats(q)
        kill=np.isin(L,[i for i in range(1,nn) if st[i,4]>o.get('mn',900)]).astype(np.uint8);m[cv2.dilate(kill,np.ones((5,5)))>0]=0
    if 'key' in o:
        m[:]=0
        for q in o['key']:cv2.fillPoly(m,[F(q)],255)
        m[np.abs(im.astype(int)-np.array(o['kc'][::-1])).max(2)<70]=0;o['big']=.02
    if 'heal' in o:
        im=im.copy();H_=np.zeros((h,w),np.uint8)
        for q in o['heal']:cv2.fillPoly(H_,[F(q)],1)
        im[cv2.dilate(H_,np.ones((9,9)))>0]=o['hc'][::-1];m[H_>0]=255
    if 'paint' in o:
        im=im.copy();X0,Y0,kx,ky=o['pb']
        for q,co in o['paint']:
            z=np.array([[X0+x*kx,Y0+y*ky] for x,y in q],np.int32);cv2.fillPoly(im,[z],co[::-1],cv2.LINE_AA);cv2.fillPoly(m,[z],255)
    for q in o.get('ln',[]):cv2.polylines(im,[F(q)],False,(12,12,12),9,cv2.LINE_AA);cv2.polylines(m,[F(q)],False,255,9)
    if 'only' in o:
        m[:]=0
        for q in o['only']:cv2.fillPoly(m,[F(q)],255)
    if 'hull' in o:
        im=im.copy();c_,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(m);cv2.fillPoly(z,[cv2.convexHull(max(c_,key=len))],255);im[(z>0)&(cv2.erode(m,np.ones((9,9)))==0)&(im.min(2)<400)&(m==0)]=(8,8,8);m=z
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7)))
    nn,L,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8));mx=st[1:,4].max()
    for i in range(1,nn):
        if st[i,4]<mx*(o.get('big') or .03):m[L==i]=0
    cv2.imwrite(f'cut/{n}_f.png',cv2.resize(m,(w//KS,h//KS),interpolation=cv2.INTER_AREA))
    g=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.6);A=np.clip((g/255-.5)*4,0,1)
    ys,xs=np.where(A>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    cv2.imwrite(f'assets/{n}.png',np.dstack([im,(A*255).astype(np.uint8)])[y0:y1,x0:x1],[cv2.IMWRITE_PNG_COMPRESSION,1]);meta[n]=[C[n][0],int(x0),int(y0)]
json.dump(meta,open('meta.json','w'))
