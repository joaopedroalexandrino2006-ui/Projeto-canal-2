import sys;sys.path.insert(0,'src')
import os,cv2,numpy as np,torch;from panels import *
torch.set_num_threads(1);NM=os.environ.get('NM');lama=None if NM else torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# panel: (balloon seeds, characters to remove, extra rects)
J={
'142a':([(.5,.45),(8.9,.4)],['sp142a'],[(0,0,4.0,1.4),(0,0,3.9,2.6),(0,0,1.5,4.0)]),
'152a':([(2,.3),(6.1,2.5),(6.35,2.9)],[],[]),'150c':([(.3,.3),(4,.2),(4,1.1)],[],[]),'151a':([(.3,1),(4.9,.5)],[],[]),'144f':([(.5,.6),(5,.8),(8.8,3.4)],[],[]),
'145a':([(.4,1),(5.8,.5)],[],[]),'145b':([(1,.5),(.8,2.7)],[],[]),'145c':([(.5,1),(4.1,.4)],[],[]),'145e':([(.5,1),(5.5,.4)],[],[]),'145f':([(.3,.5),(9.3,1),(3.05,2.95)],[],[]),'146b':([(.5,.5),(5.7,1)],[],[]),
'147b':([(.5,.4),(.3,2.5),(3.65,5.4),(4.3,5.28)],[],[]),'147a':([(.4,.5),(5.8,.5)],[],[]),'147d':([(.3,.5),(6.8,1)],[],[]),'147e':([(.6,.4)],[],[]),'147f':([(.3,.5),(5.8,.4)],[],[]),'147g':([(.3,.6),(4.5,.4)],[],[]),
'148a':([(.5,.3),(.4,1.2)],[],[]),'148d':([(.5,.4),(5,.5)],[],[]),'148e':([(1,.3)],[],[]),'148f':([(.5,.3),(7.7,2.95)],['sp148f'],[]),'150b':([(.4,.9),(2.9,.9),(6.5,.9)],[],[(0,0,10,.62)]),
'151b':([(.4,.6),(4.7,.5),(7.35,2.25),(7.95,2.2)],[],[]),'150f':([(.3,1),(2.2,.8),(6.6,.4),(8.65,1.6)],[],[(0,0,6,.6)]),'151c':([(.5,.3)],[],[]),'151f':([(5,2.1),(6.55,3.75)],[],[(0,0,10,2.0),(5.9,1.6,10,2.1)]),
'151d':([(.3,.5),(3.2,.3),(6.3,.4),(1.4,2.2),(1.75,2.45),(2.0,2.6),(9.1,2.7)],[],[]),'151e':([(5.1,.4),(8.1,1.4)],[],[(0,0,4.8,2.0)]),'152f':([(.3,.5),(4.9,.5)],[],[]),'152g':([(2,.5)],[],[]),
'152h':([(.5,.5),(5.3,.5),(6.35,2.75),(6.1,3.25)],[],[]),'153b':([(.3,.3),(5.9,.5),(1.95,4.1),(2.45,4.42),(2.65,4.65),(7.15,4.65),(7.25,5.05)],[],[]),'154g':([(.5,.5),(1,2.1)],[],[]),'153e':([(.5,.5),(5.8,.5),(8.1,2.8),(7.35,3.05)],[],[]),
'153h':([(.8,2),(2.5,3.25)],[],[(0,0,6.9,.7)]),'153g':([(.8,.5),(.4,2),(5.5,2)],[],[]),'154f':([(.5,.5)],['sp154f'],[(5.2,3.4,7.3,4.7)]),
'155g':([(.3,.5),(4.6,8.6)],[],[(5.55,7.3,6.0,8.2)]),'157b':([(.5,.5)],['sp157b']+['bo%d'%i for i in range(11)],[]),'157f':([(.5,.5),(4.4,2.95),(4.4,3.37),(4.4,3.75)],[],[]),'158b':([(.3,.5)],[],[]),
'158d':([],[],[(0,0,10,3.05)]),'158e':([(.3,2.6)],[],[(0,0,10,2.08),(0,0,5.3,2.45)]),'161a':([(.3,.5),(5.1,.5)],[],[]),'161b':([(.8,.5),(4.95,2.3),(5.3,2.55),(5.45,2.8)],[],[]),'161e':([(.4,.6),(5.8,.4)],[],[]),
'160f':([(.4,2.5),(7.4,2.4)],[],[(0,0,10,2.0)]),'162a':([(1.5,.5)],['ca162a'],[]),'161f':([(.15,2.2)],[],[(0,0,10,1.3)]),'162b':([(.2,.6),(4.5,.5),(8.5,.5)],[],[]),
'162f':([(.5,3)],[],[(0,0,10,2.3)]),'163f':([(.15,.7),(2,.5),(6,.3),(8.7,.4)],[],[]),'163g':([(.15,1),(3.5,.3),(7,2.4),(6.75,3.2),(6.5,3.65)],[],[]),'162g':([(.6,.4)],[],[]),'144e':([(.3,.3),(3.2,.3),(5.9,.3),(8,2.7),(1.7,3.1),(2.2,3.65),(2.6,4.2),(2.85,4.57)],[],[]),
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
