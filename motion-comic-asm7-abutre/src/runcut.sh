for i in 0 1;do nohup python3 src/cut.py $i/2 2 > c$i.log 2>&1 & done
