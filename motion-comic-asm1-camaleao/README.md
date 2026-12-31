# Vídeo 4: Homem-Aranha versus o Camaleão (Amazing Spider-Man 1)

Motion comic vertical (1080x1920, 30 fps, 1min59) feito com o motor de `motor-movimento/`.

- `src/script.py`: roteiro em cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `cut.py`, `post.py`, `clean.py`, `export.py`, `extra.py`, `fix.py` + `limbs.py` (lentes e membros): tratamento, recorte e cenários limpos.
- `src/rig.js`, `kit.js`, `scenes.js`, `render.js`: movimento, objetos de cena, as 65 cenas e o render.
- `src/music.py`, `sfx.py`: trilha e efeitos; `check.py`: confere fala, legenda e volume.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
