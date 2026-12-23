S=/tmp/claude-0/s/948675706019/scratchpad
NOBAKE=1 xvfb-run -a ./build/morningside --shots $S/edge/u1.txt $S/edge/u --size 1280 960 --frames 8 2>&1 | grep -iE "error|bake"
