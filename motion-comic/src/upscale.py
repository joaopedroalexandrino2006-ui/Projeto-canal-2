import sys,glob,os,cv2,numpy as np,torch
from spandrel import ModelLoader
torch.set_num_threads(4)
m=ModelLoader().load_from_file('models/realesr-animevideov3.pth').eval()
U='/root/.claude/uploads/b2fd2539-09c3-537f-a252-bef6347a7295/'
order="6e2335d3 a2cf2b54 b510219e 29e0841e c315fab2 585fa86c bc0285b8 81089436 041d1790 03a7a148 07320ff7 54bc004c b98f8dc6 b332b076 19acb533 2c368a63 96d8c631 8ecf8506 867723e0".split()
names=[str(n) for n in range(10,16)]+['ui']+[str(n) for n in range(16,28)]
for o,n in zip(order,names):
    if n=='ui' or os.path.exists(f'pages/p{n}.png'): continue
    im=cv2.imread(U+o+'-image.jpg')
    im=im[352:1985]
    cv2.imwrite(f'pages/s{n}.png',im)
for n in names:
    if n=='ui' or os.path.exists(f'pages/p{n}.png'): continue
    im=cv2.imread(f'pages/s{n}.png'); h,w=im.shape[:2]
    out=np.zeros((h*2,w*2,3),np.uint8); T=360;P=10
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                y0,x0=max(0,y-P),max(0,x-P);y1,x1=min(h,y+T+P),min(w,x+T+P)
                t=torch.from_numpy(im[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255
                r=m(t)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]
                r=cv2.resize(r,((x1-x0)*2,(y1-y0)*2),interpolation=cv2.INTER_AREA)
                ye,xe=min(h,y+T),min(w,x+T)
                out[y*2:ye*2,x*2:xe*2]=(r[(y-y0)*2:(ye-y0)*2,(x-x0)*2:(xe-x0)*2]*255).round()
    cv2.imwrite(f'pages/p{n}.png',out); print(n,flush=True)
