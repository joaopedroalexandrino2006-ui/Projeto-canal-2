# Vídeo 12: O Retorno do Abutre (Amazing Spider-Man 7)

Motion comic vertical (1080x1920, 30 fps, 1min23) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em 54 cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `clean.py`, `plates.py`: tratamento, recorte dos quadros e limpeza dos balões.
- `src/extlib.py`, `ext.py`: continuam o cenário até o topo (céu, prédios, forro, janelas, teia, fios do paraquedas, penas das asas) e recuperam o traço original atrás dos balões. `rex.sh` refaz os quadros pedidos.
- `src/scenes.js`, `kit.js`, `rig.js`, `render.js`: movimento, objetos de cena e render (`go.sh`).
- `src/music.py`, `sfx.py`: trilha (big band: swing de caça aérea, metais graves do Abutre, tema de voo e balada de vibrafone) e efeitos.
- Conferência: `check.py` (fala, legenda e volume), `bordas.js` (borda descoberta), `dano.py` (quadro original ao lado do tratado), `gz.py`, `vv.py`, `mv.py`, `lm.py`.

Não incluídos: páginas da HQ, narração, modelos, textura da teia (`corda.npz`) e vídeo final.
