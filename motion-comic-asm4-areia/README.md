# Vídeo 8: Homem-Aranha vs Homem-Areia (Amazing Spider-Man 4)

Motion comic vertical (1080x1920, 30 fps, 1min09) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em 45 cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `cuts.py`, `cut.py`, `post.py`, `clean.py`, `export.py`, `plates.py`: tratamento, recorte e cenários limpos.
- `src/extlib.py`, `ext.py`: continuam o cenário dos 42 quadros até o teto e recuperam o traço original atrás dos balões (`exta.sh` roda tudo em 4 processos); `snap.py`: iguala o tom dos remendos.
- `src/rig.js`, `kit.js`, `scenes.js`, `render.js`: movimento, objetos de cena e render (`go.sh`); `st.sh`: folhas de quadros.
- `src/music.py`, `sfx.py`: trilha (faroeste com escala árabe, rockabilly na escola) e efeitos; `check.py`: confere fala, legenda e volume; `rev.py`: folha de conferência.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
