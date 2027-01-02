// fundo magenta: acha bordas descobertas em cada cena
const K=require('./kit.js');const{X}=require('./scenes.js');const SC=JSON.parse(require('fs').readFileSync('timeline.json')).scenes;
(async()=>{await K.L.load();const q=+process.argv[2];for(let i=q;i<SC.length;i+=4){const s=SC[i];for(const f of[.02,.2,.4,.6,.8,.97]){const Q=K.createCanvas(K.W,K.H),c=Q.getContext('2d');c.fillStyle='#ff00ff';c.fillRect(0,0,K.W,K.H);c.save();try{X[s.id](c,s.d*f,s.d)}catch(e){console.log(s.id,e.message);break}c.restore();
const d=c.getImageData(0,0,K.W,K.H).data;let n=0,x0=9999,x1=0,y0=9999,y1=0;for(let y=0;y<K.H;y+=3)for(let x=0;x<K.W;x+=3){const o=(y*K.W+x)*4;if(d[o]>225&&d[o+1]<40&&d[o+2]>225){n++;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
if(n>15)console.log(s.id,f,n,[x0,x1,y0,y1].join())}}})()
