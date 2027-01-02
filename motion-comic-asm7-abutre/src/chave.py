# mascaras por cor: letras de fogo (128g) e clones com as chamas (122f)
import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import *
def R(k):
    p,a,b,c,d=box(k);im=cv2.imread(f'pages/s{p}.png')[b:d,a:c];h,w=im.shape[:2];return cv2.resize(im,(2*w,2*h),interpolation=cv2.INTER_CUBIC).astype(int),2*h,2*w
def S(I,u,v):
    h,w=I.shape[:2];x,y=int(u*w/10),int(v*h/10);return np.median(I[y-12:y+12,x-12:x+12].reshape(-1,3),0)
I,h,w=R('128g');Y,X=np.mgrid[:h,:w];u=X/w*10;v=Y/h*10
d=np.abs(I-S(I,3.5,3.2)).max(2);m=((d>45)&(v<4.0)&~((v>3.05)&(u<6.15))&~((v>3.3)&(u<6.15))).astype(np.uint8);yy=((I[...,2]>190)&(I[...,1]>170)&(I[...,0]<150)).astype(np.uint8);m[(cv2.dilate(yy,np.ones((11,11)))>0)&(v>3.3)]=0
n,L,st,_=cv2.connectedComponentsWithStats(m)
for q in range(1,n):
    if st[q,4]<60:m[L==q]=0
cv2.imwrite('cut/le128g_m.png',m*255)
I,h,w=R('122f');Y,X=np.mgrid[:h,:w];u=X/w*10;v=Y/h*10
M={i:cv2.imread(f'cut/c{i}_m.png',0)>0 for i in range(1,6)};A=np.zeros((h,w),np.uint8)
yl=((I[...,2]>200)&(I[...,1]>190)&(I[...,0]<120))
yl=cv2.dilate(yl.astype(np.uint8),np.ones((9,9)))>0
dk=I.max(2)<95
fl=yl&((I[...,0]<135)|dk)&(v>2.9)
D=np.stack([cv2.distanceTransform((~M[i]).astype(np.uint8),cv2.DIST_L2,5) for i in range(1,6)]);own=D.argmin(0)
G={'k1':[1],'k2':[2],'k3':[3],'k4':[4,5]}
for g,l in G.items():
    m=np.zeros((h,w),bool)
    for i in l:m|=M[i]|(fl&(own==i-1))
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)));
    n,L,st,_=cv2.connectedComponentsWithStats(m)
    for q in range(1,n):
        if st[q,4]<250:m[L==q]=0
    cv2.imwrite(f'cut/{g}_m.png',m*255)
