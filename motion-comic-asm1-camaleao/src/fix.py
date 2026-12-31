# conserto de lentes e membros: le assets0/ (recortes originais) e grava assets/
import sys;sys.path.insert(0,'src')
import cv2,numpy as np,json,shutil;from panels import *
M=json.load(open('meta0.json'));rd=lambda n:cv2.imread(f'assets0/{n}.png',-1)
def raw(k):p,a,b,c,d=box(k);return cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
def poly(sh,q):h,w=sh[:2];m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([[x*w/10,y*h/10] for x,y in q],np.int32)],1);return m
def full(n,sh):
    i=rd(n);k,x,y=M[n];m=np.zeros(sh[:2],np.uint8);h,w=i.shape[:2];h=min(h,sh[0]-y);w=min(w,sh[1]-x);m[y:y+h,x:x+w]=i[:h,:w,3]>127;return m
def group(out,k,names,add=(),sub=(),close=25,hole=1e9):
    im=raw(k);m=np.zeros(im.shape[:2],np.uint8)
    for n in names:m|=full(n,im.shape)
    for q in add:m|=poly(im.shape,q)
    if close:m=cv2.morphologyEx(cv2.copyMakeBorder(m,60,60,60,60,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)))[60:-60,60:-60]
    N,L,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4)
    for j in range(1,N):
        x,y,w,h,a=s[j]
        if a<hole and x>0 and y>0 and x+w<m.shape[1] and y+h<m.shape[0]:m[L==j]=1
    for q in sub:m&=1-poly(im.shape,q)
    ys,xs=np.where(m);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    a=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),3.2)-.5)*4,0,1)*255;cv2.imwrite(f'assets/{out}.png',np.dstack([im,a.astype(np.uint8)])[y0:y1,x0:x1]);M[out]=[k,int(x0),int(y0)];print(out,x1-x0,y1-y0)
def patch(i,src,q,to,ang,sc=1,fl=0,under=True):
    # recorta o poligono q (fracoes 0..1 de src), gira/escala em torno do 1o ponto e cola em 'to' (px de i)
    h,w=src.shape[:2];m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([[x*w,y*h] for x,y in q[1:]],np.int32)],255);s=src.astype(np.float32).copy();s[...,3]*=m/255.;px,py=q[0][0]*w,q[0][1]*h
    c,n=np.cos(np.radians(ang))*sc,np.sin(np.radians(ang))*sc;f=-1 if fl else 1;A=np.array([[c*f,-n],[n*f,c]]);t=np.array(to)-A@np.array([px,py]);pm=s.copy();pm[...,:3]*=s[...,3:]/255
    o=cv2.warpAffine(pm,np.c_[A,t],(i.shape[1],i.shape[0]),flags=cv2.INTER_CUBIC).clip(0,255);a=o[...,3:]/255;I=i.astype(np.float32);b=I[...,3:]/255;ip=I[...,:3]*b
    R=(ip+o[...,:3]*(1-b)) if under else (o[...,:3]+ip*(1-a));al=a+b-a*b;return np.dstack([R/np.maximum(al,1e-3),al*255]).clip(0,255).astype(np.uint8)
def pad(i,n,l=0,t=0,r=0,b=0):M[n]=[M[n][0],M[n][1]-l,M[n][2]-t];return cv2.copyMakeBorder(i,t,b,l,r,cv2.BORDER_CONSTANT,value=(0,0,0,0))
def lens(i,bx,Q,ed=.022):
    h,w=i.shape[:2];a,b,c,d=bx;x0,y0,W,H_=a*w,b*h,(c-a)*w,(d-b)*h;z=8;X0,Y0=int(x0),int(y0);roi=i[Y0:int(y0+H_)+1,X0:int(x0+W)+1].astype(np.float32);R,C=roi.shape[:2]
    for g,col in((1,(12,10,12)),(0,(255,255,255))):
        m=np.zeros((R*z,C*z),np.uint8)
        for q in Q:
            p=np.array([[((x0-X0)+x*W/10)*z,((y0-Y0)+y*H_/10)*z] for x,y in q],np.int32);cv2.fillPoly(m,[p],255);
        e=int(ed*W*z)*2+1;m=cv2.GaussianBlur(m,(0,0),e*.35);m=((m>127)*255).astype(np.uint8)
        if g:m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(e*2+1,)*2))
        al=cv2.resize(m,(C,R),interpolation=cv2.INTER_AREA)[...,None]/255.
        if g:al=al*(roi[...,3:]>20)
        roi[...,:3]=roi[...,:3]*(1-al)+np.array(col)*al
        if not g:roi[...,3:]=np.maximum(roi[...,3:],al*255)
    i[Y0:Y0+R,X0:X0+C]=roi.clip(0,255).astype(np.uint8);return i
LENS=dict(
 sp39d=((.21,.24,.40,.46),[[(2.4,4.4),(4.7,5.6),(4.5,6.3),(3.3,6.2),(2.5,5.4)],[(7.3,4.2),(6.3,5.6),(6.5,6.2),(7.3,6),(7.6,5)]]),
 par43=((.10,.64,.30,.78),[[(5.0,4.5),(6.8,3.6),(6.8,4.4),(6.1,5.1),(5.2,5.1)]]),
 sp43g=((0,.10,.22,.34),[[(1.3,2.8),(3.0,3.7),(2.8,4.4),(1.6,4.0)],[(5.4,2.4),(3.9,3.7),(4.1,4.3),(5.2,3.7)]]),
 sp45e=((.50,.22,.72,.50),[[(3.5,4.1),(5.4,5.5),(5.0,6.3),(3.9,5.7)],[(7.8,4.1),(6.2,5.5),(6.5,6.3),(7.7,5.6)]]),
 sp45g=((.74,0,1,.13),[[(5.2,2.1),(7.0,3.1),(6.7,4.0),(5.5,3.5)],[(7.5,3.4),(9.2,4.3),(8.6,5.1),(7.6,4.6)]]),
 sp43c=((.40,0,.60,.20),[[(2.6,4.4),(4.9,5.1),(4.7,6.1),(3.6,6.1),(2.8,5.4)],[(8.2,4.1),(7.2,4.9),(7.3,5.8),(8.1,5.4)]]),
 sp42e=((.25,0,.55,.17),[[(1.9,6.1),(4.1,5.4),(4.0,6.3),(3.1,7.0),(2.2,6.9)]]),
 bo43=((.45,0,.70,.16),[[(3.2,2.5),(4.4,3.9),(4.2,4.9),(3.3,4.3)],[(6.1,2.5),(4.9,3.9),(5.1,4.9),(6.0,4.3)]]),
 he43i=((.62,.17,.75,.32),[[(4.0,4.5),(6.2,5.2),(6.0,6.0),(4.8,5.9)],[(8.1,4.4),(7.4,5.2),(7.6,6.0),(8.1,5.8)]]),
 sp41d=((.42,.04,.68,.28),[[(2.0,3.9),(4.3,3.8),(4.1,4.8),(3.1,5.1),(2.3,4.8)]]),
 sp44a=((.48,0,.78,.16),[[(1.8,3.0),(3.9,4.2),(3.5,4.9),(2.4,4.6)],[(8.7,3.2),(6.7,4.5),(7.0,5.0),(8.1,4.6)]]),
 sp45i=((.22,0,.62,.16),[[(1.8,2.8),(3.4,4.1),(3.1,4.7),(2.2,4.3)],[(8.0,2.7),(5.8,4.2),(6.3,4.8),(7.5,4.1)]]),
 sp38c=((.52,.10,.72,.27),[[(4.1,3.9),(6.5,2.8),(6.1,4.0),(5.0,4.7),(4.3,4.6)],[(2.2,4.5),(2.8,4.9),(2.7,5.5),(2.3,5.2)]]))
S={}
for n,(b,Q) in LENS.items():S[n]=lens(rd(n),b,Q)
exec(open('src/limbs.py').read())
for n,i in S.items():cv2.imwrite(f'assets/{n}.png',i)
json.dump(M,open('meta.json','w'))
