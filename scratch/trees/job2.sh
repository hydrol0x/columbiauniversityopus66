. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
run() { ( cd $1; export LP_NUM_THREADS=3; [ "$3" = n ] && export NOTREES=1; mkdir -p $T/tt_$2$3; timeout 75 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/tris.txt $T/tt_$2$3 --size 640 360 --frames 1 2>&1 | grep instanced > $T/tris_$2$3.log ); }
W=$PWD; date; run $T/frozen b a; run $T/frozen b n; run $W a a; run $W a n; date; wc -l $T/tris_*.log
