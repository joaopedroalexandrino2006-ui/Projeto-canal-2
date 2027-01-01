# reconstroi o topo do cabelo do professor (o balao cortava) no sprite pr62b
import cv2,numpy as np,json,sys;sys.path.insert(0,'src')
from extlib import smooth
i=cv2.imread('base/pr62b.png',-1);M=json.load(open('base/meta.json'));_,W,H=M['P62b'];k,x0,y0=M['pr62b'];up=90
c=cv2.copyMakeBorder(i,up,0,0,0,cv2.BORDER_CONSTANT,value=(0,0,0,0));S=4
T=lambda p:np.float32([(x*W/10-x0,y*H/10-y0+up) for x,y in p])
def ly(polys):
    m=np.zeros((c.shape[0]*S,c.shape[1]*S),np.uint8)
    for q in polys:cv2.fillPoly(m,[np.int32(q*S)],255)
    return cv2.resize(m,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_AREA)/255.
def st(p,w):
    q=smooth(T(p));n=len(q);t=np.gradient(q,axis=0);t/=np.hypot(*t.T)[:,None]+1e-6;N=np.c_[-t[:,1],t[:,0]];u=np.linspace(0,1,n);r=(w/2*np.clip(np.sin(u*np.pi)**.35,.25,1))[:,None];return np.vstack([q+N*r,(q-N*r)[::-1]])
top=[(4.06,4.72),(4.07,4.58),(4.13,4.42),(4.25,4.24),(4.42,4.11),(4.66,4.03),(4.9,3.98),(5.14,3.98),(5.36,4.04),(5.54,4.15),(5.68,4.31),(5.75,4.47),(5.77,4.6)]
def put(a,co):
    global c
    v=c.astype(np.float32)/255;a=a[...,None];A=v[...,3:];nA=a+A*(1-a);v[...,:3]=np.where(nA>0,(np.array(co)*a+v[...,:3]*A*(1-a))/np.maximum(nA,1e-6),0);v[...,3:]=nA;c=(v*255).round().astype(np.uint8)
put(ly([np.vstack([smooth(T(top)),T([(5.7,4.62),(5.62,4.5),(5.5,4.52),(4.5,4.52),(4.25,4.6),(4.12,4.75)])])]),(1,1,1))
tr=[([(4.07,4.6),(4.13,4.42),(4.25,4.24),(4.4,4.12)],11),([(4.45,4.1),(4.66,4.02),(4.88,3.97)],10),([(4.94,3.96),(5.14,3.97),(5.36,4.03),(5.5,4.12)],11),([(5.54,4.14),(5.68,4.3),(5.755,4.47),(5.775,4.6)],11),
 ([(4.3,4.5),(4.36,4.36),(4.48,4.26)],7),([(4.52,4.42),(4.6,4.3),(4.73,4.22)],7),([(4.86,4.34),(4.93,4.22),(5.05,4.15)],7),([(5.16,4.38),(5.2,4.25),(5.3,4.18)],7),([(5.42,4.42),(5.44,4.3),(5.4,4.2)],7),([(5.58,4.46),(5.6,4.36),(5.56,4.28)],8),([(4.2,4.62),(4.23,4.5),(4.3,4.4)],6),([(4.7,4.14),(4.84,4.08),(4.98,4.07)],6),([(5.15,4.08),(5.28,4.12),(5.38,4.2)],6)]
put(ly([st(p,w) for p,w in [(p,w*.68) for p,w in tr]]),(.04,.04,.05))
cv2.imwrite('assets/pr62b.png',c);m=json.load(open('meta.json'));m['pr62b']=[k,x0,y0-up];json.dump(m,open('meta.json','w'))
b=c[...,3:]/255.;cv2.imwrite('grid/hair.png',(c[...,:3]*b+np.array([190,230,200])*(1-b)).astype(np.uint8)[:420])
