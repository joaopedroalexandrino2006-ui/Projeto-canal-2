# continua o cenario do quadro para cima, com o mesmo traco da HQ (paredes, vigas, janelas, canos, maquinas, tijolos, fumaca)
import cv2,numpy as np
from panels import *
K_=(12,10,10);WH=(253,253,253);EXT=7.4
def mix(a,b,t):return tuple(float(x*(1-t)+y*t) for x,y in zip(a,b))
def smooth(p,n=14):
    p=np.float32(p)
    if len(p)<3:return p
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for u in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.float32(o+[p[-1]])
class D:
    def __init__(s,k,seed=1):
        s.k=k;s.b=cv2.imread(f'base/P{k}.png');s.h,s.w=s.b.shape[:2];s.T=max(EXT,(1.9*s.w/s.h-1)*10);s.e=int(s.T*s.h/10);s.r=np.random.RandomState(seed)
        p,a,b,c,d=box(k);s.o=cv2.imread(f'pages/p{p}.png')[b*KS:d*KS,a*KS:c*KS]
        b=s.b.copy();b[:38]=b[38];s.c=np.vstack([np.repeat(b[:1],s.e,0),b]);s.o=s.o.copy();s.o[:36]=s.o[36]
    def orig(s,zones,er=11,rects=()):
        # parte do desenho original e troca so a area dos baloes por cor lisa do cenario (sem borrado)
        m=cv2.imread(f'clean/{s.k}_M.png',0);m=cv2.erode(m,np.ones((er,er)),borderValue=255);m=cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_CUBIC);m=(m>127).astype(np.uint8)
        b=s.o.copy();A=np.zeros((s.h,s.w,3),np.float32);A[:]=s.b
        for p,c in zones:
            if p is None:A[:]=c
            else:
                if len(p)==4 and not hasattr(p[0],'__len__'):x0,y0,x1,y1=p;p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
                z=np.zeros((s.h,s.w),np.uint8);cv2.fillPoly(z,[np.int32([(x*s.w/10,y*s.h/10) for x,y in p])],255);A[z>0]=c
        g=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.3)[...,None];b=(b*(1-g)+A*g).astype(np.uint8);s.M=m;s.z=b
        s.c[s.e:]=b;s.c[:s.e]=zones[0][1] if zones[0][0] is None else b[40,40]
    def og2(s,p):
        # devolve o traco original do poligono, menos os baloes
        q=s.px(p);m=np.zeros(s.c.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(q)],1);m=m[s.e:][:s.h]*(1-cv2.dilate(s.M,np.ones((5,5))));g=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)[...,None];v=s.c[s.e:][:s.h];v[:]=(v*(1-g)+s.o[:s.h]*g).astype(np.uint8)
    def px(s,p):return np.float32([(x*s.w/10,y*s.h/10+s.e) for x,y in p])
    def col(s,x,y,o=0):
        X,Y=int(x*s.w/10),int(y*s.h/10);return tuple(np.median((s.o if o else s.b)[max(0,Y-9):Y+9,max(0,X-9):X+9].reshape(-1,3),0).tolist())
    def _f(s,P,c):cv2.fillPoly(s.c,[np.int32(np.round(P*16))],c,cv2.LINE_AA,4)
    def F(s,p,c,ln=0,sm=0):
        if len(p)==4 and not hasattr(p[0],'__len__'):x0,y0,x1,y1=p;p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        q=s.px(p);q=smooth(q) if sm else q;s._f(q,c)
        if ln:s.L(list(p)+[p[0]],ln,0 if not sm else 1,tp=0)
    def L(s,p,w=10,sm=1,c=K_,tp=1,wob=1.6):
        q=s.px(p);q=smooth(q) if sm and len(q)>2 else q;d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if d[-1]<2:return
        n=max(4,int(d[-1]/14));t=np.linspace(0,d[-1],n);X=np.interp(t,d,q[:,0]);Y=np.interp(t,d,q[:,1]);f,g=s.r.rand(2)*6
        T=np.gradient(np.c_[X,Y],axis=0);T/=np.hypot(*T.T)[:,None]+1e-6;N=np.c_[-T[:,1],T[:,0]]
        W=w/2*(1+.16*np.sin(t/63+f)+.1*np.sin(t/23+g));
        if tp:W=W*np.clip(np.minimum(t,d[-1]-t)/(w*3)+.35,0,1)
        C=np.c_[X,Y]+N*(wob*np.sin(t/90+g))[:,None];s._f(np.vstack([C+N*W[:,None],(C-N*W[:,None])[::-1]]),c)
        if not tp:
            for z in (C[0],C[-1]):cv2.circle(s.c,tuple(np.int32(np.round(z*16))),int(w/2*16),c,-1,cv2.LINE_AA,4)
    def key(s,r,to,refs,tol=40):
        x0,y0,x1,y1=r;X0,Y0=s.px([(x0,y0)])[0];X1,Y1=s.px([(x1,y1)])[0];v=s.c[max(0,int(Y0)):int(Y1),max(0,int(X0)):int(X1)];m=np.zeros(v.shape[:2],bool)
        for q in refs:m|=np.abs(v.astype(int)-np.int32(q)).max(2)<tol
        v[m]=to
    def og(s,p):
        q=s.px(p);m=np.zeros(s.c.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(q)],255);m=cv2.GaussianBlur(m,(0,0),1.2)[s.e:,:,None]/255.;v=s.c[s.e:];v[:]=(v*(1-m)+s.o[:v.shape[0],:v.shape[1]]*m).astype(np.uint8)
    def ogk(s,p,seeds,g=1.2,th=226,dil=5):
        # traz o traco original dentro do poligono, menos o branco dos baloes (sementes)
        q=s.px(p);m=np.zeros(s.c.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(q)],255);m=m[s.e:][:s.o.shape[0],:s.o.shape[1]]
        w=(s.o.min(2)>th).astype(np.uint8);n,l=cv2.connectedComponents(w,connectivity=4);b=np.zeros_like(w)
        for x,y in seeds:
            v=l[min(w.shape[0]-1,int(y*s.h/10)),min(w.shape[1]-1,int(x*s.w/10))]
            if v:b|=(l==v).astype(np.uint8)
            else:print(s.k,'semente fora',x,y)
        b=cv2.dilate(b,np.ones((dil,dil),np.uint8));m=cv2.GaussianBlur(m*(1-b),(0,0),g)[...,None]/255.;v=s.c[s.e:][:m.shape[0],:m.shape[1]];v[:]=(v*(1-m)+s.o[:m.shape[0],:m.shape[1]]*m).astype(np.uint8)
    def cp(s,src,r,dst,fl=0,drop=None,tol=45,S=1):
        b=cv2.imread(f'base/P{src}.png') if isinstance(src,str) else s.b;h,w=b.shape[:2];v=b[int(r[1]*h/10):int(r[3]*h/10),int(r[0]*w/10):int(r[2]*w/10)]
        if S!=1:v=cv2.resize(v,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC if S>1 else cv2.INTER_AREA)
        if fl:v=v[:,::-1]
        m=np.ones(v.shape[:2],np.float32)
        if drop is not None:m=(np.abs(v.astype(int)-np.int32(drop)).max(2)>tol).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1)
        X,Y=s.px([dst])[0].astype(int);H,W=s.c.shape[:2];a,b_,c,d=max(0,X),max(0,Y),min(W,X+v.shape[1]),min(H,Y+v.shape[0]);z=s.c[b_:d,a:c];m=m[b_-Y:d-Y,a-X:c-X,None];z[:]=(z*(1-m)+v[b_-Y:d-Y,a-X:c-X]*m).astype(np.uint8)
    # --- elementos
    def beam(s,y,c,dy=0,x0=-.3,x1=10.3,h=.42,dark=.30,hat=1):
        g=lambda x,o=0:y+dy*(x-5)/5+o;cc=mix(c,(40,20,20) if c[0]>90 else (20,40,130),dark+(.1 if c[0]<=90 else 0));s.F([(x0,-30),(x1,-30),(x1,g(x1)),(x0,g(x0))],cc);s.F([(x0,g(x0,-h)),(x1,g(x1,-h)),(x1,g(x1)),(x0,g(x0))],mix(c,(255,255,255),.18))
        s.L([(x0,g(x0)),(x1,g(x1))],15,0,tp=0);s.L([(x0,g(x0,-h)),(x1,g(x1,-h))],10,0,tp=0)
        if hat:
            x=x0+.2
            while x<x1:
                n=s.r.randint(4,9)
                for i in range(n):xx=x+i*.075;s.L([(xx,g(xx,.03)),(xx-.05,g(xx,.12+.2*s.r.rand()+.1*(i<n/2)))],6)
                x+=1.1+1.6*s.r.rand()
        for x in np.arange(x0+1.2,x1,2.6):s.L([(x,g(x,-h-.05)),(x+(x-5)*.25,g(x,-h-3.4))],8,0)
    def brick(s,x,y,z=1,f=1):
        r=s.r.rand;a=.34*z*(.8+.5*r());s.L([(x,y),(x+f*a,y-.03*z)],8);s.L([(x,y),(x+.02,y-.26*z*(.7+.6*r()))],7)
        for i in range(s.r.randint(2,5)):q=x+f*(.06+.07*i)*z;s.L([(q,y),(q-.03*z,y-.09*z-.09*z*r())],4.5)
    def bricks(s,r,n,z=1,avoid=()):
        x0,y0,x1,y1=r;P=[];k=0
        while len(P)<n and k<4000:
            k+=1;x=x0+(x1-x0)*s.r.rand();y=y0+(y1-y0)*s.r.rand()
            if all(abs(x-a)>.8*z or abs(y-b)>.62*z for a,b in P) and not any(a<x<c and b<y<d for a,b,c,d in avoid):P.append((x,y));s.brick(x,y,z,1 if s.r.rand()>.35 else -1)
    def blinds(s,x0,y0,x1,y1,step=.2,cord=None,c=WH):
        s.F((x0,y0,x1,y1),c)
        for y in np.arange(y0+step,y1-.02,step):s.L([(x0+.04*s.r.rand(),y),(x1-.04,y+.02*s.r.rand())],6.5,0,tp=0,wob=.8)
        for x in cord or []:s.L([(x,y0),(x+.02,y1)],9,0,tp=0)
    def hose(s,p,w=.8,c=(247,212,122),step=.16,rib=1):
        q=smooth(s.px(p),40);W=w*s.w/10;s.c[:]=s.c;pts=[tuple(map(int,a)) for a in np.round(q*16)]
        for ww,cc in((W+20,K_),(W,c)):cv2.polylines(s.c,[np.int32(np.round(q*16))],False,cc,int(ww),cv2.LINE_AA,4)
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=max(2,int(d[-1]/(step*s.w/10)))
        for u in np.linspace(0,d[-1],n)[1:-1]:
            i=min(np.searchsorted(d,u),len(q)-2);T=q[i+1]-q[max(0,i-1)];T/=np.hypot(*T)+1e-6;N=np.float32([-T[1],T[0]])
            if N[0]<0:N=-N
            a=[q[i]+N*W*.5*v+T*(W*.16*(1-v*v)) for v in np.linspace(-1,1,9)]
            if rib:cv2.polylines(s.c,[np.int32(np.round(np.array(a)*16))],False,K_,5,cv2.LINE_AA,4);cv2.polylines(s.c,[np.int32(np.round(np.array(a[6:])*16))],False,K_,13,cv2.LINE_AA,4)
    def web(s,x,y,dx,dy,R=1.5):
        A=np.linspace(0,np.pi/2,5);P=lambda a,r:(x+dx*r*np.cos(a),y+dy*r*np.sin(a))
        for a in A:s.L([(x,y),P(a,R*(1+.15*s.r.rand()))],4.5,0,wob=.5)
        for r in(.3,.55,.8):
            for a,b in zip(A,A[1:]):s.L([P(a,R*r),P((a+b)/2,R*r*.86),P(b,R*r)],4)
    def crack(s,p,w=6):s.L(p,w,0)
    def cloud(s,P,c=WH,sh=None,w=10,hat=1):
        Q=[(x*s.w/10,y*s.h/10+s.e,r*s.w/10) for x,y,r in P];I=lambda v:int(round(v*16))
        for x,y,r in Q:cv2.circle(s.c,(I(x),I(y)),I(r+w),K_,-1,cv2.LINE_AA,4)
        for x,y,r in Q:cv2.circle(s.c,(I(x),I(y)),I(r),sh or c,-1,cv2.LINE_AA,4)
        if sh:
            for x,y,r in Q:cv2.circle(s.c,(I(x-.16*r),I(y-.2*r)),I(r*.84),c,-1,cv2.LINE_AA,4)
        if hat:
            for x,y,r in Q:
                a0=s.r.rand()*.8+.1;t=np.linspace(a0,a0+1.3,12);R=r*.72;s.L([((x+R*np.cos(a))*10/s.w,(y+R*np.sin(a)-s.e)*10/s.h) for a in t],7)
                for a in np.linspace(a0+.2,a0+1.1,5):s.L([((x+R*np.cos(a))*10/s.w,(y+R*np.sin(a)-s.e)*10/s.h),((x+R*.8*np.cos(a+.1))*10/s.w,(y+R*.8*np.sin(a+.1)-s.e)*10/s.h)],5)
    def mass(s,P,c=WH,sh=None,w=10,sub=3,arcs=1.0,ink=K_):
        # massa de fumaca: contorno unico, bordas recortadas em ondas pequenas, sombra azul e tracos curtos
        r=s.r.rand;Q=[]
        for x,y,q in P:
            Q.append((x,y,q))
            for i in range(sub*3):
                a=r()*6.28;k=q*(.32+.26*r());d=q*(.72+.2*r());Q.append((x+d*np.cos(a),y+d*np.sin(a)*s.w/s.h,k))
        I=lambda v:int(round(v*16));C=[(x*s.w/10,y*s.h/10+s.e,q*s.w/10) for x,y,q in Q]
        for dw,cc,dx,dy in((w,ink,0,0),(0,sh or c,0,0),(-.16*s.w/10,c,-.1,-.13)):
            if cc is c and dw and not sh:continue
            for x,y,q in C:
                R=q+dw
                if R>3:cv2.circle(s.c,(I(x+dx*s.w/10),I(y+dy*s.w/10)),I(R),cc,-1,cv2.LINE_AA,4)
        for x,y,q in P:
            for i in range(int(.9*arcs+r())):
                a=r()*6.28;d=q*.55*r();cx,cy=x+d*np.cos(a),y+d*np.sin(a);a0=.1+.7*r();R=q*(.2+.2*r());t=np.linspace(a0,a0+1.5+.6*r(),12);s.L([(cx+R*np.cos(b),cy+R*np.sin(b)*s.w/s.h) for b in t],9)
                for b in np.linspace(a0+.4,a0+1.1,3):s.L([(cx+R*np.cos(b),cy+R*np.sin(b)*s.w/s.h),(cx+R*.62*np.cos(b+.12),cy+R*.62*np.sin(b+.12)*s.w/s.h)],5.5)
    def rivet(s,x,y,r=.07):
        X,Y=s.px([(x,y)])[0];R=r*s.w/10;cv2.ellipse(s.c,(int(X),int(Y)),(int(R),int(R)),0,20,250,K_,7,cv2.LINE_AA);cv2.ellipse(s.c,(int(X),int(Y)),(int(R*.9),int(R*.9)),0,20,160,K_,-1,cv2.LINE_AA)
    def vent(s,x,y,w,n=5,g=.16):
        for i in range(n):s.L([(x,y+i*g),(x+w,y+i*g)],9,0,tp=0,wob=.5)
    def dial(s,x,y,r,c):
        X,Y=map(int,s.px([(x,y)])[0]);R=int(r*s.w/10);cv2.circle(s.c,(X,Y),R+8,K_,-1,cv2.LINE_AA);cv2.circle(s.c,(X-4,Y-3),R,c,-1,cv2.LINE_AA);a=s.r.rand()*6;cv2.line(s.c,(X,Y),(int(X+R*.8*np.cos(a)),int(Y+R*.8*np.sin(a))),K_,7,cv2.LINE_AA)
    def box(s,r,c,lw=11,ins=.16):
        s.F(r,c,lw);x0,y0,x1,y1=r;i=ins
        if i:s.L([(x0+i,y1-i),(x0+i,y0+i),(x1-i,y0+i)],6,0)
    def resto(s):
        v=s.c[s.e:][:s.h];z=cv2.dilate(s.M,np.ones((91,91)));dk=(v.max(2)<95).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(dk,connectivity=8);q=0
        for i in range(1,n):
            x,y,w,h,a=st[i]
            if a>5200 or a<12 or w>170 or h>230 or x<16 or y<16 or x+w>s.w-16 or y+h>s.h-16:continue
            p=14;Y,X=slice(y-p,y+h+p),slice(x-p,x+w+p);c=(l[Y,X]==i).astype(np.uint8)
            if not (z[Y,X][:c.shape[0],:c.shape[1]]&c[:z[Y,X].shape[0]]).any():continue
            g=cv2.dilate(c,np.ones((25,25)))-cv2.dilate(c,np.ones((11,11)));r=v[Y,X][g>0].astype(int)
            if len(r)<30:continue
            m=np.median(r,0)
            if (np.abs(r-m).max(1)<26).mean()>.97:v[Y,X][cv2.dilate(c,np.ones((13,13)))>0]=m;q+=1
        if q:print(s.k,'restos',q)
    def save(s):
        if hasattr(s,'M'):
            import re as _r
            global _BO
            try:_BO
            except NameError:_BO=eval(_r.search(r'^BO=(.*)$',open('src/clean.py').read(),_r.M).group(1))
            f=s.w/cv2.imread(f'clean/{s.k}_M.png',0).shape[1];v=s.c[s.e:][:s.h]
            for bx,by,q in (_BO.get(s.k,[]) if s.k not in('193d','192d') else []):
                q=int((q+5)*f)+4;X,Y=int(bx*s.w/10),int(by*s.h/10);g=np.zeros(v.shape[:2],np.uint8);cv2.circle(g,(X,Y),q+9,1,-1);i=np.zeros_like(g);cv2.circle(i,(X,Y),q,1,-1);r=v[(g-i)>0].astype(int);m=np.median(r,0);u=(np.abs(r-m).max(1)<30).mean()
                a=cv2.GaussianBlur(i.astype(np.float32),(0,0),1.5)[...,None];v[:]=(v*(1-a)+(m if u>.7 else s.b[:s.h])*a).astype(np.uint8)
            s.resto()
        s.c[s.c.max(2)<30]=(8,7,7);m=22;cv2.imwrite(f'assets/E{s.k}.png',s.c[:s.e+m],[cv2.IMWRITE_PNG_COMPRESSION,1]);cv2.imwrite(f'assets/P{s.k}.png',s.c[s.e:],[cv2.IMWRITE_PNG_COMPRESSION,1])
