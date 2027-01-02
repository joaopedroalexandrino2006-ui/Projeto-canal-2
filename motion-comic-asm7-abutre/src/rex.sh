# refaz os quadros dados, a partir das placas limpas
for k in $@;do cp base/P$k.png assets/;done
i=0;for q in 0 1 2 3;do L=$(echo $@|tr ' ' '\n'|awk "NR%4==$q"); [ -n "$L" ] && python3 src/ext.py $L & done;wait
