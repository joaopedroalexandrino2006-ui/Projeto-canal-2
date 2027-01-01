// motor de movimento: malha deformável, molas, câmera e borrão de movimento
const L=require('../src/lib.js');const {A,W,H,TAU,cl,k,lerp,createCanvas}=L;const S=Math.sin,C=Math.cos;
const ss=p=>{p=cl(p);return p*p*p*(p*(p*6-15)+10)};              // ease in-out suave (velocidade e aceleração zero nas pontas)
const out=p=>1-Math.pow(1-cl(p),4),inn=p=>Math.pow(cl(p),3);
// mola amortecida: 0->1, passa um pouco do alvo e assenta
const spring=(t,f=2.2,z=.55)=>{if(t<=0)return 0;const w=TAU*f,d=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*t)*(C(d*t)+z*w/d*S(d*t))};
// antecipação + ação + assentamento
const act=(t,t0,ant=.16,amt=.12,f=2.4,z=.6)=>{const u=t-t0;if(u<0)return 0;if(u<ant)return -amt*ss(u/ant);return -amt+(1+amt)*spring(u-ant,f,z)};
const keys=(t,ks)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0]){const[a,b]=ks[i-1],[c,d]=ks[i];return lerp(b,d,(ks[i][2]||ss)((t-a)/(c-a)))}return ks.at(-1)[1]};
// curva suave (Catmull-Rom) por pontos [t,x,y,escala,rot]
function path(t,p){const n=p.length;if(t<=p[0][0])return p[0].slice(1);if(t>=p[n-1][0])return p[n-1].slice(1);let i=1;while(t>=p[i][0])i++;const a=p[Math.max(0,i-2)],b=p[i-1],c=p[i],d=p[Math.min(n-1,i+1)],h=c[0]-b[0],u=(t-b[0])/h;
 return b.slice(1).map((_,j)=>{j++;const m0=a===b?(c[j]-b[j])/h:(c[j]-a[j])/(c[0]-a[0]),m1=d===c?(c[j]-b[j])/h:(d[j]-b[j])/(d[0]-b[0]);const u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*b[j]+(u3-2*u2+u)*h*m0+(-2*u3+3*u2)*c[j]+(u3-u2)*h*m1})}
const cache={};function scaled(n,s){const i=A[n];const q=Math.min(1,Math.pow(2,Math.ceil(Math.log2(Math.max(.05,s)*1.0)*2)/2));if(q>=1)return[i,1];const key=n+q;if(!cache[key]){const c=createCanvas(Math.ceil(i.width*q),Math.ceil(i.height*q)),x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(i,0,0,c.width,c.height);cache[key]=c}return[cache[key],q]}
// juntas: {x,y,a,dir:[dx,dy],r} em fração da imagem; peso cresce ao longo de dir a partir da junta, com largura r
function bend(js,w,h){return(x,y)=>{for(const j of js){if(j.fn){[x,y]=j.fn(x,y,w,h);continue}const jx=j.x*w,jy=j.y*h;let wt;if(j.rad){const d=Math.hypot((x-j.cx*w),(y-j.cy*h))/(j.rad*h);wt=1-ss((d-.7)/.6)}else{const l=Math.hypot(...j.dir),d=((x-jx)*j.dir[0]+(y-jy)*j.dir[1])/l/h;wt=ss((d+j.r)/(2*j.r))}if(j.lim){const d=((x-j.lim[0]*w)*j.lim[2]+(y-j.lim[1]*h)*j.lim[3])/h;wt*=ss(d/.08+.5)}if(wt<=0)continue;const a=j.a*wt,c=C(a),s=S(a),X=x-jx,Y=y-jy;x=jx+X*c-Y*s+(j.tx||0)*wt*h;y=jy+X*s+Y*c+(j.ty||0)*wt*h}return[x,y]}}
// desenha sprite: x,y = posição do pivô (ax,ay)
function put(c,n,x,y,o={}){const i=A[n];if(!i)throw Error('sem '+n);const s=o.w?o.w/i.width:(o.h||600)/i.height,ax=(o.ax??.5)*i.width,ay=(o.ay??.5)*i.height;const src=o.sil?L.tint(n,o.sil,'sil'):null;const[im,q]=src?[src,1]:scaled(n,s*1.15);
 c.save();c.translate(x,y);if(o.r)c.rotate(o.r);if(o.skx)c.transform(1,0,o.skx,1,0,0);c.scale(s*(o.fl?-1:1)*(o.sx||1),s*(o.sy||1));c.translate(-ax,-ay);if(o.a!=null)c.globalAlpha*=cl(o.a);
 if(!o.js){c.scale(1/q,1/q);c.drawImage(im,0,0);c.restore();return}
 const f=bend(o.js,i.width,i.height),nx=o.nx||12,ny=o.ny||16,V=[];for(let b=0;b<=ny;b++)for(let a=0;a<=nx;a++){const X=a*i.width/nx,Y=b*i.height/ny;V.push([X,Y,...f(X,Y)])}
 const e=1.2/s;const tri=(p,q_,r)=>{const[x0,y0,u0,v0]=p,[x1,y1,u1,v1]=q_,[x2,y2,u2,v2]=r;const D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);const a=((u1-u0)*(y2-y0)-(u2-u0)*(y1-y0))/D,cc=((u2-u0)*(x1-x0)-(u1-u0)*(x2-x0))/D,b=((v1-v0)*(y2-y0)-(v2-v0)*(y1-y0))/D,d=((v2-v0)*(x1-x0)-(v1-v0)*(x2-x0))/D;
  const mx=(u0+u1+u2)/3,my=(v0+v1+v2)/3;const g=(u,v)=>{const l=Math.hypot(u-mx,v-my)||1;return[u+(u-mx)/l*e,v+(v-my)/l*e]};c.save();c.beginPath();c.moveTo(...g(u0,v0));c.lineTo(...g(u1,v1));c.lineTo(...g(u2,v2));c.closePath();c.clip();c.transform(a,b,cc,d,u0-a*x0-cc*y0,v0-b*x0-d*y0);const bx=Math.min(x0,x1,x2)-3/s,by=Math.min(y0,y1,y2)-3/s,bw=i.width/nx+6/s,bh=i.height/ny+6/s;const X0=Math.max(0,bx),Y0=Math.max(0,by),X1=Math.min(i.width,bx+bw),Y1=Math.min(i.height,by+bh);c.drawImage(im,X0*q,Y0*q,(X1-X0)*q,(Y1-Y0)*q,X0,Y0,X1-X0,Y1-Y0);c.restore()};
 for(let b=0;b<ny;b++)for(let a=0;a<nx;a++){const p=b*(nx+1)+a;tri(V[p],V[p+1],V[p+nx+1]);tri(V[p+1],V[p+nx+2],V[p+nx+1])}c.restore()}
// ponto da imagem deformada em coordenadas de tela
function pt(n,x,y,o,u,v){const i=A[n],s=o.w?o.w/i.width:(o.h||600)/i.height;let p=[u*i.width,v*i.height];if(o.js)p=bend(o.js,i.width,i.height)(...p);const X=(p[0]-(o.ax??.5)*i.width)*s*(o.fl?-1:1)*(o.sx||1),Y=(p[1]-(o.ay??.5)*i.height)*s*(o.sy||1),a=o.r||0;return[x+X*C(a)-Y*S(a),y+X*S(a)+Y*C(a)]}
const cam=(c,x,y,z,r,f)=>{c.save();c.translate(540,960);if(r)c.rotate(r);c.scale(z,z);c.translate(-x,-y);f();c.restore()};
module.exports={L,ss,out,inn,spring,act,keys,path,put,pt,cam,bend};
