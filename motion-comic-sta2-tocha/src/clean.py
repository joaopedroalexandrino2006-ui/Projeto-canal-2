import sys;sys.path.insert(0,'src')
import os,cv2,numpy as np,torch;from panels import *
torch.set_num_threads(1);NM=os.environ.get('NM');lama=None if NM else torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# panel: (balloon seeds, characters to remove, extra rects)
J={
'116a':([(.5,.5),(2.9,.3),(5.95,.6),(9.0,.6),(.3,5.2),(7.3,7.3),(9.3,8.5)],['sp116a','to116a'],[(.15,5.0,2.3,9.05),(3.5,.35,6.0,1.15),(4.4,2.2,6.8,3.3),(1.9,2.3,3.1,3.2)]),
'118d':([(5,.58),(.8,1.9)],[],[]),'119a':([(.5,1.1),(1.0,2.3)],[],[]),'119d':([(9.2,1.6)],[],[(0,0,3.75,.65)]),
'119e':([(1.5,2.0),(4.2,2.6)],['ca119e'],[(0,0,10,1.3)]),'119f':([(3.6,1.5),(4.6,1.2)],[],[]),'119g':([(2.8,2.0),(8.9,1.2)],[],[(0,0,10,.6)]),
'120b':([(2.55,1.0)],[],[]),'120c':([(.15,.25),(1.2,2.3),(6.2,1.6)],[],[]),'120f':([(5.6,1.3),(5.6,2.6)],['sp120f'],[(0,0,10,1.0)]),
'121d':([(4.9,.7)],[],[(6.0,0,10,2.7),(6.9,2.5,8.3,4.1)]),'121f':([(4.3,.7),(7.0,.6)],[],[]),
'122a':([(.6,.5)],[],[]),'122b':([(9.5,.8)],[],[]),'122d':([(6.4,1)],[],[]),'122e':([(.5,1),(7.25,.35),(8.5,1.65)],[],[]),'122f':([(1.2,1)],['k1','k2','k3','k4'],[(3.0,2.0,7.3,3.6)]),
'123d':([(.3,.3),(6.9,.6)],[],[(2.95,2.1,3.85,2.7),(3.0,2.7,3.5,3.2),(2.15,3.95,2.45,4.25)]),'123e':([(6.3,7.6)],[],[]),'123g':([(.9,1)],[],[]),
'124h':([],[],[(0,0,10,3.0),(4.8,2.7,7.0,4.0)]),'125g':([(.3,1.0),(9.7,1.0)],['to125g','sp125g'],[]),'126a':([(4.5,.7)],[],[(5.35,1.85,6.4,3.1)]),
'127c':([(.6,.3),(6.6,1.6)],[],[]),'128c':([(.2,.4),(6.4,2.3),(3.9,3.2)],[],[(0,0,10,1.3)]),'128g':([(.7,4.2)],['le128g'],[]),
'129f':([(3.0,.9),(3.7,.9)],[],[(2.4,2.4,3.3,3.0)]),'130a':([(.5,.9),(3.6,1.5)],[],[]),'130b':([(4.1,.8),(9.6,.9)],[],[]),'130c':([(.8,1)],[],[]),
'130d':([(.6,1.4),],[],[]),'130e':([(.9,1)],[],[]),'130f':([(3.3,2.5)],[],[(0,0,10,1.65)]),'131a':([(1.2,.5),(8.9,.5)],['sp131a'],[]),
'131f':([(5.6,.9),(6.2,1)],[],[]),'133h':([(1.0,.6),(2.5,1.6),(5.7,1)],[],[]),'134a':([],[],[(0,0,5.35,2.9)]),'134b':([(.5,.8)],['ra134b'],[]),
'134d':([(.6,1),(2.9,1),(9.7,.9)],[],[]),'134e':([(2.7,1.5),(9.5,1.2)],[],[]),'134f':([(.1,1.9),(.9,2.85),(5.1,1.2)],[],[]),'134g':([(.5,.3),(4.8,1.6),(3.9,3.2)],[],[]),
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
