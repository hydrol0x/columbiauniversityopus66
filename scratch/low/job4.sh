. /tmp/claude-0/s/948675706019/scratchpad/low/e.sh
ninja -C build 2>&1 | tail -1; ./build/morningside --walk tests/walks.txt 2>&1 | tail -45; echo ==== mine; ./build/morningside --walk $L/walks.txt 2>&1 | tail -8
