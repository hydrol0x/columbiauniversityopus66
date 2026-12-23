. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
date; timeout 300 python3 tools/cook_world.py $S/raw assets/world 2>&1 | grep -v "^ " | tail -5; date
cd $T/now; head -1 $T/leaf2.txt > $T/leaf1.txt; LP_NUM_THREADS=4 timeout 80 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/leaf1.txt $T/lf2 --size 800 450 --frames 2 2>&1 | grep -i -E "clear_|error|fail"; date
