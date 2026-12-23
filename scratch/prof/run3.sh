cd /home/user/columbiauniversityopus66; S=/tmp/claude-0/s/948675706019/scratchpad; export PASSTIME=1 LP_NUM_THREADS=2
for sz in "160 90" "640 360" "1280 720"; do echo "== $sz"; xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/prof/five.txt $S/prof --size $sz --frames 8 | grep ms | cut -c1-40; done
DRAWSTATS=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/prof/one.txt $S/prof --size 640 360 --frames 1 | tail -40 | cut -c1-200
