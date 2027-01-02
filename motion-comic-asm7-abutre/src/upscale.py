import sys;I=sys.argv[1]
import cv2,numpy as np,torch
from spandrel import ModelLoader
import sys;torch.set_num_threads(1);m=ModelLoader().load_from_file('models/realesr-animevideov3.pth').eval()
U='paginas/'
for o,n in zip('299d67d7 2b2ae8a4 8d9cc4b2 9f9c0037 2353d96a d5d5fe6f 319c9ce1 b7dfea8e b368029e 8f06b4cb 77aabcb0 d0c1cad0 0ad9e3bd ce7eafa8 19fc3457 fb50d9a5 6eed26c9 0ee2d9a3 0d4952a9 dba37bab b18f7bfc 3922f8b0'.split(),range(186,208)):
    im=cv2.imread(U+o+'-image.jpg')[290:2000];cv2.imwrite(f'pages/s{n}.png',im)
for n in ([int(I)] if int(I)>99 else list(range(186,208))[int(I)::4]):
    im=cv2.imread(f'pages/s{n}.png');h,w=im.shape[:2];K=3;out=np.zeros((h*K,w*K,3),np.uint8);T=360;P=10
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                y0,x0=max(0,y-P),max(0,x-P);y1,x1=min(h,y+T+P),min(w,x+T+P);ye,xe=min(h,y+T),min(w,x+T)
                r=m(torch.from_numpy(im[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]
                r=cv2.resize(r,((x1-x0)*K,(y1-y0)*K),interpolation=cv2.INTER_AREA)
                out[y*K:ye*K,x*K:xe*K]=(r[(y-y0)*K:(ye-y0)*K,(x-x0)*K:(xe-x0)*K]*255).round()
    cv2.imwrite(f'pages/p{n}.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1]);print(n,flush=True)
