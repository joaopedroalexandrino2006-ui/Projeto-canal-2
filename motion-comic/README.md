# Motion comic – Homem-Aranha 58 (parte 1)

Gera um vídeo vertical (1080x1920, 30 fps) a partir de prints de páginas de HQ.
As páginas, os modelos e o vídeo final não ficam no repositório.

Rodar a partir desta pasta, com `models/`, `fonts/`, `pages/`, `cut/`, `clean/`, `assets/` e `audio/` criadas:

1. `upscale.py` recorta e amplia as páginas (Real-ESRGAN `realesr-animevideov3`; ajuste a pasta dos prints em `U`)
2. `cut.py 0/1 4` recorta personagens (SAM ViT-B ONNX, pontos em `cuts.py`)
3. `clean.py` remove balões dos quadros (LaMa; precisa de torch 2.5)
4. `export.py` gera os sprites em `assets/`
5. `script.py` define texto, tempos e transições (`timeline.json`)
6. `music.py` (fluidsynth + FluidR3) e `sfx.py` geram trilha e efeitos
7. `go.sh <quadros>` renderiza em paralelo (`npm i @napi-rs/canvas` em `pkg/`); depois junte `seg/*.mp4` e o áudio com ffmpeg

`node src/render.js still folha.png all 0.35 0.85` gera uma prévia de todas as cenas.
Fontes: Bangers, Luckiest Guy, Comic Neue e Bowlby One (Google Fonts).
