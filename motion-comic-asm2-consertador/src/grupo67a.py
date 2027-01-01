# grupo da pagina 67 (fundo branco): mascara pelo contorno do desenho, sem perder pescoco, antenas, maos e pernas
import sys;sys.path.insert(0,'src')
import cv2,numpy as np,json
from panels import *
p,a,b,c,d=box('67a');im=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS];H,W=im.shape[:2]
F=lambda q:np.int32([(x*W/10,y*H/10) for x,y in q])
lo=im.min(2);wh=(lo>205).astype(np.uint8)
wh[int(.5+.908*H):]|=((im[...,2]>215)&(im[...,1]>205)&(im[...,0]>130)).astype(np.uint8)[int(.5+.908*H):]   # piso creme
fg=1-wh
n,L,st,ce=cv2.connectedComponentsWithStats(wh,connectivity=4)
for i in range(1,n):
    x,y=ce[i][0]/W*10,ce[i][1]/H*10
    lente=6.8<x<7.7 and 4<y<4.9;teia=(5.6<x<6.25 and 6.1<y<6.9) or (6.2<x<8.3 and 5.9<y<7.5)
    if st[i,4]<260 or lente or(teia and st[i,4]<5000):fg[L==i]=1
for q in ([(0,0),(10,0),(10,2.6),(6.6,2.6),(5.7,2.6),(0,2.6)],[(.9,0),(1.75,0),(1.6,3.3),(.9,3.3)],[(4.3,0),(5.1,0),(4.9,3.3),(4.4,3.3)],[(7.2,0),(8.1,0),(7.8,3.12),(7.3,3.12)]):cv2.fillPoly(fg,[F(q)],0)
# piso: so perto dos pes do recorte antigo
old=cv2.imread('grid/sp67a_old.png',-1)[...,3];o=np.zeros((H,W),np.uint8);o[387:387+old.shape[0],6:6+old.shape[1]]=old>127
y=int(.908*H);fg[y:]&=cv2.dilate(o,np.ones((9,9)))[y:]
m=20;fg[:,:m]&=cv2.dilate(o,np.ones((9,9)))[:,:m];fg[:,-m:]=0
n,L,st,_=cv2.connectedComponentsWithStats(fg,connectivity=8);k=np.zeros_like(fg)
for i in range(1,n):
    if st[i,4]>6000:k[L==i]=1
g=cv2.GaussianBlur(k.astype(np.float32),(0,0),1.6);A=np.clip((g-.5)*3+.35,0,1)
ys,xs=np.where(A>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
cv2.imwrite('assets/sp67a.png',np.dstack([im,(A*255).astype(np.uint8)])[y0:y1,x0:x1]);M=json.load(open('meta.json'));M['sp67a']=['67a',int(x0),int(y0)];json.dump(M,open('meta.json','w'));print(x0,y0,x1,y1)
