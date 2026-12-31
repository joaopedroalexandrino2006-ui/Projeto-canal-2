import sys;sys.path.insert(0,'src')
import cv2,numpy as np,json;from panels import *
M=json.load(open('meta.json'))
def raw(k):p,a,b,c,d=box(k);return cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
def save(n,k,im,m,big=.02,blur=1.8):
    m=cv2.morphologyEx((m>0).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));N,L,s,_=cv2.connectedComponentsWithStats(m);mx=s[1:,4].max();m=np.isin(L,[i for i in range(1,N) if s[i,4]>big*mx]).astype(np.uint8)
    ys,xs=np.where(m);y0,y1,x0,x1=max(0,ys.min()-4),ys.max()+5,max(0,xs.min()-4),xs.max()+5
    a=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),blur*2)-.5)*4,0,1)*255;cv2.imwrite(f'assets/{n}.png',np.dstack([im,a.astype(np.uint8)])[y0:y1,x0:x1]);M[n]=[k,int(x0),int(y0)];print(n,x1-x0,y1-y0)
def poly(im,q):
    h,w=im.shape[:2];m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([[x*w/10,y*h/10] for x,y in q],np.int32)],1);return m
def fill(m):
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,c,-1,1,-1);return m
i=cv2.imread('clean/38d.png');h,w=i.shape[:2];q=cv2.morphologyEx((i.max(2)<60).astype(np.uint8),cv2.MORPH_OPEN,np.ones((41,41)));q=cv2.dilate(q,np.ones((9,9)));q[int(.32*h):]=0;i[q>0]=(150,84,8);save('cap38','38d',i,poly(i,[(.82,.12),(8.95,.12),(8.95,2.5),(9.65,3.25),(9.2,3.45),(8,3.78),(6.5,4.05),(4.8,4.17),(3,4.0),(1.6,3.72),(1,3.4),(.82,2.6)]))
i=raw('39d');b,g,r=[i[...,j].astype(int) for j in(0,1,2)];wm=((r>190)&(b<120)).astype(np.uint8);dk=(i.max(2)<90).astype(np.uint8);wm=cv2.morphologyEx(wm,cv2.MORPH_CLOSE,np.ones((9,9)));m=wm|(dk&cv2.dilate(wm,np.ones((13,13))));h=len(m);m[:int(.70*h)]=0;m[int(.955*h):]=0;m[:,:14]=0;m[:,-14:]=0;m&=poly(i,[(0,7.2),(3.4,7),(4.6,7.9),(9,8),(10,8.4),(10,9.6),(0,9.6)]);save('fi39','39d',i,m)
i=raw('43d');m=poly(i,[(5.0,4.1),(5.05,3.3),(5.35,2.5),(6.2,1.9),(7.6,1.62),(9,1.68),(9.9,1.95),(9.9,5.3),(9,5.3),(7.6,5.95),(6.15,6.65),(5.95,6.6),(6,5.6),(5.2,4.9)]);h,w=m.shape;m|=(cv2.resize(cv2.imread('cut/sp43d_m.png',0),(w,h))>0).astype(np.uint8)
m|=poly(i,[(4.85,5.6),(5.2,4.6),(5.6,5),(5.05,5.7)]);save('par43','43d',i,m)
i=raw('45a');m=(i.max(2)<70).astype(np.uint8);m&=poly(i,[(0,5.9),(3.6,5.9),(4.4,5.7),(5.4,7),(6,6.4),(7.8,6.1),(10,7.6),(10,10),(0,10)]);save('crd45','45a',np.zeros_like(i)+12,fill(m),.02)
i=raw('40i');b,g,r=[i[...,j].astype(int) for j in(0,1,2)];red=((r>190)&(g<70)&(b<70)).astype(np.uint8);m=1-cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((3,3)));h,w=m.shape;m[:int(.375*h)]=0;m[:, :14]=0;m[:,-14:]=0;m[-14:]=0;m&=1-poly(i,[(6.3,0),(8.2,0),(8.2,3.75),(6.3,3.75)]);save('ch40i','40i',i,m,.05)
def head(n,src,e):
    s=cv2.imread(f'assets/{src}.png',-1);h,w=s.shape[:2];m=np.zeros((h,w),np.uint8);cv2.ellipse(m,(int(e[0]*w),int(e[1]*h)),(int(e[2]*w),int(e[3]*h)),e[4],0,360,255,-1);a=np.minimum(s[...,3],cv2.GaussianBlur(m,(0,0),1.5));ys,xs=np.where(a>0);s=s.copy();s[...,3]=a;cv2.imwrite(f'assets/{n}.png',s[ys.min():ys.max()+1,xs.min():xs.max()+1]);print(n,s[ys.min():ys.max()+1,xs.min():xs.max()+1].shape)
head('hdch','ch40b',(.527,.115,.17,.142,0));head('hdsp','fa44',(.665,.37,.305,.40,-4))
p=cv2.imread('pages/p36.png');q=1.17;f=lambda a,b,c,d:p[int((b*q-300)*3):int((d*q-300)*3),int(a*q*3):int(c*q*3)]
cv2.imwrite('assets/page36.png',cv2.resize(f(0,306,923,1690),None,fx=.6,fy=.6,interpolation=3));cv2.imwrite('assets/cred.png',f(62,1499,546,1603));print(f(62,1499,546,1603).shape)
i=raw('37a');cv2.imwrite('assets/palm.png',i[14:int(.155*len(i)),16:-16]);print(i[14:int(.155*len(i)),16:-16].shape)
json.dump(M,open('meta.json','w'))
i=cv2.imread('assets/bl45f.png',-1);h,w=i.shape[:2];N,L,s,_=cv2.connectedComponentsWithStats((i[...,3]>20).astype(np.uint8))
for k in range(1,N):  # mao solta de outro policial
    if s[k,0]>.7*w and s[k,1]+s[k,3]<.42*h:i[cv2.dilate((L==k).astype(np.uint8),np.ones((5,5)))>0,3]=0
cv2.imwrite('assets/bl45f.png',i)
