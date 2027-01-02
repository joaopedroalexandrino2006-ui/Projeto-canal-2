# iguala tons quase iguais (remendo x papel) de um quadro
import cv2,numpy as np
J={'98g':[((8.4,4.4),26)],'99b':[((6,-1.5),34),((1,2.5),30)],'100g':[((5,3.5),100)],'100b':[((6,1.6),22)],'106c':[((5,1),40)]}
for k,L in J.items():
    P=cv2.imread(f'assets/P{k}.png');E=cv2.imread(f'assets/E{k}.png');h,w=P.shape[:2]
    for (u,v),t in L:
        I,y=(P,v/10*h) if v>=0 else (E,E.shape[0]+v/10*h);x=int(u/10*w);y=int(y);c=np.median(I[y-6:y+7,x-6:x+7].reshape(-1,3),0);print(k,c)
        for A in(P,E):
            d=np.linalg.norm(A.astype(float)-c,axis=2);a=np.clip((t-d)/(t*.3),0,1)[...,None];A[:]=(A*(1-a)+c*a).round()
    cv2.imwrite(f'assets/P{k}.png',P);cv2.imwrite(f'assets/E{k}.png',E)
