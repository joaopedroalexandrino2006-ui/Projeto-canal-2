import cv2,numpy as np,json
M=json.load(open('meta.json'));Q=4
for n,L,R,h,cx in(('sp25b',(83,14),(233,14),62,.5),('sp25e',(121,38),(280,12),44,.55)):
    i=cv2.imread(f'assets/{n}.png',-1);pad=80
    if M[n][0].endswith('*') or len(M[n])>3:continue
    c=np.zeros((i.shape[0]+pad,i.shape[1],4),np.uint8);W=i.shape[1];HH=pad+80
    b=np.zeros((HH*Q,W*Q,4),np.uint8);P=lambda x,y:(int(x*Q),int((y+pad)*Q))
    t=np.linspace(0,np.pi,60);mx,my=(L[0]+R[0])/2,(L[1]+R[1])/2;rx=np.hypot(R[0]-L[0],R[1]-L[1])/2;an=np.arctan2(R[1]-L[1],R[0]-L[0])
    def E(rx,ry,t):
        x=-rx*np.cos(t);y=-ry*np.sin(t);return [P(mx+a*np.cos(an)-d*np.sin(an),my+a*np.sin(an)+d*np.cos(an)) for a,d in zip(x,y)]
    pts=np.array(E(rx,h,t)+[P(R[0]-4,R[1]+16),P(L[0]+4,L[1]+16)],np.int32)
    cv2.fillPoly(b,[pts],(0,0,240,255),cv2.LINE_AA)
    K=(0,0,0,255)
    for f in(-.55,-.2,.2,.55):  # meridianos
        cv2.polylines(b,[np.array([P(mx+f*rx*np.cos(u)*np.cos(an)+ (h*np.sin(u))*np.sin(an),my+f*rx*np.cos(u)*np.sin(an)-h*np.sin(u)*np.cos(an)) for u in np.linspace(0,np.pi/2,30)],np.int32)],False,K,3*Q,cv2.LINE_AA)
    for r in(.5,):
        cv2.polylines(b,[np.array(E(rx*.84,h*r,t),np.int32)],False,K,3*Q,cv2.LINE_AA)
    cv2.polylines(b,[np.array(E(rx-2,h-2,t),np.int32)],False,K,5*Q,cv2.LINE_AA)
    b=cv2.resize(b,(W,HH),interpolation=cv2.INTER_AREA);c[:HH]=b
    a=i[...,3:].astype(float)/255;s=c[pad:].astype(float);o=s.copy();o[...,:3]=i[...,:3]*a+s[...,:3]*(1-a);o[...,3:]=np.maximum(i[...,3:],s[...,3:]);c[pad:]=o.astype(np.uint8)
    cv2.imwrite(f'assets/{n}.png',c);M[n]=[M[n][0],M[n][1],M[n][2]-pad,'dome']
json.dump(M,open('meta.json','w'))
