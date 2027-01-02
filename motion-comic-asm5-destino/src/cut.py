import sys;sys.path.insert(0,'src')
import cv2,numpy as np,onnxruntime as ort,os
from panels import *;from cuts import C
part=sys.argv[1];th=int(sys.argv[2]);names=sys.argv[3:]
so=ort.SessionOptions();so.intra_op_num_threads=th;so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False
enc=ort.InferenceSession('models/sam_vit_b_01ec64.encoder.onnx',so);dec=ort.InferenceSession('models/sam_vit_b_01ec64.decoder.onnx',so)
W,H=1024,684
L0=list(C)
if part!='x': i,k=map(int,part.split('/'));names=L0[i::k]
names=[n for n in names if not os.path.exists(f'cut/{n}_m.png') or '-f' in sys.argv]
for n in names:
    k,bx,pos,neg=C[n]
    p,a,b,c,d=box(k); im=cv2.imread(f'pages/s{p}.png')[b:d,a:c,::-1].copy();h,w=im.shape[:2]
    mg=.7;x0=int(max(0,bx[0]-mg)*w/10);x1=int(min(10,bx[2]+mg)*w/10);y0=int(max(0,bx[1]-mg)*h/10);y1=int(min(10,bx[3]+mg)*h/10)
    cr=im[y0:y1,x0:x1];s=min(W/cr.shape[1],H/cr.shape[0]);r=cv2.resize(cr,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[:H,:W]
    X=np.zeros((H,W,3),np.float32);X[:r.shape[0],:r.shape[1]]=r
    f_=f'cut/emb_{n}.npy'
    if os.path.exists(f_):e=np.load(f_)
    else:e=enc.run(None,{'input_image':X})[0];np.save(f_,e)
    f=lambda q:((q[0]*w/10-x0)*s,(q[1]*h/10-y0)*s)
    ng=[q for q in neg if bx[0]-mg<q[0]<bx[2]+mg and bx[1]-mg<q[1]<bx[3]+mg]
    pts=np.array([[f(q) for q in pos]+[f(q) for q in ng]+[f(bx[:2]),f(bx[2:])]],np.float32)
    lab=np.array([[1]*len(pos)+[0]*len(ng)+[2,3]],np.float32)
    mi=np.zeros((1,1,256,256),np.float32);hm=np.zeros(1,np.float32)
    for it in range(3):
        m,iou,low=dec.run(None,dict(image_embeddings=e,point_coords=pts,point_labels=lab,mask_input=mi,has_mask_input=hm,orig_im_size=np.array([H,W],np.float32)))
        j=int(iou[0].argmax());mi=low[:,j][:,None];hm[:]=1
    m=m[0,j][:r.shape[0],:r.shape[1]]
    lg=np.full((h*2,w*2),-20,np.float32);lg[y0*2:y1*2,x0*2:x1*2]=cv2.resize(m,((x1-x0)*2,(y1-y0)*2),interpolation=cv2.INTER_CUBIC)
    M=(lg>0).astype(np.uint8);A=w*h*4
    for inv,thr in((0,.004),(1,.0012)):
        nn,L,st,_=cv2.connectedComponentsWithStats(1-M if inv else M)
        for q in range(1,nn):
            if st[q,4]<thr*A:M[L==q]=inv
    cv2.imwrite(f'cut/{n}_m.png',M*255);print(n,round(float(iou.max()),2),flush=True)
