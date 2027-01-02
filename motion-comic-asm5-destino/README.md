# Vídeo 10: Homem-Aranha vs Doutor Destino (Amazing Spider-Man 5)

Motion comic vertical (1080x1920, 30 fps, 1min28) em que as cenas acontecem dentro dos próprios quadros da HQ.

- `src/script.py`: roteiro em 56 cenas e legendas, sincronizado com `asr.json` (gera `timeline.json`).
- `src/upscale.py`, `panels.py`, `cuts.py`, `chave.py`, `cut.py`, `post.py`, `clean.py`, `export.py`, `plates.py`: tratamento, recorte e cenários limpos.
- `src/extlib.py`, `ext.py`: continuam o cenário dos quadros até o teto e recuperam o traço original atrás dos balões (`exta.sh` roda tudo em 4 processos); `snap.py`: iguala o tom dos remendos.
- `src/rig.js`, `kit.js`, `scenes.js`, `render.js`: movimento, objetos de cena e render (`go.sh`); `st.sh`: folhas de quadros.
- `src/music.py`, `sfx.py`: trilha (marcha de órgão, coro e cravo para o Destino, ska-punk para o Aranha, fagote nas pegadinhas) e efeitos; `check.py`: confere fala, legenda e volume; `rev.py`: folha de conferência.
- `src/corta.py`: encurta só as pausas da narração; `caixa.py`: recorte das esferas; `bordas.js`: acha borda descoberta em cada cena; `vz.py`: confere a parte de cima dos cenários.

Não incluídos: páginas da HQ, narração, modelos e vídeo final.
