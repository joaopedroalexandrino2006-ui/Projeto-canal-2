# Motion comic – Amazing Spider-Man 1

Vídeo vertical (1080x1920, 30 fps, 1:57) com narração, feito só com arte dos quadros da HQ.
Páginas, narração, modelos e vídeo final não ficam no repositório.

Mesma base de `../motion-comic-af15`. Diferenças:

- `gaps.json` guarda as pausas dramáticas (segundo da narração, duração)
- `dome.py` completa o topo da máscara em dois recortes que o balão cobria; rodar depois de `export.py`
- `sheetp.py` gera folhas de contato dos cenários limpos

Ordem: `upscale` → `cut` → `export` → `clean` → `export` → `dome` → `asr` → `script` → `music` → `sfx` → `go.sh <quadros>` → juntar `seg/*.mp4` e áudio com ffmpeg.
