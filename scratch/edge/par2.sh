S=/tmp/claude-0/s/948675706019/scratchpad
xvfb-run -a ./build/morningside --shots $S/edge/u2.txt $S/edge/u --size 1280 960 --frames 8 2>&1 | grep -iE "missing|error|static"
