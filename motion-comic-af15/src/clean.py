import sys;sys.path.insert(0,'src')
import cv2,numpy as np,torch;from panels import *
torch.set_num_threads(2);lama=torch.jit.load('models/big-lama.pt',map_location='cpu').eval()
# panel: (balloon seeds, characters to remove, extra rects)
J={
'cov':([(1.2,2.0+1),(1.2,4.6)],['cvsp','cvth'],[(0,2.85,2.95,6.05),(2.6,2.9,7,4.2),(5.4,8.2,8,9.7),(8.4,2.4,10,4),(4.4,4.3,7,5.5),(4,7.4,5.3,8.7),(3.2,6.6,4.2,7.8)]),
'10a':([(1,3.6),(3.2,3.6),(5.7,3.6)],['peA','grpA'],[(0,0,6.6,1.75),(4.8,9.7,7.9,10)]),
'11a':([(3,2),(8.3,2.2)],['benB','petB'],[(0,0,10,1.75)]),
'11b':([(2,1.6),(7.5,1.2)],['may','petC','ben'],[(0,0,10,1.05)]),
'11d':([(2.5,2),(7.5,2)],['peD','sal'],[(0,0,10,1.7)]),
'11e':([(2,.5),(7.5,.5)],['flash','peE'],[]),
'11h':([(5,.3)],['peH'],[]),
'12b':([],[],[(4.1,0,5.7,6.5)]),
'12d':([(4.4,2.6)],['peI'],[]),
'12e':([(5,.4)],['peJ','hndJ'],[]),
'12f':([(1.5,1),(5,1.5),(8.5,1)],['peF','men'],[]),
'12h':([(1.8,2.1),(4.6,3)],['car','pj'],[(0,5.2,6.2,9.1),(0,0,10,1.95),(5.8,1.8,7,3.8)]),
'13a':([(3,.2)],['pw'],[(2.4,1.8,4.4,3.1)]),
'13b':([(4,.4),(8,.3)],['boy','clim'],[]),
'13c':([(1.5,.3),(7,.2)],['pc'],[(3.4,2.4,4.2,3.6),(5.4,2.4,6,3.6),(5.2,1.8,6.2,3.8)]),
'13d':([(7.5,.2)],['peK'],[]),
'13f':([(5,.2)],[],[]),
'13g':([(2,1.2)],['peL','lut'],[(0,0,4.8,.75)]),
'14b':([(3,.2)],['hogb','msk'],[]),
'14c':([],['mC','hC'],[(9,4.6,10,6),(3.4,3.4,9.8,4.2),(1.6,4.2,2.4,5.6)]),
'14d':([(5,.4),(3,5.6)],['mD','hD'],[]),
'14e':([(2,.2)],['mE','hE'],[(1.4,1.9,3.8,3.9),(7.5,2.2,9.3,3.2)]),
'14g':([(2,.3),(3.3,1.9),(8,.4)],['prod'],[(7.7,2.3,8.6,2.8),(0,1.8,.6,4.6)]),
'15a':([(4,.3),(8.6,3)],['prA','mA'],[(3.5,6,5,10),(7.6,3.1,8.9,4.6)]),
'15b':([(3,1),(8,.5)],['peM','par'],[(0,0,5.6,.6)]),
'15d':([(7,.3)],['peN'],[]),
'15e':([(2,.6)],['spO'],[(4.9,.6,6.4,2.1)]),
'15h':([(3,7)],['spH'],[]),
'16a':([(1.2,4.6)],['spA','tec'],[(0,0,5.6,4)]),
'17a':([(1.4,1.8),(4,1.4),(8,1.4),(8,3.7)],['spF'],[(0,0,10,1.4),(8,1,10,2.1)]),
'17b':([(2.3,.3),(6,.4)],['spB','thB','coB'],[(2.3,2.6,4.1,3.4)]),
'17c':([(5,.7)],['leg'],[]),
'17d':([(5,.3)],['ldD'],[]),
'17e':([(2.5,.4),(7.5,.3)],['coE','spE'],[(2.4,2.2,3.5,3.8),(6.9,2.3,7.9,3.9)]),
'17g':([(2,1),(7,.9)],['coG','spG'],[(0,8,6,10),(1.5,2.3,2.5,3.6),(6.7,2.7,7.8,4.3)]),
'18a':([],['spQ'],[(0,0,9.6,1)]),
'18b':([(2,1.8)],['peP'],[(0,0,10,1.45)]),
'18c':([(2,.4),(7.5,.3)],['coQ','peQ'],[(3.6,5,4.4,7)]),
'18f':([(3.5,.3)],['peR'],[]),
'19b':([(4,.3)],['spS'],[]),
'19c':([(2,1.4)],[],[(0,0,5.7,.65)]),
'19e':([(1.3,1),(8.5,1.2)],['spT','thT'],[(2.6,5.4,3.8,6.8),(3.6,9,5.2,10)]),
'20b':([(2,.2)],['thU','hnU'],[]),
'20c':([(7.3,.25)],['thV','spV'],[(4.5,2.2,10,8.7),(3.4,1.3,6,5)]),
'20d':([(2,1),(8.4,.5)],['spX','ldX'],[(6.2,.4,7.1,2.2),(3,2,4.4,3.6)]),
'20g':([(2.3,1.3)],['peG'],[(0,0,6,1.05)]),
'20h':([],['sil'],[]),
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
    for q in chars: M|=cv2.dilate((cv2.imread(f'cut/{q}_f.png',0)>0).astype(np.uint8),np.ones((13,13)))|cv2.dilate((cv2.resize(cv2.imread(f'cut/{q}_m.png',0),(w,h))>0).astype(np.uint8),np.ones((17,17)))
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
