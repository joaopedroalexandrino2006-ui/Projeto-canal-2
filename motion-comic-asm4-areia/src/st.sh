# folhas de quadros: bash src/st.sh prefixo fracoes
for q in 0 1 2 3;do a=$((q*12));b=$((a+12));[ $q = 3 ]&&b=45; CO=6 N=1 SW=420 node src/render.js still grid/$1$q.png all:$a:$b ${@:2} & done;wait
