. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
date; timeout 230 python3 tools/cook_world.py $S/raw assets/world 2>&1 | grep trees; date
[ build/morningside -nt src/trees.cpp ] || { echo 'build older than source, cook only'; exit 0; }
mkdir -p $T/lf2; LP_NUM_THREADS=3 timeout 75 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $T/leaf2.txt $T/lf2 --size 960 540 --frames 2 2>&1 | grep -i -E "tris|error|fail"; date
L=$((245-SECONDS)); [ $L -gt 25 ] && timeout $L python3 $T/pairs.py after28 -f 2 -t 256 528 370 350 362 20 36 40 188 204 276 308 312 328 374 418; date
