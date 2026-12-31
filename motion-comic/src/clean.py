import sys;sys.path.insert(0,'src')
import cv2,numpy as np,torch;from panels import *
torch.set_num_threads(2);lama=torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# name: panel, balloon seeds, character masks to remove, rect list
J={
'c12a':('12a',[(4,.6),(4,1.4),(9.6,2.2),(9.4,4.2),(3,8.2)],[],[]),
'c12b':('12b',[(2.5,.8),(7.5,.8)],[],[]),
'c12d':('12d',[(1,.9),(5.5,.2),(9,2.4),(1.5,1.5)],[],[]),
'c13a':('13a',[(1.5,.3),(.6,2.9),(7,.3),(7.5,3)],[],[]),
'c13f':('13f',[(5,1.2),(.6,2.5),(3.6,2.3),(5.4,6),(7.5,8.3)],[],[]),
'bglab':('17a',[(1,.2),(1.2,1.6),(5.5,.2),(8.5,.2),(8.5,1.6),(7,7.3)],['robot'],[(5.2,1.9,10,10),(1.2,.8,5.6,10)]),
'c17b':('17b',[(1,.2),(5,.6),(5,1.5),(8,2.9),(8.5,7.9),(8.5,9.6)],[],[]),
'c17d':('17d',[(5,1),(5,9.1)],[],[]),
'c20b':('20b',[(1.5,.4),(6,.2),(6,2.6),(7,8.4)],[],[]),
'c21a':('21a',[(5,.2),(5,1.5),(8,2)],[],[]),
'c22c':('22c',[(1.2,.6),(4.9,1.6),(3.8,6.3),(3.8,8.1)],[],[]),
'c23a':('23a',[(2,.8),(2.3,1.3),(7.7,.7),(3.8,8.3)],[],[]),
'c24d':('24d',[(1.9,.8),(6,1.5),(8.5,.8),(8.8,2.3),(8.5,8.2)],[],[]),
'c25a':('25a',[(1.2,1.6),(5.5,.1),(6.8,3.7)],[],[]),
'c25d':('25d',[(5,.1),(4,2),(7.3,7.8),(7.3,9.6)],[],[]),
'c25e':('25e',[(5,.1),(4,.9),(1.4,6.6)],[],[]),
'c26b':('26b',[(5,.9),(5,1.3)],[],[]),
'c26c':('26c',[(1.5,.3),(7,.5),(3,8.9)],[],[]),
'c27a':('27a',[(2,.2),(6,.2),(1.4,5.2)],[],[]),
'c27c':('27c',[(1.5,.2),(5,2.1)],[],[(6.3,2.3,7.2,5.8)]),
'c27d':('27d',[(2,1.1)],[],[]),
'bgsky':('22a',[(.5,.2),(2.5,.2),(2,1.7),(8,.2),(8,1.8),(8,4.1),(8,7),(8,8.3)],['robotswing','spjump'],[(0,2.8,4.9,10),(3.3,.3,7.4,6)]),
'bgstreet':('16c',[(1.5,.2),(8,.2),(8.2,1.3),(9,4.2)],['spfall'],[]),
'bgpark':('10',[(1.7,3.4),(4.3,3.2),(9.2,4.3),(9.2,5.7),(8.4,9)],['kazarcarry'],[(7,6.4,10,9.1)]),
'c19e':('19e',[(5,1.2),(1.5,1.2),(3,1.2),(8.5,.3),(8.5,2.6),(8,9.1)],[],[]),
'bgroof':('12a',[(4,.6),(4,1.4),(9.6,2.2),(9.4,4.2),(3,8.2)],[],[(4,1.4,9.5,10)]),
}
only=sys.argv[1:]
for n,(k,seeds,chars,rects) in J.items():
    if only and n not in only: continue
    p,a,b,c,d=box(k);im=cv2.imread(f'pages/s{p}.png')[b:d,a:c];h,w=im.shape[:2]
    M=np.zeros((h,w),np.uint8)
    hsv=im.astype(int)
    for (x,y) in seeds:
        x=int(x*w/10);y=int(y*h/10)
        x0,y0=max(0,x-14),max(0,y-14);win=hsv[y0:y+15,x0:x+15];q=win.min(2)
        wy,wx=np.unravel_index(q.argmax(),q.shape);ref=win[wy,wx]
        ok=(abs(hsv-ref).max(2)<38).astype(np.uint8);ok[0]=ok[-1]=0;ok[:,0]=ok[:,-1]=0
        _,L=cv2.connectedComponents(ok,connectivity=4);l=L[wy+y0,wx+x0]
        if not l: print('seed miss',n,x,y);continue
        r=(L==l).astype(np.uint8)
        r=cv2.morphologyEx(cv2.copyMakeBorder(r,20,20,20,20,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,np.ones((5,5)))[20:-20,20:-20]
        cs,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(M,cs,-1,1,-1)
    M=cv2.dilate(M,np.ones((13,13)))
    for q in chars: M|=cv2.dilate((cv2.resize(cv2.imread(f'cut/{q}_m.png',0),(w,h))>0).astype(np.uint8),np.ones((17,17)))
    for r in rects: M[int(r[1]*h/10):int(r[3]*h/10),int(r[0]*w/10):int(r[2]*w/10)]=1
    H,W=(h+7)//8*8,(w+7)//8*8
    I=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REFLECT)[:,:,::-1].copy();m=cv2.copyMakeBorder(M,0,H-h,0,W-w,cv2.BORDER_REFLECT)
    with torch.inference_mode(): o=lama(torch.from_numpy(I).permute(2,0,1)[None].float()/255,torch.from_numpy(m)[None,None].float())
    o=(o[0].permute(1,2,0).numpy()[:h,:w,::-1].clip(0,1)*255).astype(np.uint8)
    # composite on hi-res
    hi=cv2.imread(f'pages/p{p}.png')
    hi=hi[b*2:d*2,a*2:c*2] if hi is not None else cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    o2=cv2.resize(o,(w*2,h*2),interpolation=cv2.INTER_CUBIC);m2=cv2.GaussianBlur(cv2.resize(M.astype(np.float32),(w*2,h*2)),(7,7),0)[...,None]
    cv2.imwrite(f'clean/{n}.png',(o2*m2+hi*(1-m2)).astype(np.uint8));print(n,flush=True)
