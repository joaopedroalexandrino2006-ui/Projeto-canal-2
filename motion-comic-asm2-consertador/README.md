# Vídeo 6: A grande ameaça do Terrível Consertador (Amazing Spider-Man 2)

Motion comic vertical (1080x1920, 30 fps, 1min16) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em 48 cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `cuts.py`, `cut.py`, `post.py`, `clean.py`, `export.py`, `plates.py`: tratamento, recorte, correções e cenários limpos.
- `src/rig.js`, `kit.js`, `scenes.js`, `render.js`: movimento, objetos de cena e render. Novidade: `wide(..., {js})` deforma o próprio quadro (cabeças, mãos, fogo) sem recorte.
- `src/music.py`, `sfx.py`: trilha (ficção científica anos 60, teremim e surf) e efeitos; `check.py`: confere fala, legenda e volume; `rev.py`: folha de conferência.

- `src/extlib.py`, `ext.py`: continuam o cenário de cada quadro até o teto (paredes, vigas, janelas, canos, máquinas, fumaça); `cabelo.py`: refaz o topo do cabelo do professor.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
