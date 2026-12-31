const L=require('./lib.js');const fs=require('fs');const {spawn}=require('child_process');
const {W,H,k,eio,eo,eb,lerp,rnd,S,createCanvas,shake}=L;const {X,BW,CY}=require('./scenes.js');
const TL=JSON.parse(fs.readFileSync(L.R+'/timeline.json'));const SC=TL.scenes,FPS=30;
const TD={whipL:.18,whipR:.18,whipU:.18,whipD:.18,zoom:.17,fade:.16,split:.15};
const mk=()=>{const q=createCanvas(W,H);return[q,q.getContext('2d')]};const [B,b]=mk(),[ACC,ac]=mk();
const run=(c,i,T)=>{const s=SC[i];c.save();X[s.id](c,T-s.s,s.d);c.restore()};
function comp(c,T){let i=SC.findIndex(s=>T<s.s+s.d);if(i<0)i=SC.length-1;const s=SC[i];let a=i,n=-1,p=0,tr='none';
 if(i+1<SC.length){const h=TD[SC[i+1].tr]||0;if(h&&T>SC[i+1].s-h){a=i;n=i+1;p=.5+(T-SC[i+1].s)/(2*h);tr=SC[n].tr}}
 if(n<0){const h=TD[s.tr]||0;if(i&&h&&T<s.s+h){a=i-1;n=i;p=.5+(T-s.s)/(2*h);tr=s.tr}}
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(n<0){run(c,i,T);if(s.tr==='flash'||s.tr==='smash'){const u=T-s.s,q=s.tr==='flash'?.3:.1;if(u<q){c.fillStyle=`rgba(255,255,255,${1-u/q})`;c.fillRect(0,0,W,H)}}return}
 const e=eio(p);const at=(i,x,y)=>{c.save();c.translate(x,y);c.beginPath();c.rect(0,0,W,H);c.clip();run(c,i,T);c.restore()};
 const D={whipL:[-1,0],whipR:[1,0],whipU:[0,-1],whipD:[0,1]}[tr];
 if(D){at(a,D[0]*e*W,D[1]*e*H);at(n,D[0]*(e-1)*W,D[1]*(e-1)*H)}
 else if(tr==='zoom'){const z=(i,s,al)=>{c.save();c.globalAlpha=al;c.translate(540,960);c.scale(s,s);c.translate(-540,-960);run(c,i,T);c.restore()};if(p<.5)z(a,1+3*Math.pow(p*2,3),1);else z(n,1+1.4*Math.pow(1-(p-.5)*2,3),1)}
 else if(tr==='fade'){run(c,p<.5?a:n,T);c.fillStyle=`rgba(0,0,10,${1-Math.abs(p-.5)*2})`;c.fillRect(0,0,W,H)}
 else if(tr==='split'){run(c,n,T);c.save();c.beginPath();const y=e*2600;c.moveTo(0,y-300);c.lineTo(W,y-700);c.lineTo(W,H+900);c.lineTo(0,H+900);c.clip();run(c,a,T);c.restore();c.beginPath();c.moveTo(0,y-300);c.lineTo(W,y-700);c.lineWidth=30;c.strokeStyle='#fff';c.stroke()}}
function samples(T){for(let i=1;i<SC.length;i++){const h=TD[SC[i].tr];if(h&&Math.abs(T-SC[i].s)<h)return SC[i].tr.startsWith('whip')?12:8}const s=SC.find(s=>T<s.s+s.d)||SC.at(-1),t=T-s.s;return(BW[s.id]||[]).some(([a,b])=>t>=a&&t<=b)?4:1}
function caption(c,T){let i=SC.findIndex(s=>T<s.s+s.d);if(i<0)return;const s=SC[i],t=T-s.s;const cp=s.caps.find(q=>t>=q.a-.02&&t<q.b-.02);if(!cp)return;const u=t-cp.a;const n=cp.lines.length;let ws=[];cp.lines.forEach((l,li)=>l.forEach(w=>ws.push(w)));let act=0;ws.forEach((w,j)=>{if(t>=w[1]-.03)act=j});
 const p=k(u,-.02,.1);c.save();c.globalAlpha=.25+.75*p;const yy=CY[s.id];if(yy===-999){c.restore();return}c.translate(540,yy?yy-(n-1)*64:n>1?330:392);const z=.86+.14*eb(k(u,-.02,.13));c.scale(z,z);if(p<1)c.filter=`blur(${(1-p)*9}px)`;let idx=0;c.font='118px Bangers';c.textBaseline='middle';c.textAlign='center';c.lineJoin='round';
 const pos=[];cp.lines.forEach((l,li)=>{const g=22;const wd=l.map(w=>c.measureText(w[0]).width);const tot=wd.reduce((a,b)=>a+b,0)+g*(l.length-1);const f=Math.min(1,980/tot);let x=-tot*f/2;l.forEach((w,j)=>{pos.push([w[0],x+wd[j]*f/2,li*128,f,idx]);x+=(wd[j]+g)*f;idx++})});
 for(const pass of[0,1,2])for(const [w,x,y,f,id] of pos){c.save();c.translate(x,y+5*S(id*2.3));c.transform(f,-.045+.02*S(id*5),-.09,f,0,0);if(id===act){const q=1+.07*(1-k(t,ws[id][1],ws[id][1]+.14));c.scale(q,q)}if(pass===0){c.strokeStyle='#0a0a0c';c.lineWidth=34;c.strokeText(w,7,9);c.strokeText(w,4,5)}else if(pass===1){c.strokeStyle='#0a0a0c';c.lineWidth=30;c.strokeText(w,0,0)}else{c.fillStyle=id===act?'#fff100':'#fff';c.fillText(w,0,0)}c.restore()}c.restore()}
function frame(T){const n=samples(T);if(n===1){comp(b,T);caption(b,T);return B}
 for(let j=0;j<n;j++){comp(b,Math.max(0,T+(j/n-.5)*(.75/FPS)));ac.setTransform(1,0,0,1,0,0);ac.globalAlpha=1/(j+1);ac.drawImage(B,0,0)}ac.globalAlpha=1;caption(ac,T);return ACC}
(async()=>{await L.load();const [mode,...a]=process.argv.slice(2);
 if(mode==='still'){// scene:t ... -> contact sheet
  const out=a.shift(),cols=7;let ps=a;if(a[0]==='all'){const f=(a.slice(1).map(Number));ps=[];for(const s of SC)for(const q of f)ps.push(s.id+':'+(s.d*q).toFixed(2))}
  const w=+(process.env.SW||270),h=w*16/9,Q=createCanvas(cols*w,Math.ceil(ps.length/cols)*h),q=Q.getContext('2d');ps.forEach((p,i)=>{const[id,t]=p.split(':');const s=SC.find(s=>s.id===id);const f=frame(s.s+ +t);const x=i%cols*w,y=Math.floor(i/cols)*h;q.drawImage(f,x,y,w,h);q.fillStyle='#000';q.fillRect(x,y,w*.6,24);q.fillStyle='#0f0';q.font='20px Neue';q.fillText(p,x+3,y+18)});fs.writeFileSync(out,Q.toBuffer('image/png'));return}
 const [f0,f1,out]=[+a[0],+a[1],a[2]];const ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-threads','1',out],{stdio:['pipe','inherit','inherit']});
 for(let f=f0;f<f1;f++){const q=frame((f+.5)/FPS);const d=q.data?q.data():q.getContext('2d').getImageData(0,0,W,H).data;if(!ff.stdin.write(Buffer.from(d)))await new Promise(r=>ff.stdin.once('drain',r));if(f%60===0)console.log(f)}ff.stdin.end();await new Promise(r=>ff.on('close',r))})();
