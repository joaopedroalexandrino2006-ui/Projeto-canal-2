import sys;sys.path.insert(0,'src')
import cv2,numpy as np,glob,os;from panels import *;from cuts import C
POST={'robot':dict(rm=[(250,190,165)],big=1),'copR':dict(sub=[(5,0),(8.3,0),(8.3,3.2),(5,3.4)],add=[(8.35,1.7),(8.8,1.4),(9.9,1.7),(9.98,2.6),(9.95,3.9),(9.5,4.0),(8.7,4.1),(8.25,3.8),(8.2,3.3),(8.6,2.6)]),
'jjjphone':dict(big=1),'robotpunch':dict(big=1),'spgate':dict(big=1),'copL':dict(),
'jjjback':dict(rm=[(255,221,20),(190,30,30)],big=1),'smythepush':dict(src='c23a',rm=[(255,221,20)],big=1),
'petertired':dict(rm=[(150,140,185),(80,170,215)],big=1),'jjjpoint':dict(rm=[(205,10,85)]),'spsit':dict(rm=[(125,195,225)],big=1),
'robotwall':dict(rm=[(225,140,40)],big=1),'robotrun':dict(rm=[(225,190,40)]),'spbus':dict(src='c19e'),
'smytheangry':dict(sub=[(4,0),(10,0),(10,2.9),(7.6,2.9),(7.2,3.35),(6.3,2.7),(5.9,1.7)],big=1),'kazarstand':dict(rm=[(125,195,225)]),
'spback':dict(add=[(0,3.8),(1.2,3.6),(2.2,3),(3,4.5),(2.6,6),(2.6,8.2),(0,9.9)]),'kazarcarry':dict(uni=['kzsp','bluesp'])}
for n in (sys.argv[1:] or C):
    if not os.path.exists(f'cut/{n}_m.png'): print('no',n);continue
    p,a,b,c,d=box(C[n][0]);im=cv2.imread(f'pages/p{p}.png')[b*2:d*2,a*2:c*2];m=cv2.imread(f'cut/{n}_m.png',0)
    m=cv2.resize(m,(im.shape[1],im.shape[0]))
    o=POST.get(n,{});h,w=m.shape
    if 'src' in o: im=cv2.imread(f"clean/{o['src']}.png")
    for u in o.get('uni',[]): m|=cv2.imread(f'cut/{u}_m.png',0)
    P=lambda q:np.array([[a_*w/10,b_*h/10] for a_,b_ in q],np.int32)
    if 'add' in o: cv2.fillPoly(m,[P(o['add'])],255)
    if 'sub' in o: cv2.fillPoly(m,[P(o['sub'])],0)
    for col in o.get('rm',[]):
        q=(np.abs(im.astype(int)-np.array(col[::-1])).max(2)<52).astype(np.uint8);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((5,5)))
        nn,L,st,_=cv2.connectedComponentsWithStats(q)
        for i in range(1,nn):
            if st[i,4]>250: m[cv2.dilate((L==i).astype(np.uint8),np.ones((3,3)))>0]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7)))
    if o.get('big'):
        nn,L,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8));m[L!=1+st[1:,4].argmax()]=0
    g=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.2);A=np.clip((g/255-.52)*4,0,1)
    ys,xs=np.where(A>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    cv2.imwrite(f'assets/{n}.png',np.dstack([im,(A*255).astype(np.uint8)])[y0:y1,x0:x1],[cv2.IMWRITE_PNG_COMPRESSION,2])
for f in glob.glob('clean/*.png'): cv2.imwrite('assets/'+os.path.basename(f),cv2.imread(f)[8:-8,8:-8],[cv2.IMWRITE_PNG_COMPRESSION,2])
for i in range(10,28): cv2.imwrite(f'assets/pg{i}.jpg',cv2.resize(cv2.imread(f'pages/s{i}.png')[14:-60,30:-30],(420,640),interpolation=cv2.INTER_AREA))
