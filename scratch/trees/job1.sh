. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
date; python3 tools/cook_world.py $S/raw assets/world 2>&1 | grep trees; date
timeout 150 python3 $T/pairs.py new1 -f 2 -t 256 434 436 58 288 52 280 306 336 370 446 1428 2310; date
mkdir -p $T/lf; LP_NUM_THREADS=3 timeout 80 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $T/leaf4.txt $T/lf --size 960 540 --frames 2 2>&1 | tail -4; date
