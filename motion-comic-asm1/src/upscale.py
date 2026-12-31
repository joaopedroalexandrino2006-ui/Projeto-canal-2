import sys;I=int(sys.argv[1])
import cv2,numpy as np,torch
from spandrel import ModelLoader
import sys;torch.set_num_threads(2);m=ModelLoader().load_from_file('models/realesr-animevideov3.pth').eval()
U='prints/'  # pasta com os prints das páginas
for o,n in zip("5958239b 942d476a e2f4cf38 ec4454ea 8606afc0 42d54c05 84dcc233 57649de0 a57836e2 62c57c6c 49c8df7a b22288dc ca4b2a1d 8b585393 d20700f8".split(),['cov']+list(range(22,36))):
    im=cv2.imread(U+o+'-image.jpg')[300:2000];cv2.imwrite(f'pages/s{n}.png',im)
for n in (['cov']+list(range(22,36)))[I::2]:
    im=cv2.imread(f'pages/s{n}.png');h,w=im.shape[:2];K=3;out=np.zeros((h*K,w*K,3),np.uint8);T=360;P=10
    with torch.inference_mode():
        for y in range(0,h,T):
            for x in range(0,w,T):
                y0,x0=max(0,y-P),max(0,x-P);y1,x1=min(h,y+T+P),min(w,x+T+P);ye,xe=min(h,y+T),min(w,x+T)
                r=m(torch.from_numpy(im[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]
                r=cv2.resize(r,((x1-x0)*K,(y1-y0)*K),interpolation=cv2.INTER_AREA)
                out[y*K:ye*K,x*K:xe*K]=(r[(y-y0)*K:(ye-y0)*K,(x-x0)*K:(xe-x0)*K]*255).round()
    cv2.imwrite(f'pages/p{n}.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1]);print(n,flush=True)
