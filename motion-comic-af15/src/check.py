import sherpa_onnx,soundfile as sf,glob,json,numpy as np,scipy.signal as sg,difflib,re,sys,unicodedata
f=sys.argv[1];x,sr=sf.read(f);T=json.load(open('timeline.json'))
S={s['id']:s for s in T['scenes']}
R=lambda a,b:round(10*np.log10((x[int(a*sr):int(b*sr)]**2).mean()+1e-9),1)
for i in ['h1','h3','t1','f1','a8','b5','r3','u4','e7','n2','n3','n4','n5','d6','x2','x4','g1','g3','c3']:s=S[i];print(i,R(s['s'],s['s']+s['d']),end=' | ')
print()
d=glob.glob('../asr/sherpa*')[0]
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'/encoder.int8.onnx',decoder=d+'/decoder.int8.onnx',joiner=d+'/joiner.int8.onnx',tokens=d+'/tokens.txt',num_threads=1,model_type='nemo_transducer')
y=sg.resample_poly(x.mean(1),1,3).astype(np.float32);sr=16000
st=[s['s'] for s in T['scenes']];cuts=[0]
while cuts[-1]+24<len(y)/sr:cuts.append(max(q for q in st if q<cuts[-1]+24))
cuts.append(len(y)/sr);W=[]
for a,b in zip(cuts,cuts[1:]):
    s=r.create_stream();s.accept_waveform(sr,np.concatenate([y[int(a*sr):int(b*sr)],np.zeros(8000,np.float32)]));r.decode_stream(s);n=0
    for t,q in zip(s.result.tokens,s.result.timestamps):
        if t.startswith((' ','▁')) or not n:W.append([t.strip(' ▁'),a+q]);n=1
        else:W[-1][0]+=t
nz=lambda w:re.sub(r'\W','',unicodedata.normalize('NFD',w.lower()))
C=[(nz(w[0]),s['s']+w[1]) for s in T['scenes'] for q in s['caps'] for l in q['lines'] for w in l];C=[c for c in C if c[0]]
A=[(nz(w),t) for w,t in W if nz(w)]
m=difflib.SequenceMatcher(None,[c[0] for c in C],[a[0] for a in A],False);D=[];
for i,j,n in m.get_matching_blocks():D+=[A[j+k][1]-C[i+k][1] for k in range(n)]
print('palavras legenda',len(C),'reconhecidas iguais',len(D),'desvio mediano',round(np.median(D),3),'max',round(max(map(abs,D)),2))
print([(' '.join(c[0] for c in C[a:b]),' '.join(q[0] for q in A[c_:d_])) for o,a,b,c_,d_ in m.get_opcodes() if o!='equal'])
