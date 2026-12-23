S=/tmp/claude-0/s/948675706019/scratchpad
xvfb-run -a ./build/morningside --shots $S/edge/t1.txt $S/edge/q --size 1280 720 --frames 6 2>&1 | grep -iE "missing|static"
