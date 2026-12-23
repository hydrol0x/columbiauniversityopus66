xvfb-run -a ./build/morningside --shots /tmp/claude-0/s/948675706019/scratchpad/edge/t1.txt /tmp/x9 --size 64 36 --frames 1 2>&1 | grep -iE "proto|static" | head -5
