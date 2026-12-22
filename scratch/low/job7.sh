. /tmp/claude-0/s/948675706019/scratchpad/low/e.sh
ninja -C build 2>&1 | tail -1; mkdir -p $L/r7 $L/r7n
for d in r7 r7n; do [ $d = r7n ] && export NOOCCLUDE=1; OCCMAP=$L/occ4.ppm xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $L/v9.txt $L/$d --size 1280 720 --frames 2 2>&1 | grep "tris\|occl" | tail -6; done; unset NOOCCLUDE
./build/morningside --walk tests/walks.txt 2>&1 | grep -c " ok "; ./build/morningside --walk tests/walks.txt 2>&1 | tail -1
