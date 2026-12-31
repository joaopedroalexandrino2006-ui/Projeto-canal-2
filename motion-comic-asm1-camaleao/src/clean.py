import sys;sys.path.insert(0,'src')
import cv2,numpy as np,torch;from panels import *
torch.set_num_threads(2);lama=torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# panel: (balloon seeds, characters to remove, extra rects)
J={
'37a':([(5,2.6)],['pe37'],[(0,0,10,1.6),(4.8,3.7,6.5,4.8)]),
'37b':([(2.5,2)],['x'],[(0,0,4.9,4),(2,3.9,2.9,6),(1.2,6.1,3.3,10),(3.6,7.8,5,10)]),
'38c':([(5,1.2)],['sp38c'],[(5.2,2.2,5.8,4),(0,8,2,10)]),
'38d':([(5,.6),(3,2.8)],['sp38d'],[(1.8,.1,9.7,1.3),(.4,1.5,4.8,4.3),(3,4,3.6,5.8),(7.8,1.2,8.2,6.6)]),
'39i':([(5,.8),(6.3,3.5),(2.3,4.3)],['sp39i'],[(.3,0,10,2),(3.6,1.8,9.6,5),(.8,3.4,4,5.6),(2.3,5,3.3,6)]),
'40d':([(5,1)],[],[(.6,0,9.7,2.6),(4.4,2.4,5.4,3.6)]),
'40f':([(5,1.5),(3,6.7)],[],[(0,0,10,3.3),(0,3,3,5.3),(0,5.2,5.6,9.4)]),
'41a':([(5,1)],['ch41a'],[(.3,0,9.7,2.6),(3.5,2.4,5,3.8)]),
'41b':([(6,2)],[],[(2,0,10,4.1)]),
'41c':([(3.5,2.8)],['pe41c'],[(0,0,10,1.6),(0,1.4,7.7,4),(4.8,3.8,6.6,5),(3.3,4.6,7.3,6)]),
'41d':([(5,1)],['sp41d'],[(0,0,9.7,2.9),(4.6,2.8,5.6,4.2),(1,1.8,2.7,4.6),(5.4,2.5,6.7,5)]),
'41g':([(5,2.2)],['sp41g','mk41g'],[(0,0,10,1),(.4,1,9.5,4),(2,3.8,3.8,5.5)]),
'41h':([(2.5,2.5),(8,2)],['mn41h','ha41h'],[(0,0,3.6,1),(.3,1.2,4.7,4),(4.8,.9,10,3.6)]),
'41i':([(1.2,1.5),(5,1.5),(8,2)],['mn41i','sp41i'],[(0,0,10,3.9),(4,5,7.4,7.7),(0,6,5,8.6)]),
'42a':([(3,2.6),(7.6,2)],['sp42a'],[(0,0,10,4.4),(0,3.5,2,5),(7.6,3.3,9,4.6)]),
'42b':([(2.6,1.6),(7,1.5)],['he42','sp42b'],[(.4,0,10,3.8),(4.4,3.2,6.2,5),(2,3,10,4)]),
'42e':([(1.2,1.5),(5,2),(8.5,2.5)],['sp42e','co42e'],[(0,.8,10,3.7),(.5,3.3,3.5,4.4),(6.5,3.5,8,4.4)]),
'43a':([(3,1.5)],[],[(.3,0,5.9,3.2),(3,3,5.5,5.8)]),
'43c':([(5,.6)],['sp43c'],[(1,0,9,1.4),(6.7,1.2,7.8,2.5),(.6,2.1,9,6.6)]),
'43e':([(4.2,2.4)],['bo43'],[(0,0,5.4,.9),(.2,1,8.2,3.8),(5,3.4,6.2,7),(2.6,7,6.6,9.3)]),
'43g':([(2,2),(7,4.3)],['sp43g','he43g'],[(0,1,4.5,4),(3.8,.4,10,3.4),(5,3.3,9.7,5.2),(2.2,2.4,6.6,5.8)]),
'44a':([(1.5,2),(6,2.4)],['co44a','sp44a','ch44a'],[(0,0,10,1.3),(.3,1.3,2.5,3.5),(2.3,1.1,9.2,4)]),
'44c':([(5,1.2)],[],[(.8,.1,9.6,2.5),(4,2,5.2,5)]),
'44e':([(2,1),(8,.6),(6,2.4)],['c1','c2','c3','s44e'],[(0,0,10,3.8),(5.5,3,7,4.5)]),
'44g':([(2.3,1.4),(7.5,1.4)],['co44g'],[(0,0,10,3)]),
'44h':([(4,1)],[],[(.3,0,9.2,2.5),(3.3,2.3,4.8,3.6)]),
'44i':([(3,1),(8,1)],[],[(.6,0,9.7,2.3),(6.3,2,7.2,3.3)]),
'45b':([(6,.6)],[],[(2.3,0,9.7,1.8),(7,1.5,8.2,2.7)]),
'45e':([(4,3),(6,8.6)],['sp45e'],[(0,0,10,1.7),(.1,2.1,6.6,6),(1.5,6.5,10,10)]),
'45f':([(3,2),(8.5,2.5)],['bl45f','co45f'],[(0,0,10,.9),(0,.8,10,4.5)]),
'45g':([(4,3.8)],['sp45g'],[(0,0,10,2.4),(.3,2.4,8.4,5.6),(4.2,5.3,5.6,6.8)]),
}
part=sys.argv[1]
L=list(J)
if '/' in part:i,k=map(int,part.split('/'));L=L[i::k]
else:L=sys.argv[1:]
for n in L:
    seeds,chars,rects=J[n];p,a,b,c,d=box(n);im=cv2.imread(f'pages/s{p}.png')[b:d,a:c];h,w=im.shape[:2]
    M=np.zeros((h,w),np.uint8);hsv=im.astype(int)
    for (x,y) in seeds:
        x=int(x*w/10);y=int(y*h/10);x0,y0,x1,y1=max(0,x-45),max(0,y-30),x+45,y+30
        ok=(im.min(2)>222).astype(np.uint8);ok[:5]=ok[-5:]=0;ok[:,:5]=ok[:,-5:]=0
        _,Lb,st,_=cv2.connectedComponentsWithStats(ok,connectivity=4);u,cn=np.unique(Lb[y0:y1,x0:x1],return_counts=True)
        cn=cn[u>0];u=u[u>0]
        if not len(u): print('seed miss',n,x,y);continue
        l=u[cn.argmax()]
        r=cv2.copyMakeBorder((Lb==l).astype(np.uint8),20,20,20,20,cv2.BORDER_CONSTANT);r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((5,5)))[20:-20,20:-20]
        if r.mean()>.45: print('big seed',n,x,y,r.mean());continue
        cs,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(M,cs,-1,1,-1)
    M=cv2.dilate(M,np.ones((19,19)))
    for q in [z for z in chars if z!='x']: M|=cv2.dilate((cv2.imread(f'cut/{q}_f.png',0)>0).astype(np.uint8),np.ones((13,13)))|cv2.dilate((cv2.resize(cv2.imread(f'cut/{q}_m.png',0),(w,h))>0).astype(np.uint8),np.ones((17,17)))
    for r in rects: M[int(r[1]*h/10):int(r[3]*h/10),int(r[0]*w/10):int(r[2]*w/10)]=1
    H,W=(h+7)//8*8,(w+7)//8*8
    # borda preta do quadro tambem e refeita, para nao virar moldura no preenchimento
    B=M.copy();B[:5]=B[-5:]=1;B[:,:5]=B[:,-5:]=1
    I=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REFLECT)[:,:,::-1].copy();m=cv2.copyMakeBorder(B,0,H-h,0,W-w,cv2.BORDER_REFLECT)
    with torch.inference_mode(): o=lama(torch.from_numpy(I).permute(2,0,1)[None].float()/255,torch.from_numpy(m)[None,None].float())
    o=(o[0].permute(1,2,0).numpy()[:h,:w,::-1].clip(0,1)*255).astype(np.uint8)
    hi=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
    o2=cv2.resize(o,(w*KS,h*KS),interpolation=cv2.INTER_CUBIC);m2=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(w*KS,h*KS)),(9,9),0)[...,None]
    cv2.imwrite(f'clean/{n}.png',(o2*m2+hi*(1-m2)).astype(np.uint8));print(n,flush=True)
