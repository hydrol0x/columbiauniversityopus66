G=/tmp/claude-0/s/948675706019/scratchpad/grass/w; cmake -S . -B build > /dev/null; ninja -C build 2>&1 | grep -E "error|warning|Linking"
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 1024 --shots $G/chk.txt $G/chk --size 960 540 --frames 12 2>&1 | grep "grass:\|tris,\|rror"
./build/morningside --walk tests/walks.txt 2>&1 | tail -1
