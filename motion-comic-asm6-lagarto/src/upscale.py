import sys;I=sys.argv[1]
import cv2,numpy as np,torch
from spandrel import ModelLoader
import sys;torch.set_num_threads(1);m=ModelLoader().load_from_file('models/realesr-animevideov3.pth').eval()
U='paginas/'
for o,n in zip('532aad9c 2ca09a9a 3cb00c6f f7b54d11 f92003f3 30f4fb43 65ff1dbd cb508e9c 3d590621 3e7cd500 ae133fdb baed7fa5 fe3f7896 e8352b78 8be58973 95471c5a 650c6369 bde0ffd4 eebde93e 7f4415e7 b565b7c0 3ebbc59d'.split(),range(164,186)):
    im=cv2.imread(U+o+'-image.jpg')[300:2000];cv2.imwrite(f'pages/s{n}.png',im)
for n in ([int(I)] if int(I)>99 else list(range(164,186))[int(I)::4]):
    im=cv2.imread(f'pages/s{n}.png');h,w=im.shape[:2];K=3;out=np.zeros((h*K,w*K,3),np.uint8);T=360;P=10
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                y0,x0=max(0,y-P),max(0,x-P);y1,x1=min(h,y+T+P),min(w,x+T+P);ye,xe=min(h,y+T),min(w,x+T)
                r=m(torch.from_numpy(im[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]
                r=cv2.resize(r,((x1-x0)*K,(y1-y0)*K),interpolation=cv2.INTER_AREA)
                out[y*K:ye*K,x*K:xe*K]=(r[(y-y0)*K:(ye-y0)*K,(x-x0)*K:(xe-x0)*K]*255).round()
    cv2.imwrite(f'pages/p{n}.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1]);print(n,flush=True)
