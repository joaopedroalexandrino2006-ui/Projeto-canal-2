import sherpa_onnx,soundfile as sf,glob,json
d=glob.glob('../asr/sherpa*')[0]
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'/encoder.int8.onnx',decoder=d+'/decoder.int8.onnx',joiner=d+'/joiner.int8.onnx',tokens=d+'/tokens.txt',num_threads=3,model_type='nemo_transducer')
x,sr=sf.read('audio/n16.wav',dtype='float32')
import numpy as np
W=[]
# corta em silencios proximos de 25 s
cuts=[0,24.98,49.0-.15,72.75,95.98+.03,len(x)/sr]
for a,b in zip(cuts,cuts[1:]):
    s=r.create_stream();s.accept_waveform(sr,np.concatenate([x[int(a*sr):int(b*sr)],np.zeros(8000,np.float32)]));r.decode_stream(s)
    for t,q in zip(s.result.tokens,s.result.timestamps):
        if t.startswith((' ','▁')) or not W: W.append([t.strip(' ▁'),round(a+q,2)])
        else: W[-1][0]+=t
json.dump(W,open('asr.json','w'),ensure_ascii=False)
print(' '.join(f'{w}@{t}' for w,t in W))
