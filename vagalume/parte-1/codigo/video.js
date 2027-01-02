let T=0,EY=1,LAMP=.15;const sn=f=>Math.sin(T*f),ez=(a,b,t=T)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t)};
let c; let seed=7; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647}; const R=(a,b)=>a+rnd()*(b-a);
const INK='#07060f';
const SUIT={b:'#14806a',s:'#07382f',h:'#6ff0c4'}, AMB={b:'#f7a61c',s:'#a8480c',h:'#fff0a0'}, SKIN={b:'#b97348',s:'#6b3424',h:'#f3b98a'};
const PALE={b:'#e0a078',s:'#934c40',h:'#ffd9b5'}, JAC={b:'#7a2230',s:'#330b1a',h:'#ff6a5a'}, COAT={b:'#3f7fd0',s:'#1b2f73',h:'#a9dcff'}, DARK={b:'#2b2a3d',s:'#100f1c',h:'#8b88b8'};
function cr(p,t){const n=p.length-1;let i=Math.min(n-1,Math.floor(t*n)),u=t*n-i;const a=p[Math.max(0,i-1)],b=p[i],d=p[i+1],e=p[Math.min(n,i+2)];
 return b.map((_,k)=>.5*(2*b[k]+(d[k]-a[k])*u+(2*a[k]-5*b[k]+4*d[k]-e[k])*u*u+(3*b[k]-a[k]-3*d[k]+e[k])*u*u*u))}
function poly(p,f,st,w){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();if(f){c.fillStyle=f;c.fill()}if(st){c.strokeStyle=st;c.lineWidth=w||5;c.lineJoin='round';c.stroke()}}
function P(d,f,st,w){const p=new Path2D(d);if(f){c.fillStyle=f;c.fill(p)}if(st){c.strokeStyle=st;c.lineWidth=w||5;c.lineJoin=c.lineCap='round';c.stroke(p)}return p}
function clip(d,fn){c.save();c.clip(typeof d=='string'?new Path2D(d):d);fn();c.restore()}
// shaded limb. pts [x,y,r]; side: +1/-1 which side is in shadow
function tube(pts,C,o={}){const side=o.side||1,N=36,w=o.w||5,S=[];
 for(let i=0;i<=N;i++){const t=i/N,a=cr(pts,t),b=cr(pts,Math.min(1,t+.01)),z=cr(pts,Math.max(0,t-.01));let dx=b[0]-z[0],dy=b[1]-z[1],l=Math.hypot(dx,dy)||1;S.push({x:a[0],y:a[1],r:a[2],nx:-dy/l,ny:dx/l})}
 const e=(s,f)=>[s.x+s.nx*s.r*f,s.y+s.ny*s.r*f];
 const cap=(s,d,f=0)=>{const r=[],a0=Math.atan2(s.ny,s.nx)+f;for(let i=1;i<10;i++){const a=a0+d*Math.PI*i/10;r.push([s.x+Math.cos(a)*s.r,s.y+Math.sin(a)*s.r])}return r};
 const out=[...S.map(s=>e(s,1)),...cap(S[N],-1),...S.slice().reverse().map(s=>e(s,-1)),...cap(S[0],-1,Math.PI)];
 poly(out,C.b,INK,w*2);poly(out,C.b);
 c.save();c.beginPath();out.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.clip();
 const k=o.k??.15;
 poly([...S.map((s,i)=>e(s,side*(k+.18*Math.sin(i/N*Math.PI*2.2)))),...S.slice().reverse().map(s=>e(s,side*1.5))],C.s);
 if(!o.nohatch){c.fillStyle=C.s;for(let i=3;i<N-2;i+=2){const a=e(S[i],side*(k+.1)),b=e(S[i+1],side*(k+.1)),t=e(S[i+2>N?N:i+2],side*(k-.38-.12*(i%3)));poly([a,b,t],C.s)}}
 const g=S.slice(3,N-2);poly([...g.map((s,i)=>e(s,-side*.9)),...g.slice().reverse().map((s,i)=>e(s,-side*(.9-.25*Math.sin(i/g.length*Math.PI))))],o.rim||C.h);
 c.restore();return S}
function glow(x,y,r,col,a=1){c.save();c.globalCompositeOperation='lighter';c.globalAlpha=a;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
function grad(w,h,st){const g=c.createLinearGradient(0,0,0,h);st.forEach(([t,k])=>g.addColorStop(t,k));c.fillStyle=g;c.fillRect(0,0,w,h)}
function halftone(w,h,fn,col,s=9){c.fillStyle=col;let r=0;for(let y=0;y<h;y+=s*.86,r++)for(let x=(r%2)*s/2;x<w;x+=s){const q=fn(x/w,y/h);if(q>.05){c.beginPath();c.arc(x,y,q*s*.55,0,7);c.fill()}}}
function at(x,y,s,rot,fn,fl=1){c.save();c.translate(x,y);c.rotate(rot);c.scale(s*fl,s);fn();c.restore()}
// ---------- 3D city
function city(W,H,cam,o={}){const cp=Math.cos(cam.p),sp=Math.sin(cam.p),cy=Math.cos(cam.y||0),sy=Math.sin(cam.y||0),F=cam.f;
 const V=(x,y,z)=>{x-=cam.x;y-=cam.h;z-=cam.z||0;const X=x*cy-z*sy,Z=x*sy+z*cy;return[X,y*cp+Z*sp,Z*cp-y*sp]};
 const pr=v=>[W*(cam.cx??.5)+v[0]*F/v[2],H*(cam.cy??.5)-v[1]*F/v[2]];
 const face=(q,f,st,w)=>{let v=q.map(a=>V(...a)),r=[];for(let i=0;i<v.length;i++){const a=v[i],b=v[(i+1)%v.length];if(a[2]>1)r.push(a);if((a[2]>1)!=(b[2]>1)){const t=(1-a[2])/(b[2]-a[2]);r.push(a.map((k,j)=>k+(b[j]-k)*t))}}if(r.length>2)poly(r.map(pr),f,st,w)};
 const fog=(col,z)=>{const t=Math.min(.85,Math.max(0,(z-60)/900));const a=col.match(/\w\w/g).map(h=>parseInt(h,16)),b=(o.fog||'#d8557a').match(/\w\w/g).map(h=>parseInt(h,16));return`rgb(${a.map((k,i)=>Math.round(k+(b[i]-k)*t))})`};
 const G=-2;face([[-900,0,-200],[900,0,-200],[900,0,1400],[-900,0,1400]],'#2a1f45');
 face([[-14,0,-200],[14,0,-200],[14,0,1400],[-14,0,1400]],'#4a3566',INK,2);
 for(let z=-40;z<1000;z+=100)face([[-900,.1,z+70],[900,.1,z+70],[900,.1,z+86],[-900,.1,z+86]],fog('#4a3566',z));
 for(let z=-40;z<700;z+=12)face([[-.5,.2,z],[.5,.2,z],[.5,.2,z+6],[-.5,.2,z+6]],'#ffd070');
 const B=[];for(let z=-130;z<1100;z+=100)for(const sd of[-1,1])for(let k=0;k<5;k++)for(let j=0;j<2;j++){const gap=(o.alley&&sd==o.alley.s&&z==o.alley.z&&k==0)?7:1.5;
   const x0=20+k*62,w=R(48,56),z0=z+(j?36+gap:0),d=35-gap;let h=(o.hmin||45)+rnd()*(o.hvar||100)*(k?1.25:1);if(o.alley&&sd==o.alley.s&&z==o.alley.z&&k<2)h=j?34:9;B.push({x0:sd>0?x0:-x0-w,x1:sd>0?x0+w:-x0,z0,z1:z0+d-(j?4:0),h,col:['#3b2a6b','#54306f','#27356f','#6b3160','#2b4a78'][Math.floor(rnd()*5)],lit:rnd()})}
 B.sort((a,b)=>Math.hypot((b.x0+b.x1)/2-cam.x,(b.z0+b.z1)/2-(cam.z||0))-Math.hypot((a.x0+a.x1)/2-cam.x,(a.z0+a.z1)/2-(cam.z||0)));
 const cars=()=>{for(let z=620;z>-60;z-=15)for(const l of[-10,-4,4,10]){if(rnd()<.35)continue;const q=z+R(-3,3),k=['#f7b71c','#f7b71c','#e0483f','#dfe6f5','#3f9ad0'][Math.floor(rnd()*5)];const b=(x0,x1,y0,y1,a,d,k)=>{face([[x0,y0,a],[x1,y0,a],[x1,y1,a],[x0,y1,a]],k,INK,1.5);face([[x0,y1,a],[x1,y1,a],[x1,y1,d],[x0,y1,d]],k,INK,1.5)};
   b(l-1.4,l+1.4,.3,1.6,q,q+6,k);b(l-1.1,l+1.1,1.6,2.6,q+1.6,q+4.4,'#1c1838');
   const v=V(l,1.2,l<0?q-.4:q);if(v[2]>5){const s=pr(v);glow(s[0],s[1],Math.min(60,F*5/v[2]),l<0?'#ffe9a8':'#ff3b30',.8)}}};
 if(!o.nocars)cars();
 if(o.ground)o.ground(V,pr,face,F);
 for(const b of B){const z=b.z0-(cam.z||0);if(b.z1<(cam.z||0)-60&&cam.p<.7)continue;if(o.skip&&o.skip(b))continue;const{x0,x1,z0,z1,h}=b;const lw=Math.max(1,Math.min(4,350/Math.max(60,z)));
  const wall=(A,B2,shade,lit)=>{face([[A[0],0,A[1]],[B2[0],0,B2[1]],[B2[0],h,B2[1]],[A[0],h,A[1]]],fog(shade,z),INK,lw);
   const L=Math.hypot(B2[0]-A[0],B2[1]-A[1]),far=z>420,n=Math.floor(L/(far?8:5)),m=Math.floor(h/(far?9:6));for(let i=0;i<n;i++)for(let j=0;j<m;j++){const on=rnd()<lit;const t0=(i+.22)/n,t1=(i+.78)/n,y0=(j+.25)*h/m,y1=(j+.8)*h/m;const X=t=>A[0]+(B2[0]-A[0])*t,Z=t=>A[1]+(B2[1]-A[1])*t;
    face([[X(t0),y0,Z(t0)],[X(t1),y0,Z(t1)],[X(t1),y1,Z(t1)],[X(t0),y1,Z(t0)]],on?(rnd()<.75?'#ffcf5e':'#ffe9b0'):fog('#140f33',z*.8))}};
  const dk={'#3b2a6b':'#1e1745','#54306f':'#2b1847','#27356f':'#141c48','#6b3160':'#3a183f','#2b4a78':'#16294e'}[b.col];
  if(cam.x>x1)wall([x1,z1],[x1,z0],b.col,.34);if(cam.x<x0)wall([x0,z0],[x0,z1],dk,.3);if((cam.z||0)<z0)wall([x0,z0],[x1,z0],cam.x>x1?dk:b.col,.25);
  if(cam.h>h){face([[x0,h,z0],[x1,h,z0],[x1,h,z1],[x0,h,z1]],fog('#8a4a86',z),INK,lw);const a=x0+(x1-x0)*.3,d=z0+(z1-z0)*.35;
   face([[a,h,d],[a+12,h,d],[a+12,h+5,d],[a,h+5,d]],fog('#2b1d55',z),INK,lw);face([[a,h+5,d],[a+12,h+5,d],[a+12,h+5,d+9],[a,h+5,d+9]],fog('#c2648c',z),INK,lw)}}
 return{V,pr,face}}
// ---------- hero head: turn -1..1, units ~100
function head(o={}){const t=(o.turn||0)*30,cl=o.close;
 for(const s of[-1,1]){tube([[s*26+t*.7,-82,9],[s*52+t*.3,-140,7],[s*100-t*.4,-178,5],[s*142-t,-176,8]],AMB,{side:s,w:3,nohatch:1});glow(s*142-t,-176,34,'#ffb020',.55)}
 const H='M0,-118 C58,-118 98,-74 96,-14 C95,26 82,54 64,84 C48,108 24,124 0,124 C-24,124 -48,108 -64,84 C-82,54 -95,26 -96,-14 C-98,-74 -58,-118 0,-118Z';
 P(H,SUIT.b,INK,11);
 clip(H,()=>{ // skin jaw
  P(`M${-60+t},36 L${-20+t},30 L${t},44 L${20+t},30 L${60+t},36 L${52+t*.8},90 L0,150 L${-52+t*.8},90Z`,SKIN.b,INK,4);
  P(`M${60+t},36 L${30+t},52 L${34+t},84 L${6+t},126 L70,140 L110,40Z`,SKIN.s);
  // mask shadow side + hatch
  P(`M${34+t},-130 C${52+t},-70 ${84+t*.5},-50 ${62+t},30 L120,60 L120,-130Z`,SUIT.s);
  for(let i=0;i<9;i++)poly([[40+t+i*3,-98+i*9],[41+t+i*3,-91+i*9],[10+t+i*4,-90+i*9]],SUIT.s);
  P(`M-88,-30 C-84,-80 -50,-106 -22,-110 C-52,-92 -74,-62 -76,-22Z`,SUIT.h);
  // brow plate
  P(`M${t-16},-120 L${t+16},-120 L${t+20},-52 L${t+86},-62 L${t+100},-44 L${t+22},-18 L${t+9},30 L${t},42 L${t-9},30 L${t-22},-18 L${t-100},-44 L${t-86},-62 L${t-20},-52Z`,AMB.b,INK,5);
  P(`M${t+2},-118 L${t+16},-118 L${t+20},-52 L${t+86},-60 L${t+98},-45 L${t+22},-20 L${t+9},30 L${t+2},38Z`,AMB.s);
  P(`M${t-12},-114 L${t-6},-114 L${t-10},-48 L${t-78},-54 L${t-82},-57 L${t-18},-50Z`,AMB.h);
  if(cl){P(`M-90,0 C-84,20 -76,40 -66,52 M-94,-20 L-70,-10`,null,SUIT.s,3);P(`M${t-74},36 L${t-90},60 M${t-64},40 L${t-76},72`,null,SUIT.s,3)}
 });
 c.save();c.translate(0,-8);c.scale(1,EY);c.translate(0,8);for(const s of[-1,1]){const e=`M${t+s*17},-4 L${t+s*84},-36 C${t+s*88},-10 ${t+s*68},16 ${t+s*44},20 C${t+s*30},20 ${t+s*20},10 ${t+s*17},-4Z`;P(e,'#fff3b8',INK,8);clip(e,()=>{P(`M${t+s*10},24 L${t+s*50},0 L${t+s*92},-20 L${t+s*92},40Z`,'#ffbf30');if(o.refl)glow(t+s*50,10,34,'#ff1040',.0)});glow(t+s*48,-6,cl?70:62,'#ff9a10',.45)}c.restore();
 // mouth
 const mt=t*1.1;if(o.open){P(`M${mt-22},76 C${mt-10},70 ${mt+10},70 ${mt+22},76 C${mt+16},96 ${mt-16},96 ${mt-22},76Z`,'#4a0d18',INK,4);P(`M${mt-16},76 L${mt+16},76 L${mt+13},81 L${mt-13},81Z`,'#fff')}
 else{P(`M${mt-24},82 C${mt-10},76 ${mt+8},77 ${mt+25},84`,null,INK,5);P(`M${mt-11},92 L${mt+10},93`,null,SKIN.s,4)}
 P(`M${mt-5},108 L${mt+6},109`,null,SKIN.s,3)}
function lamp(x,y,s,on=.15){at(x,y,s,0,()=>{P('M0,-34 L26,-14 L20,22 L0,38 L-20,22 L-26,-14Z',AMB.b,INK,7);P('M0,-20 L15,-8 L11,14 L0,24 L-11,14 L-15,-8Z',on>.5?'#fff3b0':'#3c2a1c',INK,4);P('M-9,-6 L0,-13',null,on>.5?'#fff':'#a07848',3);P('M0,24 L0,12',null,'#ffb020',5)});glow(x,y+s*14,60*s,'#ff9a10',.35+on)}
// fist
function fist(C=AMB){P('M-38,-20 C-40,-40 -20,-46 0,-44 C24,-46 42,-36 42,-14 C44,14 36,36 10,40 C-20,44 -38,30 -38,-20Z',C.b,INK,9);P('M42,-14 C44,14 36,36 10,40 C-10,42 -24,38 -32,22 C0,28 26,14 28,-38 C38,-34 42,-26 42,-14Z',C.s);P('M-18,-43 L-16,-8 M2,-44 L3,-6 M22,-41 L21,-8',null,INK,5);P('M-36,0 C-10,-10 16,-8 30,0 C34,12 24,18 8,16 C-10,14 -22,18 -32,22',C.b,INK,5);P('M-32,-24 C-30,-34 -26,-38 -20,-39',null,C.h,5)}
// open hand palm to viewer
function palm(C=AMB,rim){const o={side:1,rim,w:5};
 tube([[-62,-20,23],[-92,-96,22],[-104,-158,19],[-106,-196,15]],C,o);tube([[-22,-50,25],[-32,-140,24],[-34,-212,21],[-32,-258,16]],C,o);tube([[24,-50,25],[32,-138,24],[40,-206,21],[46,-248,16]],C,o);tube([[64,-26,23],[90,-96,21],[106,-146,18],[116,-180,14]],C,o);
 const B='M-88,-40 C-60,-72 50,-78 90,-42 C102,0 92,60 64,104 C30,124 -36,124 -64,104 C-92,60 -98,10 -88,-40Z';
 P(B,C.b,INK,11);
 clip(B,()=>{P('M100,-60 L60,-50 C76,0 50,70 10,130 L110,130Z',C.s);for(let i=0;i<11;i++)poly([[72-i*5,-20+i*12],[70-i*5,-12+i*12],[38-i*5,-4+i*12]],C.s)});
 tube([[-56,74,36],[-112,34,30],[-150,-22,24],[-164,-62,17]],C,{...o,side:1});
 P('M-60,-18 C-20,-34 30,-34 74,-10 M-58,8 C-20,-6 20,10 38,52 M-44,22 C-16,32 -14,70 -22,104',null,INK,5);
 for(const[x,y,a]of[[-96,-104,.3],[-106,-156,.1],[-34,-146,.1],[-35,-206,0],[33,-142,-.1],[41,-202,-.15],[92,-100,-.3],[107,-146,-.3]])at(x,y,1,-a,()=>P('M-15,0 C-5,5 5,5 15,0',null,INK,4))}
// frontal bust. origin = neck base
function bust(){ 
 P('M-60,-20 C-190,10 -330,120 -360,420 L-140,420 L0,60 L140,420 L360,420 C330,120 190,10 60,-20Z','#0a3a34',INK,10); // elytra
 P('M-70,-10 C-200,30 -300,140 -325,400 L-280,400 C-260,200 -180,80 -70,-10Z',SUIT.h);
 const T='M-52,-30 C-110,0 -190,10 -222,60 C-210,150 -170,210 -160,420 L160,420 C170,210 210,150 222,60 C190,10 110,0 52,-30Z';
 P(T,SUIT.b,INK,11);clip(T,()=>{
  P('M60,-40 C60,60 190,90 130,190 C90,240 110,320 80,440 L260,440 L260,-40Z',SUIT.s);
  P('M0,84 C-60,140 -130,150 -180,122 L-170,150 C-110,178 -50,166 0,120 C50,166 110,178 170,150 L180,122 C130,150 60,140 0,84Z',SUIT.s);
  for(let i=0;i<16;i++)poly([[122-i*1,50+i*20],[121-i,60+i*20],[76-i*2,64+i*20]],SUIT.s);
  for(let i=0;i<12;i++)poly([[-165+i*11,140+i*1.2],[-159+i*11,141+i*1.2],[-168+i*12,182]],SUIT.s);
  P('M-200,50 C-150,30 -110,28 -70,20 C-120,44 -160,56 -196,80Z',SUIT.h);P('M-150,210 C-140,270 -140,330 -140,420 L-128,420 C-126,330 -128,270 -150,210Z',SUIT.h);
  P('M0,180 L0,420 M-80,230 C-50,240 -24,236 0,226 C24,236 50,240 80,230 M-80,300 C-50,310 -24,306 0,298 C24,306 50,310 80,300',null,INK,5);
  P('M-60,-40 L-28,60 L-14,78 L-34,92 L-120,0Z',AMB.b,INK,5);P('M60,-40 L28,60 L14,78 L34,92 L120,0Z',AMB.s,INK,5)});
 lamp(0,104,1.15,LAMP);
 tube([[0,-70,44],[0,-10,54]],SUIT,{k:-.1});
 P('M-96,-34 C-50,8 50,8 96,-34 C104,-4 84,30 40,42 C0,52 -50,46 -84,22 C-102,4 -104,-16 -96,-34Z',AMB.b,INK,9);
 P('M96,-34 C104,-4 84,30 40,42 C0,52 -50,46 -84,22 C-20,36 50,20 62,-14Z',AMB.s);P('M-88,-20 C-60,4 -30,12 0,12',null,AMB.h,7)}
function shoulderPad(x,y,f){at(x,y,1,0,()=>{const d='M-70,20 C-74,-40 -30,-72 20,-62 C64,-50 84,-10 78,40 C40,20 -20,16 -70,20Z';P(d,AMB.b,INK,9);clip(d,()=>{P(f>0?'M20,-80 C50,-40 40,0 20,40 L100,60 L100,-80Z':'M-80,-4 C-20,-4 40,0 90,50 L-80,60Z',AMB.s);P('M-50,-10 C-44,-36 -20,-50 4,-52',null,AMB.h,8)})},f)}
// ---------- panels
function p1(W,H){grad(W,H,[[0,'#171046'],[.2,'#5a1f78'],[.42,'#e0457a'],[.56,'#ffb04a'],[1,'#3a1d55']]);
 glow(1180,170,420,'#ff9a50',.7);c.fillStyle='#fff0c0';c.beginPath();c.arc(1180,160,105,0,7);c.fill();
 for(let i=0;i<9;i++){const y=60+i*27;P(`M${R(400,800)},${y} C${R(900,1000)},${y-14} ${R(1000,1200)},${y+12} ${R(1250,1520)},${y-4}`,null,i%2?'rgba(255,160,150,.55)':'rgba(70,24,110,.5)',R(4,12))}
 halftone(W,330,(x,y)=>.6*(1-y)*(1-.5*x),'rgba(20,8,60,.5)',10);
 seed=41;city(W,H,{x:-3,h:150,p:.21,f:760,cx:.66,cy:.56},{hmin:45,hvar:85,fog:'#e8627a'});
 
}
function p1f(W,H){seed=123;
// ledge
 const L=[[-20,655],[800,655],[850,700],[-20,700]];poly([[-20,700],[850,700],[800,860],[-20,860]],'#2b1d4f',INK,7);poly(L,'#d9688a',INK,7);poly([[-20,655],[800,655],[812,667],[-20,667]],'#ffc98a');
 for(let x=20;x<800;x+=92){poly([[x,722],[x+62,722],[x+58,800],[x,800]],'#17103a',INK,4)}for(let i=0;i<30;i++){const x=R(0,780);P(`M${x},${R(672,690)} l${R(10,40)},0`,null,'#7a2f62',3)}
 // elytra cape blowing left
 c.save();c.translate(430,300);c.transform(1,sn(2.3)*.07,0,1+sn(3.1)*.05,0,0);c.translate(-430,-300);P('M430,262 C330,270 200,330 70,300 C110,350 90,400 30,440 C110,450 130,500 110,560 C200,540 300,560 380,520 Z','#0a3a34',INK,10);
 P('M430,262 C330,290 220,360 90,312 C190,380 310,320 400,310Z',SUIT.h);P('M400,330 C300,370 190,400 50,436 M390,400 C300,440 210,480 122,548',null,INK,6);P('M400,350 C310,390 250,410 160,425',null,SUIT.b,10);c.restore();
 // far arm raised
 tube([[500,300,40],[590,330,37],[650,318,30]],SUIT,{side:1});tube([[650,318,30],[700,262,33],[738,196,23]],AMB,{side:1});
 // rear leg
 tube([[360,520,62],[440,590,52],[500,622,40]],SUIT,{side:1});tube([[496,622,40],[390,622,40],[280,628,26]],AMB,{side:-1});tube([[290,626,26],[240,636,22],[215,620,15]],AMB,{side:-1});
 // torso
 tube([[368,505,64],[392,420,70],[440,330,88],[478,284,66]],SUIT,{side:-1,k:0});
 P('M420,250 C450,330 470,360 520,352 L536,318 C500,318 478,290 462,246Z',AMB.b,INK,6);
 P('M330,470 C380,500 420,500 445,476 L440,506 C410,530 360,526 318,500Z',AMB.b,INK,6);P('M370,400 C400,410 430,408 452,396 M362,440 C390,450 420,448 444,436',null,INK,5);
 lamp(516,352,.62);
 // front leg
 tube([[372,520,62],[470,462,66],[580,424,48]],SUIT,{side:1});tube([[584,420,49],[596,500,46],[560,602,30]],AMB,{side:1});
 P('M540,392 C580,370 628,388 630,428 C620,456 570,458 546,440Z',AMB.b,INK,8);P('M560,396 C580,386 600,388 612,402',null,AMB.h,7);
 P('M530,596 L590,594 C610,620 660,626 672,654 L522,656Z',AMB.b,INK,9);P('M526,640 L664,640 L672,654 L522,656Z',AMB.s);
 // near arm on knee
 tube([[420,306,52],[432,378,46],[462,426,35]],SUIT,{side:-1});tube([[462,428,36],[530,416,36],[588,392,25]],AMB,{side:1});at(612,384,.72,.25,()=>fist());
 at(414,296,.82,-.25,()=>shoulderPad(0,0,1));
 // neck/scarf & head
 tube([[474,268,38],[500,226,38]],SUIT,{k:0});
 P('M424,236 C470,280 530,284 572,250 C580,280 550,306 506,306 C460,304 424,276 424,236Z',AMB.b,INK,8);P('M572,250 C580,280 550,306 506,306 C476,304 452,292 438,276 C490,294 540,282 572,250Z',AMB.s);
 c.save();c.translate(440,266);c.transform(1,sn(3.4)*.09,0,1+sn(5)*.08,0,0);c.translate(-440,-266);P('M436,250 C360,220 300,240 210,190 C240,230 230,244 180,250 C270,290 370,300 444,290Z',AMB.b,INK,8);P('M436,282 C360,290 280,274 200,250 C290,262 370,260 440,262Z',AMB.s);c.restore();
 at(518,166+sn(1.6)*2,.8,.1+ez(2.6,3.4)*.1+sn(1.2)*.015,()=>head({turn:.75}));
 // raised hand
 at(752,148,.42,.25+sn(2.1)*.06,()=>palm(AMB));glow(760,130,150+sn(4)*30,'#ffb020',.75);for(let i=0;i<14;i++){const x=760+R(-90,110),y=110+R(-90,90);glow(x+sn(1+i*.2)*14,y-((T*30+i*17)%90)+45,R(8,20),'#ffd050',.6+.4*Math.sin(T*5+i))}
}
function p2(W,H){grad(W,H,[[0,'#2b1464'],[.6,'#c23a7a'],[1,'#ff9a4a']]);halftone(W,H,(x,y)=>.9*(1-y),'rgba(20,8,60,.55)',12);
 for(let i=0;i<26;i++){const a=i/26*6.28;poly([[W*.5+Math.cos(a)*240,200+Math.sin(a)*240],[W*.5+Math.cos(a-.03)*800,200+Math.sin(a-.03)*800],[W*.5+Math.cos(a+.03)*800,200+Math.sin(a+.03)*800]],'rgba(20,6,50,.45)')}
 
}
function p2f(W,H){seed=123;
at(W*.43,500+sn(2)*3,1.05,.1,()=>bust());at(W*.47,262+sn(2)*3,1.16,-.1+.3*ez(.4,1.3),()=>head({turn:.55,close:1,refl:1}));}
function p2b(W,H){c.fillStyle='#241a4a';c.fillRect(0,0,W,H);seed=99;
 const q=city(W,H,{x:-10,h:215,z:-40,p:.98,f:560,cx:.42,cy:.5},{hmin:30,hvar:45,fog:'#7a3a80',alley:{s:1,z:70},skip:b=>0,ground:(V,pr,face)=>{face([[14,.3,96],[82,.3,96],[82,.3,116],[14,.3,116]],'#ff3a3a');}});
 // darken everything but alley
 const A=q.pr(q.V(24,0,105)),B=q.pr(q.V(66,0,105));
 c.save();const g=c.createRadialGradient(B[0]-40,B[1],60,B[0]-40,B[1],620);g.addColorStop(0,'rgba(10,4,40,0)');g.addColorStop(1,'rgba(10,4,40,.72)');c.fillStyle=g;c.fillRect(0,0,W,H);c.restore();
 glow(B[0]-60,B[1],210,'#ff2030',.75);glow(A[0],A[1],120,'#ff4030',.5);
 const fig=(x,z,k,h)=>{const a=q.pr(q.V(x,0,z)),b=q.pr(q.V(x,h,z));c.lineCap='round';c.strokeStyle=INK;c.lineWidth=15;c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke();c.strokeStyle=k;c.lineWidth=9;c.stroke();c.fillStyle=INK;c.beginPath();c.arc(b[0],b[1]-5,8,0,7);c.fill()};
 fig(36,106,'#5aa0f0',7);fig(44,106,'#8a2030',8)}
function human(f){f()}
function p3(W,H){grad(W,H,[[0,'#0d0a2c'],[1,'#1d1140']]);const vx=W*.5,vy=190;
 poly([[330,0],[550,0],[550,300],[330,300]],'#ff8a50');c.save();c.beginPath();c.rect(330,0,220,300);c.clip();grad(W,300,[[0,'#6a2280'],[.6,'#ff6a6a'],[1,'#ffc070']]);poly([[350,40],[420,40],[420,300],[350,300]],'#4a2468',INK,4);poly([[440,90],[520,90],[520,300],[440,300]],'#3a1d60',INK,4);for(let i=0;i<20;i++){c.fillStyle='#ffd070';c.fillRect(358+(i%4)*15,56+Math.floor(i/4)*40,8,20)}c.restore();
 // brick walls
 for(const s of[-1,1]){const X=s<0?330:550,E=s<0?-10:W+10;poly([[X,0],[X,300],[E,H+60],[E,-200]],s<0?'#4b2260':'#31205e',INK,6);
  for(let i=1;i<24;i++){const t=i/24,y0=300*t,y1=-200+(H+260)*t;P(`M${X},${y0} L${E},${y1}`,null,'rgba(10,4,30,.75)',2.5);for(let k=0;k<7;k++){const u=Math.pow((k+(i%2?.5:0))/7,1.6);const x=X+(E-X)*u,ya=y0+(y1-y0)*u,yb=300*(i+1)/24+((-200+(H+260)*(i+1)/24)-300*(i+1)/24)*u;P(`M${x},${ya} L${x},${yb}`,null,'rgba(10,4,30,.7)',2.5);if(rnd()<.13){const u2=Math.pow((k+1+(i%2?.5:0))/7,1.6),x2=X+(E-X)*u2;poly([[x,ya],[x2,y0+(y1-y0)*u2],[x2,300*(i+1)/24+((-200+(H+260)*(i+1)/24)-300*(i+1)/24)*u2],[x,yb]],s<0?'#8a3a78':'#4c3a8c')}}}}
 poly([[330,300],[550,300],[W+10,H+60],[-10,H+60]],'#2a1a50',INK,5);glow(440,300,230,'#ff9a50',.7);P('M400,330 L480,330 L560,480 L330,480Z','rgba(255,160,90,.35)');
 // fire escape
 for(let i=0;i<3;i++)P(`M60,${40+i*60} L250,${70+i*36}`,null,INK,7);P('M90,30 L90,170 M150,36 L150,160 M220,50 L220,150',null,INK,5);
 // wall lamp
 P('M700,20 L660,20 L640,44 L690,44Z',DARK.b,INK,5);glow(665,60,330,'#ff3a3a',.55);
 
}
function p3f(W,H){seed=123;
// WOMAN (left) leaning back, 3/4 facing right
 at(238+sn(23)*1.6,232+sn(4)*3,1,-.1+sn(2.6)*.025,()=>{
  P('M-64,-70 C-130,-40 -128,70 -150,150 C-100,170 -30,150 0,110 L60,20 L40,-80Z','#2a1020',INK,8);
  const T='M-40,92 C-110,110 -140,160 -150,330 L120,330 C118,220 100,130 42,98Z';P(T,COAT.b,INK,10);clip(T,()=>{P('M-160,120 L-96,150 C-70,220 -90,280 -80,340 L-170,340Z',COAT.s);P('M10,120 C30,200 10,260 20,340 L50,340 C60,260 60,180 44,110Z',COAT.s);for(let i=0;i<12;i++)poly([[-92+i,160+i*15],[-91+i,167+i*15],[-54,170+i*15]],COAT.s);P('M70,130 C96,170 104,240 108,330',null,'#ff8a7a',9)});
  P('M-34,96 L0,160 L36,98Z','#ffe3ea',INK,6);P('M-34,92 L-52,120 L-4,178 L0,150Z',COAT.h,INK,5);P('M38,94 L56,122 L10,178 L0,150Z',COAT.b,INK,5);
  tube([[0,50,26],[0,104,30]],SKIN,{k:-.3,side:-1});
  const F='M-58,-30 C-60,-80 50,-90 62,-30 C66,0 62,30 44,58 C32,76 12,80 0,74 C-30,62 -56,20 -58,-30Z';P(F,SKIN.b,INK,8);
  clip(F,()=>{P('M-70,-60 L-34,-40 C-30,10 -20,40 20,84 L-70,84Z',SKIN.s);P('M50,-50 C60,-10 56,26 40,54',null,'#ff9a7a',9);P('M18,-4 L30,18 L16,22',null,INK,4)});
  for(const[x,w]of[[-8,15],[42,12]]){P(`M${x-w},-10 C${x-w*.5},-30 ${x+w*.5},-30 ${x+w},-10 C${x+w*.5},0 ${x-w*.5},0 ${x-w},-10Z`,'#fff',INK,5);c.fillStyle='#3a1a10';c.beginPath();c.arc(x+5,-12,5.5,0,7);c.fill()}
  P('M-28,-36 C-18,-46 -6,-50 6,-48 M32,-48 C42,-50 50,-46 56,-38',null,INK,6);
  P('M4,40 C14,30 32,32 38,40 C38,60 12,66 4,40Z','#5a0c1c',INK,5);P('M10,39 L34,39 L32,44 L12,44Z','#fff');P('M-16,8 C-18,14 -12,18 -11,12 L-13,4Z','#bff0ff');
  P('M-66,10 C-90,-70 -40,-124 20,-112 C70,-104 84,-60 66,-20 C58,-50 40,-66 10,-70 C-20,-64 -44,-40 -46,10 C-50,60 -70,90 -96,110 C-80,80 -66,50 -66,10Z','#4a1a30',INK,8);P('M-50,-60 C-30,-94 10,-102 40,-90 M-62,-20 C-62,-40 -56,-52 -50,-60',null,'#d8607a',6)});
 // her bag & arms
 const sk={side:1};
 // CRIMINAL
 at(646-10*ez(1.6,2.6)+sn(2)*3,214+sn(3)*4,1,-.1+sn(1.7)*.03,()=>{
  const T='M-50,80 C-120,90 -170,150 -166,340 L190,340 C190,200 160,110 60,84Z';P(T,JAC.b,INK,11);clip(T,()=>{P('M20,70 C40,160 10,240 30,350 L200,350 L200,70Z',JAC.s);for(let i=0;i<14;i++)poly([[28,110+i*17],[28,119+i*17],[-22,122+i*17]],JAC.s);P('M-140,150 C-158,200 -156,260 -154,330',null,'#ffb07a',10);P('M-20,110 L-14,340',null,INK,5)});
  const Hd='M-80,70 C-110,-10 -90,-110 4,-122 C100,-116 118,0 92,80 C50,120 -40,116 -80,70Z';P(Hd,JAC.b,INK,10);clip(Hd,()=>{P('M30,-130 C80,-60 70,40 40,120 L130,120 L130,-130Z',JAC.s);P('M-82,20 C-90,-30 -74,-84 -30,-106',null,'#ffb07a',9)});
  const F='M-70,0 C-78,-60 -40,-92 2,-90 C46,-88 62,-50 58,-4 C54,44 24,82 -12,82 C-46,80 -66,40 -70,0Z';P(F,'#2b2a3d',INK,8);clip(F,()=>{P('M14,-100 C40,-40 20,40 -4,90 L80,90 L80,-100Z',DARK.s);P('M-62,-10 C-62,-50 -40,-76 -14,-80',null,'#a08ac8',7)});
  for(const[x,f]of[[-44,1],[14,-1]]){at(x,-18,1,0,()=>{P('M-22,-14 C-8,-16 10,-10 20,4 C14,18 -12,18 -22,4Z',PALE.s,INK,5);P('M-16,-4 C-4,-6 6,0 14,5 C6,13 -10,12 -16,-4Z','#fff',INK,4);c.fillStyle='#c01020';c.beginPath();c.arc(0,4,4.5,0,7);c.fill();P('M-26,-20 L22,0',null,INK,8)},f)}
  P('M-46,38 C-30,28 0,28 16,36 C10,58 -36,60 -46,38Z','#3a0812',INK,5);P('M-40,38 L10,37 L6,46 L-34,46Z','#fff',INK,3);P('M-28,38 L-27,46 M-16,38 L-16,46 M-4,38 L-5,46',null,INK,2);P('M-15,-4 L-22,16 L-8,18',null,'#6d6a90',4)});
 // bag being pulled
 P('M330,372 C350,300 410,296 440,350',null,INK,17);P('M330,372 C350,300 410,296 440,350',null,'#f2b04a',8);
 P('M300,372 L446,352 L462,452 L312,466Z','#d8862a',INK,9);P('M384,361 L446,352 L462,452 L400,458Z','#8a3f18');P('M300,372 L446,352 L450,384 L306,404Z','#f2b04a',INK,5);P('M372,384 L392,381 L394,400 L374,402Z','#fff0a0',INK,4);
 // woman's arms
 tube([[150,372,40],[196,440,36],[262,450,28]],COAT,{side:1});tube([[262,450,24],[296,432,17]],SKIN,sk);
 for(let i=0;i<4;i++)tube([[296,418+i*13,10],[322,412+i*13,9],[338,416+i*13,7]],SKIN,{w:3,nohatch:1});
 tube([[300,372,34],[344,330,27],[366,262,21]],COAT,{side:1});at(376+sn(21)*1.5,214,.3,.18+sn(6)*.08,()=>palm(SKIN));
 // villain arms
 tube([[520,350,50],[500,420,44],[478,420,34]],JAC,{side:1,rim:'#ffb07a'});tube([[500,420,34],[470,392,30]],JAC,{side:1});at(446,372,.72,-1.2,()=>fist(DARK),1);
 c.save();c.translate(800,320);c.rotate(sn(3.3)*.05);c.translate(-800,-320);tube([[780,330,58],[845,270,48],[838,200,38]],JAC,{side:1});tube([[838,206,38],[812,140,34],[796,110,28]],JAC,{side:1,rim:'#ffb07a'});at(788,82,.95,-.2,()=>fist(DARK));c.restore();
 halftone(W,H,(x,y)=>Math.max(0,Math.abs(x-.5)*2-.55)*1.3,'rgba(8,2,30,.6)',9);}
function p4(W,H){grad(W,H,[[0,'#1a1050'],[.5,'#b8357a'],[1,'#ff8a4a']]);seed=23;city(W,H,{x:4,h:170,p:.62,f:430,cx:.74,cy:.42},{hmin:40,hvar:70,fog:'#d8557a',alley:{s:1,z:70}});
 glow(W*.9,H*.72,190,'#ff2030',.9);
 const g=c.createLinearGradient(0,0,W,0);g.addColorStop(0,'rgba(12,4,50,.7)');g.addColorStop(.6,'rgba(12,4,50,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
 
}
function p4f(W,H){seed=123;
at(214,290+sn(2)*2,.8,.2,()=>{bust()});
 at(250,196+sn(2)*3,.8,.14+.2*ez(.5,1.4)+sn(1.4)*.012,()=>head({turn:.85,close:1}));
 tube([[96,300,50],[84,380,46],[150,436,38]],SUIT,{side:1});tube([[150,438,40],[230,436,40],[310,420,29]],AMB,{side:1});
 at(84,290,.8,-.15,()=>shoulderPad(0,0,1));
 poly([[-10,446],[400,446],[440,470],[440,520],[-10,520]],'#3a2460',INK,7);poly([[-10,446],[400,446],[412,456],[-10,456]],'#ffb08a');
 at(338,420,.86,.1,()=>fist());
 }
function p5(W,H){grad(W,H,[[0,'#140c40'],[.45,'#6a2280'],[1,'#ff7a4a']]);seed=61;city(W,H,{x:0,h:60,p:.02,f:640,cx:.62,cy:.56},{hmin:55,hvar:110,fog:'#e8627a'});
 c.fillStyle='rgba(14,6,50,.35)';c.fillRect(0,0,W,H);
 // alley at left
 poly([[60,0],[400,0],[372,600],[60,600]],'#1a0a30',INK,8);const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#3a0c34');g.addColorStop(.6,'#d8203a');g.addColorStop(1,'#ff7a4a');poly([[120,-10],[340,-10],[330,600],[120,600]],g);
 poly([[-10,-10],[150,-10],[170,450],[90,600],[-10,600]],'#2b1450',INK,7);poly([[440,-10],[320,-10],[300,450],[360,600],[470,600]],'#21103f',INK,7);
 for(let y=10;y<560;y+=26){P(`M0,${y} L${152+y*.03},${y+4}`,null,'rgba(150,70,150,.4)',3);P(`M${318-y*.03},${y+3} L440,${y}`,null,'rgba(150,70,150,.35)',3)}
 glow(236,380,220,'#ff5030',.8);
 // silhouettes
 const S='#12061f';P('M196,372 a17,19 0 1 0 -.1,0 M178,382 C172,420 170,450 166,500 L176,500 L176,560 L190,560 L194,510 L202,560 L216,560 L212,500 L222,500 C218,450 216,410 210,384Z',S,'#ffb080',2);P('M206,400 L236,384 L240,392 L210,416Z',S);P('M164,360 C160,330 190,320 206,336 C200,350 176,350 172,392Z',S);
 P('M274,340 a22,25 0 1 0 -.1,0 M248,354 C240,400 246,450 246,480 L244,562 L264,562 L274,490 L288,562 L308,562 L304,480 C312,430 310,380 300,354Z',S,'#ffb080',2);P('M256,362 L226,388 L230,402 L264,388Z',S);P('M294,356 L326,330 L314,290 L302,294 L310,324 L284,346Z',S);
 
}
function p5f(W,H){seed=123;
// hero
 for(let i=0;i<44;i++){const a=i/44*6.28+.05;poly([[1010+Math.cos(a)*330,270+Math.sin(a)*330],[1010+Math.cos(a-.018)*1100,270+Math.sin(a-.018)*1100],[1010+Math.cos(a+.018)*1100,270+Math.sin(a+.018)*1100]],'rgba(255,200,110,.13)')}
 at(760,372,1.05,-.03,()=>bust());
 tube([[552,462,62],[516,550,58],[520,640,52]],SUIT,{side:-1});at(560,434,.98,0,()=>shoulderPad(0,0,1));
 at(765,236+sn(2)*3,1.1,-.05+sn(1.5)*.025,()=>head({turn:.28,close:1,open:1}));
 // reaching arm
 tube([[960,452,64],[1050,486,70],[1110,476,70]],SUIT,{side:1});at(955,434,.98,0,()=>shoulderPad(0,0,-1));
 tube([[1100,478,74],[1156,458,86],[1200,430,80]],AMB,{side:1});
 c.save();c.translate(1200,440);{const k=.72+.33*ez(.5,1.5)+sn(2.2)*.02;c.scale(k,k);c.rotate(sn(1.7)*.03)}c.translate(-1200,-440);glow(1215,290,420,'#ff9a20',.55);
 at(1215,372,1.18,.1,()=>palm(AMB));
 glow(1210,350,150+LAMP*120,'#ffe080',.35+LAMP*.5);c.restore();
 // sparks + hearts converging
 const heart=(x,y,s,a)=>at(x,y,s,a,()=>{P('M0,14 C-26,-4 -18,-24 -6,-20 C-2,-19 0,-15 0,-12 C0,-15 2,-19 6,-20 C18,-24 26,-4 0,14Z','#ffe27a',INK,4);P('M-9,-12 C-11,-8 -10,-4 -7,-1',null,'#fff',3)});
 for(let i=0;i<46;i++){const a=R(0,6.28),d0=R(380,640),u=((T*.42+rnd())%1),k=R(.9,1.6);if(T<1.6+i*.05)continue;const d=d0*(1-u)+20,x=1200+Math.cos(a+u)*d,y=330+Math.sin(a+u)*d;const f=Math.min(1,u*5,(1-u)*6);c.globalAlpha=f;glow(x,y,30*k,'#ffa030',.8);if(i%2)heart(x,y,k*f,Math.sin(T*3+i)*.3);c.globalAlpha=1}
 halftone(W,H,(x,y)=>Math.max(0,y-.82)*3,'rgba(10,2,40,.6)',10);}
const LAY=[['cena-1',40,40,1520,780,p1],['cena-2a',40,840,520,420,p2],['cena-2b',580,840,980,420,p2b],['cena-3',40,1280,880,480,p3],['cena-4',940,1280,620,480,p4],['cena-5',40,1780,1520,580,p5]];
function panel(ctx,l,x,y,s,fr){c=ctx;seed=7;c.save();c.translate(x,y);c.scale(s,s);c.save();c.beginPath();c.rect(0,0,l[3],l[4]);c.clip();l[5](l[3],l[4]);c.restore();if(fr){c.strokeStyle=INK;c.lineWidth=8;c.lineJoin='miter';c.strokeRect(0,0,l[3],l[4])}c.restore()}
function page(s){const k=document.createElement('canvas');k.width=1600*s;k.height=2400*s;const x=k.getContext('2d');x.fillStyle='#fbf7ee';x.fillRect(0,0,k.width,k.height);LAY.forEach(l=>panel(x,l,l[1]*s,l[2]*s,s,1));return k.toDataURL('image/png')}
function one(i,s){const l=LAY[i],k=document.createElement('canvas');k.width=l[3]*s;k.height=l[4]*s;panel(k.getContext('2d'),l,0,0,s,0);return k.toDataURL('image/png')}

const K=3,mkc=(w,h)=>{const k=document.createElement('canvas');k.width=w;k.height=h;return k};
const LIVE={'cena-1':p1f,'cena-2a':p2f,'cena-3':p3f,'cena-4':p4f,'cena-5':p5f},BG={};let PAGE;
function prep(){for(const l of LAY){const k=mkc(l[3]*K,l[4]*K);panel(k.getContext('2d'),l,0,0,K,0);BG[l[0]]=k}
 PAGE=mkc(1600,2400);const x=PAGE.getContext('2d');x.fillStyle='#fbf7ee';x.fillRect(0,0,1600,2400);T=.1;for(const l of LAY)full(x,l,1)}
function full(x,l){x.drawImage(BG[l[0]],l[1],l[2],l[3],l[4]);x.save();x.beginPath();x.rect(l[1],l[2],l[3],l[4]);x.clip();x.translate(l[1],l[2]);if(LIVE[l[0]]){c=x;c.save();LIVE[l[0]](l[3],l[4]);c.restore()}
 if(l[0]=='cena-2b'){c=x;glow(590,190,190,'#ff2040',.35+.35*Math.sin(T*5))}if(l[0]=='cena-4'){c=x;glow(570,340,150,'#ff2040',.3+.3*Math.sin(T*5))}
 x.restore();x.strokeStyle=INK;x.lineWidth=8;x.strokeRect(l[1],l[2],l[3],l[4])}
// scenes: start,end, panel, camera keys [t, cx, cy, scale] in page coordinates
const SC=[[0,5,0,[[0,1160,440,1.75],[1.6,1000,440,1.6],[3,490,420,1.45],[5,500,410,1.6]]],
[5,8.4,1,[[0,300,1050,2.0],[1.2,290,1060,2.25],[3.4,285,1085,2.7]]],
[8.4,12,2,[[0,1060,1050,1.6],[1.2,1080,1050,1.75],[2.6,1115,1038,3.1],[3.6,1118,1036,3.5]]],
[12,17.6,3,[[0,300,1520,2.2],[1.5,290,1510,2.35],[2.3,700,1500,2.15],[3.4,710,1480,2.4],[4.2,480,1520,1.3],[5.6,480,1520,1.42]]],
[17.6,23,4,[[0,1250,1520,1.75],[1.5,1220,1510,2.0],[5.4,1215,1500,2.2]]],
[23,31,5,[[0,330,2070,2.0],[1.1,320,2070,2.1],[2.2,1040,2070,1.24],[5,1045,2070,1.27],[8,1050,2070,1.32]]]];
const DUR=31;
function cam(s,t){const k=s[3];let i=0;while(i<k.length-2&&t>k[i+1][0])i++;const a=k[i],b=k[i+1],u=ez(a[0],b[0],t);return[1,2,3].map(n=>a[n]+(b[n]-a[n])*u)}
function txt(x,s,X,Y,z,f,al='center'){x.font=`italic 900 ${z}px "DejaVu Sans","Liberation Sans",sans-serif`;x.textAlign=al;x.lineJoin='round';x.strokeStyle=INK;x.lineWidth=z*.24;x.strokeText(s,X,Y);x.fillStyle=f;x.fillText(s,X,Y)}
function bar(x,X,Y,w,h,f,col){x.fillStyle=INK;x.fillRect(X-10,Y-10,w+20,h+20);x.fillStyle='#33264f';x.fillRect(X,Y,w,h);if(f>0){const g=x.createLinearGradient(0,Y,0,Y+h);g.addColorStop(0,col[0]);g.addColorStop(1,col[1]);x.fillStyle=g;x.fillRect(X,Y,w*f,h)}}
function frame(cv,G,hud){const x=cv.getContext('2d');x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.fillStyle='#0b0720';x.fillRect(0,0,1080,1920);
 let n=SC.findIndex(s=>G<s[1]);if(n<0)n=5;const s=SC[n],t=G-s[0];T=t;const b=[1.9,4.6].map(q=>Math.abs(t-q)).reduce((a,b)=>Math.min(a,b));EY=Math.max(.08,Math.min(1,b/.09));LAMP=n==5?.15+.75*ez(2,7):.15;
 let C=cam(s,t);if(n){const p=SC[n-1],q=cam(p,9),u=ez(0,.45,t);C=C.map((v,i)=>q[i]+(v-q[i])*u);C[2]*=1-.25*Math.sin(u*Math.PI)}
 const sh=n==3?(t>2.2&&t<2.7?9:t>4.1?2:0):0;x.save();x.translate(540+Math.sin(G*71)*sh,960+Math.cos(G*83)*sh);x.scale(C[2],C[2]);x.translate(-C[0],-C[1]);
 x.drawImage(PAGE,0,0);x.fillStyle='rgba(8,4,30,.74)';x.fillRect(-900,-900,3600,4400);full(x,LAY[s[2]]);x.restore();
 // drifting fireflies
 c=x;for(let i=0;i<16;i++){const a=i*97.3;glow((a*13+Math.sin(G*.7+i)*90)%1080,1920-((a*31+G*(50+i*7))%2000),12+i%5*5,'#ffc040',.35+.35*Math.sin(G*3+i))}
 const v=x.createRadialGradient(540,960,650,540,960,1200);v.addColorStop(0,'rgba(5,0,20,0)');v.addColorStop(1,'rgba(5,0,20,.75)');x.fillStyle=v;x.fillRect(0,0,1080,1920);
 if(n==3&&t>2.2&&t<2.32){x.fillStyle='rgba(255,40,60,.35)';x.fillRect(0,0,1080,1920)}
 if(hud){if(n==4){const a=ez(1,1.4),f=ez(1.5,2.9);x.globalAlpha=a;txt(x,'VILÃO',100,265,58,'#ff5a5a','left');txt(x,Math.round(1000*f)+' DE VIDA',980,265,58,'#fff','right');bar(x,100,300,880,62,f,['#ff8a6a','#c01030']);
   const d=ez(2.9,3.3);x.globalAlpha=d;txt(x,'VAGALUME',100,1560,58,'#ffc83a','left');txt(x,'0 DE FORÇA',980,1560,58,'#fff','right');bar(x,100,1595,880,62,0);x.globalAlpha=1}
  if(n==5){const a=ez(2.2,2.5);if(a>0){x.save();x.globalAlpha=a;x.translate(540,330);const k=1.25-.25*a+Math.sin(t*5)*.015;x.scale(k,k);txt(x,'1 CURTIDA',0,0,112,'#ffd23a');txt(x,'= 1 DE FORÇA',0,120,92,'#fff');x.restore()}
   const d=ez(4.6,5);if(d>0){x.globalAlpha=d;txt(x,'VOCÊ VAI',540,1540,84,'#fff');txt(x,'AJUDAR?',540,1645,104,'#ffd23a');x.globalAlpha=1}}}
 x.globalAlpha=1;const F=(G-30.5)/.5;if(F>0){x.fillStyle=`rgba(0,0,0,${Math.min(1,F)})`;x.fillRect(0,0,1080,1920)}}
