WEB39=[(270,322),(318,285),(372,245),(425,200),(440,215),(488,285),(470,292),(445,316),(415,311),(385,318),(350,316),(310,322)]
group('gr39e','39e',['re39e','sp39e'],add=[[(6.2,7.4),(8.6,7.4),(9.3,9.2),(9.6,9.75),(8.8,9.75),(8.2,8.6),(7.3,8.3),(6.2,8.3)],[(7,6),(8.9,6),(8.9,7.8),(7,7.8)],[(.05,7.75),(1,7.1),(2.6,8.0),(2.2,8.3),(.05,9.3)]],sub=[[(0,5.6),(1.3,5.6),(1.3,6.9),(.7,7.25),(0,7.65)]])
group('gr45d','45d',['cp45d','sp45d','bl45d'],close=61)
group('gr45f','45f',['co45f','bl45f'],add=[[(.05,6.5),(1.7,6.2),(3.7,6.6),(4.5,7),(4.95,7.5),(5.5,7.6),(5.2,8.0),(4.95,8.3),(4.4,8.4),(4.35,8.7),(4.5,9.0),(4.3,9.25),(4.15,9.2),(4.15,9.93),(.05,9.93)],[(9.45,6.55),(9.95,6.5),(9.95,8.1),(9.6,7.9),(9.0,7.2),(8.9,6.8),(9.3,6.95)]],close=9)
group('to39g','39g',['to39g'],add=[[(6.3,7.5),(7.4,7.45),(7.6,8.5),(7.4,8.9),(6.5,8.6)]],close=0,hole=0)
group('ch44b','44b',['ch44b'],add=[[(7.35,7.9),(7.75,7.4),(8.05,7.35),(8.1,7.75),(7.95,8.35),(7.8,8.0)]],close=9,hole=0)
q=S['sp42e'];h,w=q.shape[:2];s0=q.copy();q=pad(q,'sp42e',r=150,b=10)
S['sp42e']=patch(q,s0,[(.36,.86),(.29,.82),(.42,.82),(.43,1),(.12,1),(.20,.95)],(.952*w,.895*h),-6,.76,1)
s0=rd('sp39i');h,w=s0.shape[:2];q=pad(s0,'sp39i',l=360,b=20)
S['sp39i']=patch(q,s0,[(.43,.67),(.41,.62),(.55,.62),(.51,.74),(.30,.9),(.27,1),(.16,1),(.05,.86),(.2,.82),(.30,.72)],(360+.035*w,.605*h),47,1)
s0=rd('sp42a');h,w=s0.shape[:2];q=pad(s0,'sp42a',l=220,b=160)
S['sp42a']=patch(q,s0,[(.69,.72),(.652,.66),(.735,.66),(.738,.78),(.82,.82),(.80,.91),(.655,.91)],(220+.035*w,.89*h),62,1)
g=cv2.imread('assets/gr39e.png',-1);gh,gw=g.shape[:2];z=(slice(int(.14*gh),int(.30*gh)),slice(int(.755*gw),int(.81*gw)));r=g[z];r[(r[...,:3].min(2)>120)]=[150,28,0,255];g[z]=r;cv2.imwrite('assets/gr39e.png',g) # rabicho de balao sobre a manga
# corrida (39i): teia da axila inteira, joelho sem quina e mao de tras (punho do quadro 38h)
i=S['sp39i'];H_,W_=i.shape[:2];r39=raw('39i')
def mix(i,m,src,s=1.6):
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None].clip(0,1);b=i[...,3:]/255.;o=i.astype(np.float32);ab=a*(1-b);al=b+ab;o[...,:3]=(o[...,:3]*b+src*ab)/np.maximum(al,1e-3);o[...,3:]=al*255;return o.clip(0,255).astype(np.uint8)
rr=np.zeros((H_,W_,3),np.float32);ox,oy=132-360,727;sx=max(0,-ox);sub=r39[oy:oy+H_,0:W_-sx];rr[:sub.shape[0],sx:sx+sub.shape[1]]=sub
bl=(rr[...,0]>200)&(rr[...,2]<190)&(rr[...,1]>150);rr[bl]=(252,252,252)
h9,w9=r39.shape[:2];cx=lambda X,Y:(X/640*w9-ox,(.45+.55*Y/618)*h9-oy)
wm=np.zeros((H_,W_),np.uint8);cv2.fillPoly(wm,[np.array([cx(*p) for p in WEB39],np.int32)],1);
li=(rr.min(2)>110).astype(np.uint8);N9,L9=cv2.connectedComponents(li,connectivity=4)
for p in[(412,334),(470,312),(440,325),(360,332),(385,332),(330,334)]:
    X,Y=map(int,cx(*p));l=L9[Y,X]
    if l:wm[L9==l]=0
wm=cv2.morphologyEx(wm,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));i=mix(i,wm,rr)
z=i[int(.33*H_):int(.5*H_),int(.55*W_):int(.75*W_)];b9=(z[...,0]>190)&(z[...,1]>140)&(z[...,2]<200);z[b9,:3]=252
kn=np.zeros((H_,W_),np.float32);cv2.fillPoly(kn,[np.array([((.30+.20*X/640)*W_,(.45+.25*Y/560)*H_) for X,Y in[(205,396),(260,422),(320,444),(372,452),(300,520),(205,520)]],np.int32)],1);i[...,3]=(i[...,3]*(1-cv2.GaussianBlur(kn,(0,0),1.5))).astype(np.uint8)
s1=rd('sp38h');hh,hw=s1.shape[:2];th=.046*hh
S['sp39i']=patch(i,s1,[(.125,.558),(0,.5),(.118,.5),(.135,.63),(0,.63)],(376,164),-22,42/th,0)
# close (39f): segunda lente e contorno do rosto, que sumiam junto com o balao
u=lambda X,Y:((.30+.24*X/438)*10,(.44+.22*Y/640)*10)
group('fc39','39f',['fc39'],add=[[u(*p) for p in[(200,-90),(285,-75),(306,-30),(316,20),(320,90),(319,180),(312,245),(296,312),(276,378),(262,398),(247,450),(205,560),(120,560),(120,200)]]],sub=[[u(*p) for p in[(277,378),(262,398),(249,450),(300,470),(420,470),(420,380)]]],close=0,hole=0)

f=cv2.imread('assets/fc39.png',-1);fh,fw=f.shape[:2];y0,y1,x0=int(.10*fh),int(.45*fh),int(.62*fw);z=f[y0:y1,x0:];d=cv2.distanceTransform((z[...,3]>20).astype(np.uint8),cv2.DIST_L2,5);q9=(d<9)&((z[...,:3].min(2)>60)|(z[...,1]>90));z[q9,:3]=(12,10,12);cv2.imwrite('assets/fc39.png',f)
