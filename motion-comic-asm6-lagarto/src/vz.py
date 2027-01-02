import sys,cv2,numpy as np,json
M=json.load(open('meta.json'));T=[];ns=sys.argv[2:]
for a in ns:
    k,*q=a.split(',');y0,y1=(float(q[0]),float(q[1])) if q else (-1,5.5)
    P=cv2.imread(f'assets/P{k}.png');E=cv2.imread(f'assets/E{k}.png')[:-22];h,w=P.shape[:2];c=np.vstack([E,P]);o=E.shape[0];c=c[int(o+y0*h/10):int(o+y1*h/10)];W=488;c=cv2.resize(c,(W,int(c.shape[0]*W/w)),interpolation=3)
    for i in range(1,10):c[::4,i*W//10]=(255,0,255)
    for i in np.arange(np.ceil(y0),y1,1):Y=int((i-y0)*h/10*W/w);c[Y,::4]=(255,0,255);cv2.putText(c,str(int(i)),(1,Y+11),0,.4,(0,0,255),1)
    cv2.putText(c,k,(390,16),0,.6,(0,0,255),2);T.append(c)
H=max(c.shape[0] for c in T);H=min(H,520);T=[cv2.copyMakeBorder(c[:H],0,H-min(H,c.shape[0]),0,2,0) for c in T];T+=[np.zeros_like(T[0])]*(-len(T)%4)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
