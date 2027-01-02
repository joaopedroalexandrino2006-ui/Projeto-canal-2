# painel + extensao, lado a lado: python3 src/vv.py out cols W paineis
import cv2,numpy as np,sys
out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for k in sys.argv[4:]:
    p=cv2.imread(f'assets/P{k}.png');e=cv2.imread(f'assets/E{k}.png')
    if e is None:print('sem ext',k);continue
    i=np.vstack([e[:-22],p]);h,w=i.shape[:2];H=int(w*1920/1080);i=i[max(0,h-int(H*1.05)):];s=W/w;i=cv2.resize(i,(W,int(i.shape[0]*s)),interpolation=3)
    y=i.shape[0]-int(p.shape[0]*s);cv2.line(i,(0,y),(8,y),(255,0,255),3);cv2.putText(i,k,(4,20),0,.6,(0,0,255),2);T.append(i)
R=[]
for s in range(0,len(T),cols):
    r=T[s:s+cols];H=max(i.shape[0] for i in r);x=np.hstack([cv2.copyMakeBorder(i,H-i.shape[0],0,0,4,0) for i in r]);R.append(cv2.copyMakeBorder(x,0,4,0,cols*(W+4)-x.shape[1],0))
cv2.imwrite(out,np.vstack(R))
