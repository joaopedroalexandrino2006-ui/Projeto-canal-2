K=$(grep -o "^def e[0-9][0-9][a-h]" src/ext.py|cut -c6-); for q in 0 1 2 3;do python3 src/ext.py $(echo $K|tr ' ' '\n'|awk "NR%4==$q") & done;wait
