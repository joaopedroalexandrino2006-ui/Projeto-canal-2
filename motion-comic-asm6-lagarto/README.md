# Vídeo 11: Homem-Aranha vs Lagarto (Amazing Spider-Man 6)

Motion comic vertical (1080x1920, 30 fps, 1min23) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em 60 cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `clean.py`, `plates.py`: tratamento, recorte dos quadros e limpeza dos balões.
- `src/extlib.py`, `ext.py`: continuam o cenário até o teto (copas, musgo, pedra, laboratório, teia) e recuperam o traço original atrás dos balões; a corda de teia usa a textura do próprio quadro. `rex.sh` refaz os quadros pedidos.
- `src/scenes.js`, `kit.js`, `rig.js`, `render.js`: movimento, objetos de cena e render (`go.sh`).
- `src/music.py`, `sfx.py`: trilha (blues do pântano com slide e gaita, riff pesado do Lagarto, rockabilly do Aranha) e efeitos.
- Conferência: `check.py` (fala, legenda e volume), `bordas.js` (borda descoberta), `dano.py` (quadro original ao lado do tratado), `gz.py`, `vv.py`.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
