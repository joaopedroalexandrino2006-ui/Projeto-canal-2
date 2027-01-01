const K=require('./kit.js');const {L,W,H,k,lerp,ss,out,inn,eb,S,createCanvas,wall}=K;const fs=require('fs');const {spawn}=require('child_process');const {X,FAST}=require('./scenes.js');
const TL=JSON.parse(fs.readFileSync(L.R+'/timeline.json')),SC=TL.scenes,FPS=30,CY={l3:262};
const TD={whipL:.16,whipR:.16,whipU:.16,whipD:.16,zoom:.15,fade:.22,cloud:.30};
const mk=()=>{const q=createCanvas(W,H);return[q,q.getContext('2d')]};const [B,b]=mk(),[ACC,ac]=mk();
const run=(c,i,T)=>{const s=SC[i];c.save();c.globalAlpha=1;X[s.id](c,T-s.s,s.d);c.restore()};
function comp(c,T){let i=SC.findIndex(s=>T<s.s+s.d);if(i<0)i=SC.length-1;const s=SC[i];let a=i,n=-1,p=0,tr='none';
 if(i+1<SC.length){const h=TD[SC[i+1].tr]||0;if(h&&T>SC[i+1].s-h){n=i+1;p=.5+(T-SC[i+1].s)/(2*h);tr=SC[n].tr}}
 if(n<0){const h=TD[s.tr]||0;if(i&&h&&T<s.s+h){a=i-1;n=i;p=.5+(T-s.s)/(2*h);tr=s.tr}}
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(n<0){run(c,i,T);if(s.tr==='smash'){const u=T-s.s;if(u<.1){c.fillStyle=`rgba(255,255,255,${1-u/.1})`;c.fillRect(0,0,W,H)}}return}
 const e=ss(p),at=(i,x,y)=>{if(Math.abs(x)>=W||Math.abs(y)>=H)return;c.save();c.translate(x,y);c.beginPath();c.rect(0,0,W,H);c.clip();run(c,i,T);c.restore()};
 const D={whipL:[-1,0],whipR:[1,0],whipU:[0,-1],whipD:[0,1]}[tr];
 if(D){at(a,D[0]*e*W,D[1]*e*H);at(n,D[0]*(e-1)*W,D[1]*(e-1)*H)}
 else if(tr==='zoom'){const z=(i,s)=>{c.save();c.translate(540,960);c.scale(s,s);c.translate(-540,-960);run(c,i,T);c.restore()};if(p<.5)z(a,1+2.2*Math.pow(p*2,3));else z(n,1+.9*Math.pow(1-(p-.5)*2,3))}
 else if(tr==='cloud'){run(c,p<.5?a:n,T);wall(c,p)}
 else{run(c,p<.5?a:n,T);c.fillStyle=`rgba(0,0,10,${1-Math.abs(p-.5)*2})`;c.fillRect(0,0,W,H)}}
const N0=+(process.env.N||6);
function samples(T){for(let i=1;i<SC.length;i++){const h=TD[SC[i].tr];if(h&&Math.abs(T-SC[i].s)<h)return SC[i].tr==='fade'?N0:N0*2}const s=SC.find(s=>T<s.s+s.d)||SC.at(-1),t=T-s.s;return(FAST[s.id]||[]).some(([a,b])=>t>=a&&t<=b)?N0*2:N0}
function caption(c,T){let i=SC.findIndex(s=>T<s.s+s.d);if(i<0)return;const s=SC[i],t=T-s.s;const cp=s.caps.find(q=>t>=q.a-.02&&t<q.b-.02);if(!cp)return;const u=t-cp.a;const n=cp.lines.length;let ws=[];cp.lines.forEach((l,li)=>l.forEach(w=>ws.push(w)));let act=0;ws.forEach((w,j)=>{if(t>=w[1]-.03)act=j});
 const p=k(u,-.02,.1);c.save();c.globalAlpha=.25+.75*p;const yy=CY[s.id];if(yy===-999){c.restore();return}c.translate(540,yy?yy-(n-1)*64:n>1?330:392);const z=.86+.14*eb(k(u,-.02,.13));c.scale(z,z);if(p<1)c.filter=`blur(${(1-p)*9}px)`;let idx=0;c.font='118px Bangers';c.textBaseline='middle';c.textAlign='center';c.lineJoin='round';
 const pos=[];cp.lines.forEach((l,li)=>{const g=22;const wd=l.map(w=>c.measureText(w[0]).width);const tot=wd.reduce((a,b)=>a+b,0)+g*(l.length-1);const f=Math.min(1,980/tot);let x=-tot*f/2;l.forEach((w,j)=>{pos.push([w[0],x+wd[j]*f/2,li*128,f,idx]);x+=(wd[j]+g)*f;idx++})});
 for(const pass of[0,1,2])for(const [w,x,y,f,id] of pos){c.save();c.translate(x,y+5*S(id*2.3));c.transform(f,-.045+.02*S(id*5),-.09,f,0,0);if(id===act){const q=1+.07*(1-k(t,ws[id][1],ws[id][1]+.14));c.scale(q,q)}if(pass===0){c.strokeStyle='#0a0a0c';c.lineWidth=34;c.strokeText(w,7,9);c.strokeText(w,4,5)}else if(pass===1){c.strokeStyle='#0a0a0c';c.lineWidth=30;c.strokeText(w,0,0)}else{c.fillStyle=id===act?'#fff100':'#fff';c.fillText(w,0,0)}c.restore()}c.restore()}
function frame(T){const n=samples(T);let i=SC.findIndex(s=>T<s.s+s.d);if(i<0)i=SC.length-1;const lo=SC[i].s,hi=lo+SC[i].d;
 for(let j=0;j<n;j++){let t=T+((j+.5)/n-.5)*.5/FPS;t=Math.max(lo,Math.min(hi-1e-4,t));comp(b,t);ac.setTransform(1,0,0,1,0,0);ac.globalAlpha=1/(j+1);ac.drawImage(B,0,0)}ac.globalAlpha=1;caption(ac,T);return ACC}
(async()=>{await L.load();const [mode,...a]=process.argv.slice(2);
 if(mode==='still'){const o=a.shift(),cols=+(process.env.CO||9),w=+(process.env.SW||215),h=Math.round(w*16/9);let ps=a;if(/^all/.test(a[0])){const[,x0,x1]=a[0].split(':'),f=a.slice(1).map(Number);ps=[];for(const s of SC.slice(+x0||0,+x1||99))for(const q of f)ps.push(s.id+':'+(s.d*q).toFixed(2))}
  const Q=createCanvas(cols*w,Math.ceil(ps.length/cols)*h),q=Q.getContext('2d');ps.forEach((p,i)=>{const[id,t]=p.split(':'),s=SC.find(s=>s.id===id);const x=i%cols*w,y=Math.floor(i/cols)*h;let f;try{f=frame(s.s+ +t)}catch(e){console.log(p,e.stack.split('\n').slice(0,3).join(' '));return}q.drawImage(f,x,y,w,h);q.fillStyle='#000';q.fillRect(x,y,82,20);q.fillStyle='#0f0';q.font='16px Neue';q.textAlign='left';q.textBaseline='alphabetic';q.fillText(p,x+3,y+15)});fs.writeFileSync(o,Q.toBuffer('image/png'));return}
 const[f0,f1,o]=[+a[0],+a[1],a[2]];const ff=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-threads','1',o],{stdio:['pipe','inherit','inherit']});
 for(let f=f0;f<f1;f++){frame((f+.5)/FPS);if(!ff.stdin.write(Buffer.from(ACC.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))})();
