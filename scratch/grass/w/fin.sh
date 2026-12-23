G=/tmp/claude-0/s/948675706019/scratchpad/grass/w; X() { xvfb-run -a -s "-screen 0 1280x800x24" "$@"; }
X ./build/morningside --tex 1024 --shots $G/film.txt $G/film --size 960 540 --frames 12
X ./build/morningside --tex 512 --shots $G/motion.txt $G/mo --size 640 360 --frames -1
for g in 1 0; do X env GRASS=$g PASSTIME=1 ./build/morningside --tex 1024 --shots $G/abc.txt $G/abc$g --size 1280 720 --frames 24 > $G/abc$g.log 2>&1; done
python3 tools/video_match.py colour 420 446 684 910 1306 1444 1456 1800 2264 332 418 > $G/colour.txt
./build/morningside --walk tests/walks.txt > $G/walk.log 2>&1; tail -1 $G/walk.log
