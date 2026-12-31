# Motion comic – Amazing Fantasy 15

Vídeo vertical (1080x1920, 30 fps, 1:58) com narração, feito só com arte dos quadros da HQ.
Páginas, narração, modelos e vídeo final não ficam no repositório.

Mesma base de `../motion-comic`, com estas diferenças:

- cada quadro vira um cenário 2.5D: `clean.py` apaga personagens e balões, `cut.py` + `post.py` recortam os personagens, e `panel.js` recompõe o quadro com câmera e profundidade
- `asr.py` tira o tempo de cada palavra da narração (sherpa-onnx, parakeet-tdt 0.6b v3) e `script.py` monta `timeline.json` com legendas e pausas dramáticas
- `sfx.py` gera os efeitos, trata a voz, insere as pausas e faz a mixagem
- `check.py <wav>` transcreve a mixagem final e compara com as legendas

Ordem: `upscale` → `cut` → `clean` → `export` → `asr` → `script` → `music` → `sfx` → `go.sh <quadros>` → juntar `seg/*.mp4` e áudio com ffmpeg.
