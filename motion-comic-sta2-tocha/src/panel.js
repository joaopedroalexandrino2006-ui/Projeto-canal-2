const L=require('./lib.js');const {A,W,H,cl,lerp,S,tint,createCanvas,rnd,TAU}=L;const M=JSON.parse(require('fs').readFileSync(L.R+'/meta.json'));
const CROP={'23c':[0,2.95,10,10],'23e':[0,1.5,10,10],'24a':[0,0.4,10,10],'24b':[0,0.4,10,10],'25b':[0,0.9,10,10],'25f':[0,0.5,10,10],'25g':[0,0.8,10,10],'26d':[0,1.55,10,10],'27a':[0,0.6,10,10],'27b':[0,1.2,10,10],'28c':[0,0.3,10,10],'29b':[0,1.9,10,10],'29f':[0,1.5,10,10],'30e':[0,0.3,10,10],'31b':[0,1.9,10,10],'31c':[0,2.3,10,10],'34e':[0,1.6,10,10],'35b':[0,0.8,10,10],'35d':[0,1,6.95,10],'26e':[0,0,6.05,9.4]};
// quadro da HQ em 2.5D. o:{x,y,z,r,sx,sy} foco em unidades 0..10 do quadro; layers: sprites do mesmo quadro
function view(pn,o){const [,pw,ph0]=M['P'+pn];let ph=ph0;const c=CROP[pn]||[0,0,10,10],i=28;const X0=c[0]*pw/10+i,Y0=c[1]*ph/10+i,X1=c[2]*pw/10-i,Y1=c[3]*ph/10-i;
 const base=Math.max(W/(X1-X0),H/(Y1-Y0)),s=base*Math.max(1,(o.z||1)*(o.r?1+Math.abs(o.r)*1.5:1));const hw=W/2/s*(1+Math.abs(o.r||0)*1.5),hh=H/2/s*(1+Math.abs(o.r||0)*.55);
 let fx=(o.x??5)*pw/10,fy=(o.y??5)*ph/10;fx=X1-X0>2*hw?cl(fx,X0+hw,X1-hw):(X0+X1)/2;fy=Y1-Y0>2*hh?cl(fy,Y0+hh,Y1-hh):(Y0+Y1)/2;return{pw,ph,s,fx,fy,pn}}
const scr=(v,x,y,d=1)=>[540+(x*v.pw/10-v.fx)*v.s*d,960+(y*v.ph/10-v.fy)*v.s*d];
function layer(c,v,q){if(q.f){q.f(c,(x,y,d)=>scr(v,x,y,d),v);return}const m=M[q.n];if(!m)throw Error('sem '+q.n);const [,ox,oy]=m;let i=A[q.n];const d=q.d??1.05,s=v.s*d*(q.s||1);
 const px=q.px!=null?q.px*v.pw/10:ox+i.width/2,py=q.py!=null?q.py*v.ph/10:oy+i.height;
 const [sx,sy]=scr(v,px*10/v.pw+(q.dx||0),py*10/v.ph+(q.dy||0),d);
 if(q.sil)i=tint(q.n,q.sil,'sil');else if(q.fx)i=tint(q.n,q.blur||'',q.fx);else if(q.mul)i=tint(q.n,q.mul,'mul');
 const go=(im,x,y)=>{c.save();c.translate(x,y);if(q.r)c.rotate(q.r);if(q.sk)c.transform(1,0,q.sk,1,0,0);c.scale(s*(q.fl?-1:1)*(q.sx||1),s*(q.sy||1));if(q.a!=null)c.globalAlpha*=cl(q.a);c.drawImage(im,ox-px,oy-py);c.restore()};
 if(q.out){const o=tint(q.n,q.oc||'#fff','sil');for(let k=0;k<14;k++)go(o,sx+q.out*Math.cos(k*TAU/14),sy+q.out*S(k*TAU/14))}
 if(q.sh)go(tint(q.n,`rgba(0,0,0,${q.sa||.3})`,'sil'),sx+q.sh,sy+q.sh*.6);
 if(q.gh)for(let k=3;k>0;k--){c.save();c.globalAlpha*=.16*(4-k)/1.5;go(i,sx-q.gh[0]*k,sy-q.gh[1]*k);c.restore()}
 go(i,sx,sy)}
function P(c,pn,o,layers=[]){const v=view(pn,o);c.save();if(o.shk){c.translate(o.shk[0],o.shk[1])}if(o.r){c.translate(540,960);c.rotate(o.r);c.translate(-540,-960)}
 const s=v.s*(o.pz||1);let im=A['P'+pn];if(o.fx)im=tint('P'+pn,o.blur||'',o.fx);c.imageSmoothingQuality='high';c.save();c.translate(540,960);if(o.shk)c.scale(1.03,1.03);c.scale(s,s);c.drawImage(im,-v.fx,-v.fy);c.restore();
 if(o.dark){c.fillStyle=o.dark;c.fillRect(-300,-300,W+600,H+600)}
 for(const q of layers)if(q)layer(c,v,q);c.restore();return v}
function grade(c,col,mode='multiply',a=1){c.save();c.setTransform(...c.__m||[1,0,0,1,0,0]);c.restore();c.save();c.globalAlpha*=a;c.globalCompositeOperation=mode;c.fillStyle=col;c.fillRect(0,0,W,H);c.restore()}
let vg={};function vig(c,a=.55,col='0,0,0',x=540,y=960,r0=420,r1=1250){const g=c.createRadialGradient(x,y,r0,x,y,r1);g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(1,`rgba(${col},${a})`);c.fillStyle=g;c.fillRect(0,0,W,H)}
function glow(c,x,y,r,col='255,240,120',a=.8){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.4,`rgba(${col},${a*.45})`);g.addColorStop(1,`rgba(${col},0)`);c.save();c.globalCompositeOperation='screen';c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
function bolt(c,x0,y0,x1,y1,seed,w=9){const n=9,p=[];for(let i=0;i<=n;i++){const k=i/n,j=i&&i<n?90:0;p.push([lerp(x0,x1,k)+(rnd(seed+i*3)-.5)*j,lerp(y0,y1,k)+(rnd(seed+i*7)-.5)*j])}for(const [lw,col] of[[w*3,'rgba(255,240,60,.45)'],[w*1.4,'#fff36b'],[w*.6,'#fff']]){c.beginPath();p.forEach(q=>c.lineTo(...q));c.lineWidth=lw;c.strokeStyle=col;c.lineJoin='round';c.lineCap='round';c.stroke()}}
// teia que cobre a tela a partir de um ponto
function web(c,x,y,p,o={}){if(p<=0)return;const n=o.n||13,R=(o.R||1700)*p;c.save();c.lineCap='round';for(const [lw,col] of[[o.w?o.w*2:20,'#0b0b0f'],[o.w||10,'#fff']]){c.strokeStyle=col;c.lineWidth=lw;for(let i=0;i<n;i++){const a=i*TAU/n+.2*rnd(i);c.beginPath();c.moveTo(x,y);c.lineTo(x+R*Math.cos(a),y+R*S(a));c.stroke()}for(let k=1;k<=(o.k||7);k++){const r=R*k/(o.k||7)*(.9);c.beginPath();for(let i=0;i<=n;i++){const a=(i%n)*TAU/n+.2*rnd(i%n),b=((i+1)%n)*TAU/n+.2*rnd((i+1)%n)+(i%n==n-1?TAU:0);const q=[x+r*Math.cos(a),y+r*S(a)],m=(a+b)/2;if(!i)c.moveTo(...q);const e=[x+r*Math.cos(b),y+r*S(b)];c.quadraticCurveTo(x+r*.8*Math.cos(m),y+r*.8*S(m),...e)}c.stroke()}}c.restore()}
function strand(c,x0,y0,x1,y1,w=12,wob=0,t=0){const mx=(x0+x1)/2+wob*S(t*40),my=(y0+y1)/2+wob*Math.cos(t*33);for(const [lw,col] of[[w*2,'#0b0b0f'],[w,'#fff']]){c.strokeStyle=col;c.lineWidth=lw;c.lineCap='round';c.beginPath();c.moveTo(x0,y0);c.quadraticCurveTo(mx,my,x1,y1);c.stroke()}}
function circ(c,x,y,rx,ry,p,col='#ff1e1e',w=16){if(p<=0)return;for(const [lw,cc] of[[w+12,'#0b0b0f'],[w,col]]){c.beginPath();const n=60;for(let i=0;i<=n*p;i++){const a=-1.9+i/n*TAU*1.12,k=1+.05*S(a*2+1)+i/n*.05;c.lineTo(x+rx*k*Math.cos(a),y+ry*k*S(a))}c.lineWidth=lw;c.strokeStyle=cc;c.lineCap='round';c.stroke()}}
function dust(c,t,n=40,col='rgba(255,255,255,.5)'){c.fillStyle=col;for(let i=0;i<n;i++){const x=(rnd(i)*W+t*30*(rnd(i*3)-.5)*3+W*2)%W,y=(rnd(i*7)*H-t*50*rnd(i*5)+H*4)%H,r=1.5+4*rnd(i*9);c.globalAlpha=.25+.5*Math.abs(S(t*1.5+i));c.beginPath();c.arc(x,y,r,0,TAU);c.fill()}c.globalAlpha=1}
function vhs(c,t,src){// linhas e deslocamento de rebobinar
 for(let i=0;i<9;i++){const y=(rnd(i+Math.floor(t*24))*H)|0,h=18+90*rnd(i*3+Math.floor(t*24)),dx=(rnd(i*5+Math.floor(t*24))-.5)*170;c.drawImage(c.canvas,0,y,W,h,dx,y,W,h)}
 const yy=((1-(t*1.9)%1))*H;c.fillStyle='rgba(255,255,255,.16)';c.fillRect(0,yy,W,120);c.fillStyle='rgba(255,255,255,.5)';for(let i=0;i<60;i++){c.fillRect(rnd(i+Math.floor(t*30))*W,yy+rnd(i*2)*120,20+60*rnd(i*4),4)}
 c.fillStyle='rgba(0,0,0,.17)';for(let y=0;y<H;y+=8)c.fillRect(0,y,W,3)}
function btn(c,s,x,y,w,h,col,sc=1,fc='#fff',sz=74){c.save();c.translate(x,y);c.scale(sc,sc);c.beginPath();c.roundRect(-w/2+10,-h/2+12,w,h,h*.28);c.fillStyle='#0b0b0f';c.fill();c.beginPath();c.roundRect(-w/2,-h/2,w,h,h*.28);c.fillStyle=col;c.fill();c.lineWidth=10;c.strokeStyle='#0b0b0f';c.stroke();c.font=`${sz}px Bangers`;c.textAlign='center';c.textBaseline='middle';c.fillStyle=fc;c.fillText(s,0,6);c.restore()}
module.exports={M,view,scr,layer,P,grade,vig,glow,bolt,web,strand,circ,dust,vhs,btn};
