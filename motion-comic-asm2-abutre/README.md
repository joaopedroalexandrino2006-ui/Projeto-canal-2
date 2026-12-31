# Vídeo 5: Homem-Aranha versus o Abutre (Amazing Spider-Man 2)

Motion comic vertical (1080x1920, 30 fps, 1min15) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `cuts.py`, `cut.py`, `post.py`, `clean.py`, `export.py`, `plates.py`: tratamento, recorte, correções e cenários limpos.
- `src/rig.js`, `kit.js`, `scenes.js`, `render.js`: movimento, objetos de cena, as 45 cenas e o render.
- `src/music.py`, `sfx.py`: trilha (perseguição anos 70) e efeitos; `check.py`: confere fala, legenda e volume.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
