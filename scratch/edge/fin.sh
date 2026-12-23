S=/tmp/claude-0/s/948675706019/scratchpad; rm -f $S/edge/fin/*; mkdir -p $S/edge/fin; xvfb-run -a ./build/morningside --shots $S/edge/fin.txt $S/edge/fin --size 1920 1080 --frames 40
