# mascaras das esferas de aco (157b): circulos
import sys;sys.path.insert(0,'src')
import cv2,numpy as np;from panels import *
p,a,b,c,d=box('157b');h,w=(d-b)*2,(c-a)*2
for i,(x,y,r,q) in enumerate(((2.58,4.78,1.0,1.13),(4.1,3.15,.57,.69),(6.85,2.12,.52,.5),(.83,5.6,.42,.46),(.55,7.0,.43,.46),(5.78,5.2,.34,.35),(4.48,6.75,.43,.48),(3.7,7.85,.43,.47),(5.63,7.97,.78,.85),(8.3,7.8,.5,.6),(2.3,9.1,.3,.32))):
    m=np.zeros((h,w),np.uint8);cv2.ellipse(m,(int(x*w/10),int(y*h/10)),(int(r*w/10)+1,int(q*h/10)+1),0,0,360,255,-1);cv2.imwrite(f'cut/bo{i}_m.png',m)
