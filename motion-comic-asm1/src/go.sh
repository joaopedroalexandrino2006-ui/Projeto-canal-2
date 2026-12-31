F=$1; mkdir -p seg; rm -f seg/*; K=24
seq 0 $((K-1)) | xargs -P4 -I{} sh -c 'i={}; n=$(printf %02d $i); node src/render.js seq $(('$F'*i/'$K')) $(('$F'*(i+1)/'$K')) seg/$n.mp4 > seg/$n.log 2>&1 || echo FAIL $n'
echo ok > seg/done
