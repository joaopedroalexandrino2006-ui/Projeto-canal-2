# render completo em 4 filas
cd "$(dirname "$0")/.."; rm -f seg/done
for q in 0 1 2 3;do (for i in $(seq $q 4 23);do n=$(printf %02d $i);node src/render.js seq $((2040*i/24)) $((2040*(i+1)/24)) seg/$n.mp4 >seg/$n.log 2>&1||echo FAIL $n;echo ok $n;done)& done;wait;touch seg/done
