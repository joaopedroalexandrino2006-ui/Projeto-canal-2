const R=require('./rig.js');const {L,ss,out,inn,spring,act,keys,path,put,pt,cam}=R;const {A,W,H,TAU,cl,k,lerp,createCanvas}=L;const S=Math.sin,C=Math.cos;const fs=require('fs');const {spawn}=require('child_process');
const TL=JSON.parse(fs.readFileSync(L.R+'/timeline.json')),SC=TL.scenes,CY={};let k2=k,eb=L.eb;
eval('var caption='+fs.readFileSync(L.R+'/src/render.js','utf8').match(/function caption\(c,T\)[\s\S]*?\n(?=function frame)/)[0]);
const END=9.43,FPS=30;
const sky=(c,a,b)=>{const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(0,0,W,H)};
const cloud=(c,x,y,w,fl)=>put(c,'cl1',x,y,{w,fl,ay:1});
const web=(c,a,b,sag,w=7)=>{for(const[lw,col]of[[w+9,'#0b0b0f'],[w,'#fff']]){c.beginPath();c.moveTo(...a);c.quadraticCurveTo((a[0]+b[0])/2,(a[1]+b[1])/2+sag,...b);c.lineWidth=lw;c.strokeStyle=col;c.lineCap='round';c.stroke()}};
const rays=(c,t,x,y,col)=>{c.fillStyle=col;for(let i=0;i<14;i++){const a=t*.12+i*TAU/14;c.beginPath();c.moveTo(x,y);c.lineTo(x+2400*C(a),y+2400*S(a));c.lineTo(x+2400*C(a+.224),y+2400*S(a+.224));c.fill()}};
// ---------- 1. John dentro da cápsula; a câmera recua e a cena vira a janela da cápsula
function john(c,t){// cenário do quadro 29c, sem o personagem
 const bg=A.P29c,s=1.42;c.drawImage(bg,540-bg.width*s*.5,960-bg.height*s*.55,bg.width*s,bg.height*s);
 const p=.5-.5*C(t*TAU*1.6);c.fillStyle=`rgba(255,20,20,${.10+.30*p})`;c.fillRect(-300,-300,W+600,H+600);
 const push=act(t,.30,.14,.35,2.6,.6),look=spring(t-.10,1.1,.7);
 put(c,'joh',560,2010,{h:1500,ay:1,js:[
  {x:.52,y:.50,a:lerp(-.075,.035,look)+.008*S(t*2.4),dir:[0,-1],r:.07},                       // cabeça vira no pescoço
  {x:.32,y:.86,a:0,ty:.030*push,rad:.13,cx:.27,cy:.72}]});                                    // polegar aperta o botão
 const g=c.createRadialGradient(540,860,500,540,960,1250);g.addColorStop(0,'rgba(60,0,0,0)');g.addColorStop(1,`rgba(70,0,0,${.45+.3*p})`);c.fillStyle=g;c.fillRect(-300,-300,W+600,H+600)}
const WIN=[.285,.43,.135];// janela: fração x,y e raio (da altura)
function capsule(c,x,y,h,r,t,win){const o={h,r};put(c,'cap32',x,y,o);if(!win)return;const[a,b]=pt('cap32',x,y,o,WIN[0],WIN[1]),q=WIN[2]*h;c.save();c.translate(a,b);c.beginPath();c.arc(0,0,q*1.16,0,TAU);c.fillStyle='#0b0b0f';c.fill();c.beginPath();c.arc(0,0,q*1.09,0,TAU);c.fillStyle='#8fa3a8';c.fill();c.beginPath();c.arc(0,0,q,0,TAU);c.fillStyle='#0b0b0f';c.fill();c.beginPath();c.arc(0,0,q*.95,0,TAU);c.clip();c.rotate(r);const z=q/560;c.scale(z,z);c.translate(-560,-900);john(c,t);c.restore()}
function fall(c,t){// t global. A câmera segue a cápsula: quem anda é o mundo
 const q=ss(k(t,.72,1.42)),d=t-.8;sky(c,'#2a63c8','#8fd4f2');
 const dy=Math.max(0,t-.6),v=1500*dy*dy*.55+500*dy;                                         // queda acelerando
 for(let i=0;i<46;i++){const x=(i*397)%W,y=((i*733-v*.10)%H+H)%H,al=1-y/1100;if(al<=0)continue;c.globalAlpha=al;c.fillStyle='#fff';c.beginPath();c.arc(x,y,2+i%4,0,TAU);c.fill()}c.globalAlpha=1;
 put(c,'earth',560,2500-420*ss(k(t,.7,2.35)),{w:2300,ay:1});
 for(const[x,y,w,p,fl]of[[150,1900,520,.35,0],[930,2350,620,.5,1],[240,3150,760,.72,1],[900,3700,900,.95,0]])cloud(c,x,y-v*p+400,w,fl);
 // cápsula: janela ocupa a tela inteira em q=0
 const h=lerp(560/(.95*WIN[2])*2.12,640,q)*lerp(1,.86,ss(k(t,1.4,2.3))),r=lerp(0,-.42,q)+.16*S((t-1.1)*3.0)*q,sw=70*S((t-1)*2.5)*q;
 let x=540+sw,y=1060;const[a,b]=pt('cap32',0,0,{h,r},WIN[0],WIN[1]);x=lerp(540-a,x,q);y=lerp(900-b,y,q)+inn(k(t,2.05,2.4))*300;
 if(q>.35)for(const[e,col]of[[9,'#0b0b0f'],[0,'#fff']])for(let i=0;i<13;i++){const u=((i/13+t*1.5)%1+1)%1,X=x-120+70*S(i*4)*(.4+u)-u*110,Y=y-130-u*860,R_=(95*S(Math.PI*Math.pow(u,.55)))*k(q,.4,.95);if(R_<3)continue;c.fillStyle=col;c.beginPath();c.arc(X,Y,R_+e,0,TAU);c.fill()}
 capsule(c,x,y,h,r,t,true)}
// parede de nuvens que tampa a tela e abre a próxima cena
function wall(c,p){const y=lerp(3300,-900,p);c.fillStyle='#fff';c.fillRect(0,y-560,W,1300);for(const[x,w,o,fl]of[[120,900,0,0],[640,980,90,1],[1040,860,-40,0]])cloud(c,x,y-520+o+60,w,fl);c.save();c.scale(1,-1);for(const[x,w,o,fl]of[[60,880,0,1],[560,1000,60,0],[1060,900,-30,1]])cloud(c,x,-(y+680)+o+40,w,fl);c.restore()}
// ---------- 2. Jato: o Aranha agacha, salta, a câmera vai junto
const JUMP=3.36;
function jet(c,t){const u=t-2.3;sky(c,'#5cc0f2','#c8ecfb');
 const cx=keys(t,[[2.3,0],[3.3,40],[4.0,120],[4.64,250]]),cy=keys(t,[[3.3,0],[4.0,-300],[4.64,-420]]),z=keys(t,[[2.3,1.12],[3.2,1.0],[4.64,1.06]]);
 const roll=(p,y,w,n,fl)=>{for(let i=0;i<n;i++){const sp=(W+w*1.6)/n*1.25,x=(((i*sp-u*p-cx*p/900)%(sp*n))+sp*n)%(sp*n)-w*.6;cloud(c,x,y+90*S(i*5)-cy*.25*p/900,w,(i+fl)%2)}};
 roll(170,1250,380,4,0);roll(340,1620,620,3,1);
 cam(c,540+cx,960+cy,z,0,()=>{
  const bob=16*S(u*2.6),tilt=-.045+.012*S(u*2.1),rec=t>JUMP?46*Math.exp(-(t-JUMP)*5)*S((t-JUMP)*13):0;                // o jato cede quando ele salta
  const enter=(1-out(k(t,2.3,2.95)))*-900,away=inn(k(t,JUMP+.1,4.7));const jx=560+enter-away*900,jy=1330+bob+rec+away*300,jo={w:1500,r:tilt,ax:.5,ay:.4};
  // ar do motor
  for(let i=0;i<7;i++){const a=((i/7+t*2.6)%1+1)%1,[ex,ey]=pt('jetf',jx,jy,jo,.31,.78);c.globalAlpha=(1-a)*.8;c.fillStyle='#fff';c.beginPath();c.ellipse(ex-a*620,ey+a*30,70+90*a,18+34*a,0,0,TAU);c.fill()}c.globalAlpha=1;
  put(c,'jetf',jx,jy,jo);
  const crouch=t<JUMP?ss(k(t,JUMP-.36,JUMP-.06)):0,[fx,fy]=pt('jetf',jx,jy,jo,.53,.44);
  if(t<JUMP){// em pé no jato: joelhos absorvem o balanço, tronco inclina antes de saltar
   const lean=.02*S(u*2.6+.6);put(c,'sp26d',fx-10,fy+26,{h:640,ax:.42,ay:.985,sy:1-.17*crouch,sx:1+.05*crouch,js:[{x:.42,y:.55,a:lean+.13*crouch,dir:[0,-1],r:.16},{x:.40,y:.20,a:-lean*1.4-.16*crouch,dir:[0,-1],r:.05,lim:[.52,.1,-1,0]}]})}
  else{const fx=600,fy=1370;const p=path(t,[[JUMP,fx-20,fy-300,520,.10],[JUMP+.28,fx+30,fy-520,600,-.10],[JUMP+.68,fx+90,fy-640,640,-.26],[4.72,fx+330,fy-760,700,-.42]]);const e=k(t,JUMP,JUMP+.5);
   put(c,'sp26c',p[0],p[1],{h:p[2],r:p[3],js:[{x:.18,y:.24,a:lerp(.5,0,out(e))+.03*S(t*5),dir:[-.5,-1],r:.09,lim:[.3,.3,-1,-.6]},{x:.72,y:.48,a:lerp(.55,0,out(e*1.0))+.05*S(t*5+1),dir:[1,-.2],r:.1}]})}})
 // capsula ao longe, para dar o destino
}
// ---------- 3. Pêndulo na teia até a cápsula
function swing(c,t){const u=t-4.55;sky(c,'#3f9fe6','#bfe8fa');const pan=keys(t,[[4.55,0],[5.84,520]]),z=keys(t,[[4.55,.94],[5.84,1.1]]);
 for(const[x,y,w,p,fl]of[[260,1180,420,.35,0],[1100,1420,520,.45,1],[300,1900,800,.8,1],[1250,2020,900,1,0]])cloud(c,x-pan*p*1.3,y,w,fl);
 cam(c,540,960,z,0,()=>{const cpx=770+18*S(u*2.2),cpy=800+22*S(u*1.7),co={h:400,r:-.16+.03*S(u*2)};
  const sw=-.10+.75*ss(k(u,.0,1.2)),len=lerp(500,330,ss(k(u,.1,1.25)));const[ax,ay]=pt('cap32',cpx,cpy,co,.16,.62);
  const hx=ax+len*S(sw-.12),hy=ay+len*C(sw-.12);const shot=out(k(u,.02,.20));
  capsule(c,cpx,cpy,co.h,co.r,t,true);web(c,[lerp(hx,ax,shot),lerp(hy,ay,shot)],[hx,hy],lerp(150,0,out(k(u,.1,.45))),8);
  const v=C(k(u,.05,1.2)*Math.PI);// atraso das pernas
  put(c,'sp32cx',hx+6,hy+4,{h:500,ax:.965,ay:.045,r:-.42+sw*.5,js:[{x:.40,y:.46,a:.20*S(u*4.2-.9)*.6+.14*v,dir:[-1,.5],r:.14,lim:[.5,.6,-1,-.9]},{x:.58,y:.55,a:.22*S(u*4.2-.3)*.6-.10*v,dir:[-.1,1],r:.1,lim:[.42,.75,1,.3]}]})})}
// ---------- 4. Ele pousa, espera o "obrigado" e vem o cartaz
function pose(c,t){const u=t-5.84;const bg=A.P30a;c.save();const s=1.62;c.drawImage(bg,540-bg.width*s*.52-24*u,960-bg.height*s*.50,bg.width*s,bg.height*s);c.restore();c.fillStyle='rgba(255,214,120,.25)';c.fillRect(0,0,W,H);rays(c,t,560,900,'rgba(255,190,60,.22)');
 const z=keys(t,[[5.84,1.0],[7.7,1.09]]);cam(c,540,900,z,0,()=>{
  const land=spring(u,2.6,.42),br=.006*S(u*3.2);const tilt=act(t,6.52,.14,.25,1.9,.6);
  const y=lerp(700,2010,Math.min(1.02,out(k(u,0,.16))))+0;
  put(c,'sp30x',560,y,{h:1420,ay:1,sy:(1-.10*(1-land)*Math.exp(-u*3)*(u>.1))*(1+br),sx:1+.04*(1-land)*Math.exp(-u*3),js:[
   {x:.40,y:.245,a:-.13*tilt+.02*S(u*2),dir:[0,-1],r:.045,lim:[.62,.12,-1,0]}]});
  // balão de pensamento: medalha -> dinheiro -> ?
  const b=spring(t-6.40,2.4,.6);if(b>.01){const bx=808,by=700;c.save();c.translate(bx,by);c.scale(b*.92,b*.92);c.rotate(.02*S(u*2.2));for(const[x,yy,r_]of[[-215,170,24],[-262,205,14]]){c.beginPath();c.arc(x,yy,r_,0,TAU);c.fillStyle='#fff';c.fill();L.ink(c,9)}
   c.beginPath();const N=11;for(let i=0;i<=N;i++){const a=i*TAU/N,a2=(i-.5)*TAU/N,X=215*C(a),Y=150*S(a);if(!i)c.moveTo(X,Y);else c.quadraticCurveTo(285*C(a2),205*S(a2),X,Y)}c.closePath();c.fillStyle='#fff';c.fill();L.ink(c,11);
   const it=(f,t0,t1)=>{const a=spring(t-t0,2.8,.55),o=1-ss(k(t,t1-.10,t1));if(a<=0||o<=0)return;c.save();c.scale(a*o,a*o);f();c.restore()};
   it(()=>{c.fillStyle='#d8232a';c.beginPath();c.moveTo(-46,-105);c.lineTo(-8,-105);c.lineTo(16,-20);c.lineTo(-18,-8);c.closePath();c.fill();L.ink(c,8);c.fillStyle='#2f6fd6';c.beginPath();c.moveTo(46,-105);c.lineTo(8,-105);c.lineTo(-16,-20);c.lineTo(18,-8);c.closePath();c.fill();L.ink(c,8);c.beginPath();c.arc(0,42,62,0,TAU);c.fillStyle='#ffc928';c.fill();L.ink(c,9);L.star(c,0,42,40,5,-Math.PI/2+.3,'#fff3b0','#0b0b0f',.45,1,5)},6.46,6.98);
   it(()=>{L.pop(c,'$',0,6,230,1,{c1:'#6fe06a',c2:'#17903a',r:0})},6.96,7.32);it(()=>{L.pop(c,'?',0,6,240,1,{c1:'#ffe21f',c2:'#ff8a00',r:.12*S(t*6)})},7.30,9);c.restore()}});
 // cartaz: cai preso por um prego, passa do ponto e balança até parar
 const d=t-7.80;if(d>-.22){const drop=inn(k(d,-.22,0)),i=A.P35c,w=1010,s2=w/i.width,py=lerp(-1000,560,drop),sw=d>0?.16*Math.exp(-d*2.6)*C(d*8.6):.16*drop,sq=d>0?1+.05*Math.exp(-d*9)*S(d*30):1.03,sh=ss(k(d,-.2,.05));c.fillStyle=`rgba(10,6,20,${.55*sh})`;c.fillRect(0,0,W,H);
  c.save();c.translate(540,py);c.rotate(sw);c.scale(s2,s2*sq);const h=i.height;c.fillStyle='rgba(0,0,0,.38)';c.fillRect(-i.width/2+40+sw*200,46,i.width,h);c.drawImage(i,-i.width/2,0);c.lineWidth=17;c.strokeStyle='#0b0b0f';c.lineJoin='round';c.strokeRect(-i.width/2,0,i.width,h);c.beginPath();c.arc(0,44,24,0,TAU);c.fillStyle='#c9ced6';c.fill();L.ink(c,9);c.restore();
  if(d>0&&d<.5)for(let j=0;j<10;j++){const a=j*TAU/10+.3,q=out(d/.5),R_=(1-q)*46;c.beginPath();c.arc(540+(430+230*q)*C(a),1010+(360+230*q)*S(a),R_,0,TAU);c.fillStyle='#fff';c.fill();if(R_>4)L.ink(c,7)}}}
function world(c,t){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(t<2.36)fall(c,t);else if(t<4.55)jet(c,t);else if(t<5.84)swing(c,t);else pose(c,t);
 const p=k(t,2.05,2.67);if(p>0&&p<1)wall(c,p)}
// obturador de 180 graus com amostras conforme a cena
const mk=()=>{const q=createCanvas(W,H);return[q,q.getContext('2d')]};const[B,b]=mk(),[Q,qc]=mk();const N0=+(process.env.N||10),FAST=[[.8,1.35],[2.08,2.70],[5.8,6.02],[7.55,7.95]];
function frame(T){const N=FAST.some(([a,b])=>T>a&&T<b)?N0*2:N0;const cut=[2.36,4.55,5.84];for(let j=0;j<N;j++){let t=T+((j+.5)/N-.5)*.5/FPS;for(const x of cut)if((T<x)!==(t<x))t=T<x?x-1e-4:x;world(b,Math.max(0,t));qc.globalAlpha=1/(j+1);qc.drawImage(B,0,0)}qc.globalAlpha=1;caption(qc,T);return Q}
(async()=>{await L.load();const[m,...a]=process.argv.slice(2);if(m==='still'){const o=a.shift(),w=270,h=480,n=7,D=createCanvas(n*w,Math.ceil(a.length/n)*h),d=D.getContext('2d');a.forEach((t,i)=>{const f=frame(+t);d.drawImage(f,i%n*w,Math.floor(i/n)*h,w,h);d.fillStyle='#0f0';d.font='20px Neue';d.fillText(t,i%n*w+4,Math.floor(i/n)*h+20)});fs.writeFileSync(o,D.toBuffer('image/png'));return}
 const f=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',''+FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',a[2]],{stdio:['pipe','inherit','inherit']});for(let i=+a[0];i<+a[1];i++){frame((i+.5)/FPS);if(!f.stdin.write(Buffer.from(Q.data())))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))})();
