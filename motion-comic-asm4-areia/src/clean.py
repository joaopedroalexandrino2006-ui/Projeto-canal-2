import sys;sys.path.insert(0,'src')
import os,cv2,numpy as np,torch;from panels import *
torch.set_num_threads(1);NM=os.environ.get('NM');lama=None if NM else torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# panel: (balloon seeds, characters to remove, extra rects)
J={
'94c':([(1.5,.28)],[],[]),'98h':([(.3,1.2),(9.3,1.5)],[],[]),'98c':([(5,1.35),(.6,3.5)],['sm98c'],[]),
'101d':([(.6,1.5),(5.2,1),],[],[(1.0,3.0,1.75,3.85)]),
'98g':([(8.5,.6),(1,2.3),(9.7,1.6)],['sm98g'],[]),'104e':([(1,1.8)],[],[]),'100b':([(.8,2.7)],[],[(0,0,10,3.0)]),
'100d':([(4.4,.4),(1.8,1.3)],[],[(0,0,4.9,.75)]),'98e':([(.6,1.2),(6.3,.8)],[],[]),'98f':([(1,.9),(5.5,3.1),],[],[(1.2,3.25,2.95,3.85)]),
'106c':([(1,1.2),(3.8,3.5)],[],[(2.4,3.3,4.25,4.25)]),'98i':([(1,1.6),(.5,2.9)],[],[]),
'99b':([(.6,1),(5.6,2.2),(8.6,2.7),(9.3,3.4),(9.2,4.05)],[],[(8.8,3.1,9.6,4.5)]),
'99c':([(4,.4),(.5,2.1),(4.8,1.5),(2,2.9),(7.7,2.75)],[],[(0,0,4.5,.75),(1.6,2.6,3.9,3.55),(7.5,2.5,8.4,3.85)]),
'99e':([(.5,2),(5,2)],['sp99e'],[(8.1,2.8,8.9,3.7)]),'100f':([(.5,2),(5.7,1.5)],[],[]),'100g':([(.5,2),(5.6,1.5)],[],[]),
'104f':([(.9,1.2)],[],[]),'104g':([(.5,1.5),(4.7,1.8),(2.4,3.85)],['pe104g'],[(2.0,3.6,3.4,4.95)]),
'105a':([(.6,1.4),(3.7,.8),(4.3,2.3)],[],[(1.4,2.2,2.7,3.05)]),'105c':([(.8,.7),(1.7,2.5)],[],[]),
'105d':([(.7,1.2),(.5,3.7),(6,2.7)],[],[]),'105e':([(.4,1),(3.7,3)],[],[]),
'105f':([(9.5,.5),(1.5,1.45),(.35,3),(6.3,1.5)],[],[(0,0,10,1.02)]),'109e':([(.5,1)],[],[]),
'109f':([(.6,1.2)],[],[(6.6,1.9,7.85,3.4)]),'109h':([(.7,1),(9.3,8)],['ba109h'],[(1.6,2.5,2.5,3.8)]),
'110c':([(1,1)],[],[]),'110d':([(.5,1.5),(5.5,1)],[],[(8.3,2.0,9.1,3.4)]),'110e':([(.5,1.5),(6.4,1.5)],[],[]),
'110f':([(.5,.6),(.5,3),(5,2.5)],[],[(0,0,10,2.1)]),'110g':([(.8,1),(1.7,2.5)],['sa110g'],[]),
'94d':([(4.7,4.4)],[],[]),'114a':([(.4,.6),(4.5,.7)],[],[(2.6,2.1,5.05,3.95),(6.9,2.9,7.6,3.7)]),
'114f':([(.4,1),(4.8,2)],[],[]),'115d':([(9,.2),(.6,2.5),(7.4,3),(7.7,6.8)],[],[(0,0,10,.62),(0,.5,5,1.0),(7.35,6.0,10,9.85)]),
'114e':([(.6,2),(5.3,1.3),(5.85,1.4)],[],[(5.05,1.0,5.95,1.65)]),
'111a':([(.5,.8),(5,1.2)],[],[(2.5,2.9,4.6,3.6),(7.2,3.0,8.6,4.1)]),
'104h':([(.4,2),(5,1.5)],[],[(6.2,3.55,8.7,4.25)]),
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
        cc=np.median(im[y-3:y+4,x-3:x+4].reshape(-1,3),0);ok=(np.abs(im.astype(int)-cc).max(2)<30).astype(np.uint8);ok[:5]=ok[-5:]=0;ok[:,:5]=ok[:,-5:]=0
        _,Lb,st,_=cv2.connectedComponentsWithStats(ok,connectivity=4);u,cn=np.unique(Lb[y0:y1,x0:x1],return_counts=True)
        cn=cn[u>0];u=u[u>0]
        if not len(u): print('seed miss',n,x,y);continue
        l=u[cn.argmax()]
        r=cv2.copyMakeBorder((Lb==l).astype(np.uint8),20,20,20,20,cv2.BORDER_CONSTANT);r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((5,5)))[20:-20,20:-20]
        if r.mean()>.45: print('big seed',n,x,y,r.mean());continue
        cs,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(M,cs,-1,1,-1)
    M=cv2.dilate(M,np.ones((19,19)))
    for q in [z for z in chars if z!='x']: M|=cv2.dilate((cv2.resize(cv2.imread(f'cut/{q}_m.png',0),(w,h))>0).astype(np.uint8),np.ones((13,13)))|cv2.dilate((cv2.resize(cv2.imread(f'cut/{q}_m.png',0),(w,h))>0).astype(np.uint8),np.ones((17,17)))
    for r in rects: M[int(r[1]*h/10):int(r[3]*h/10),int(r[0]*w/10):int(r[2]*w/10)]=1
    cv2.imwrite(f'clean/{n}_M.png',M*255)
    if NM:continue
    H,W=(h+7)//8*8,(w+7)//8*8
    # borda preta do quadro tambem e refeita, para nao virar moldura no preenchimento
    B=M.copy();B[:5]=B[-5:]=1;B[:,:5]=B[:,-5:]=1
    I=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REFLECT)[:,:,::-1].copy();m=cv2.copyMakeBorder(B,0,H-h,0,W-w,cv2.BORDER_REFLECT)
    with torch.inference_mode(): o=lama(torch.from_numpy(I).permute(2,0,1)[None].float()/255,torch.from_numpy(m)[None,None].float())
    o=(o[0].permute(1,2,0).numpy()[:h,:w,::-1].clip(0,1)*255).astype(np.uint8)
    hi=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
    o2=cv2.resize(o,(w*KS,h*KS),interpolation=cv2.INTER_CUBIC);m2=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(w*KS,h*KS)),(9,9),0)[...,None]
    cv2.imwrite(f'clean/{n}.png',(o2*m2+hi*(1-m2)).astype(np.uint8));print(n,flush=True)
