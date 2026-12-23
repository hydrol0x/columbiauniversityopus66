. /tmp/claude-0/s/948675706019/scratchpad/low/e.sh
ninja -C build 2>&1 | tail -2; mkdir -p $L/$2
OCCMAP=$L/occ2.ppm xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 512 --shots $1 $L/$2 --size ${3:-1280} ${4:-720} --frames ${5:-3} 2>&1 | grep -v "^done" | tail -8; date
