. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
cd $T/now; date; R=$T/now timeout 185 python3 $T/pairs.py after28 -f 2 -t 256 370 350 362 20 36 40 188 204 276 308 312 328 374 418; date
LP_NUM_THREADS=4 timeout 70 xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 256 --shots $T/leaf2.txt $T/lf2 --size 800 450 --frames 2 2>&1 | grep -i -E "clear_|error|fail"; date
