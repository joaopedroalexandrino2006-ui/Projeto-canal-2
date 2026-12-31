# folhas de contato em paralelo: shots.sh <largura> <frac...>
W=$1; shift; IDS=$(python3 -c "
import json,sys
S=json.load(open('timeline.json'))['scenes']
print(' '.join(f\"{s['id']}:{s['d']*float(f):.2f}\" for s in S for f in sys.argv[1:]))" $@); set -- $IDS; N=$(( ($#+3)/4 )); for j in 0 1 2 3; do A=("${@:$((j*N+1)):$N}"); SW=$W node src/render.js still grid/z$j.png "${A[@]}" & done; wait
