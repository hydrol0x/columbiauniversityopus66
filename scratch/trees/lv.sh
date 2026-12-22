. /tmp/claude-0/s/948675706019/scratchpad/trees/e.sh
mkdir -p $T/lf4; xvfb-run -a -s '-screen 0 1280x800x24' ./build/morningside --tex 1024 --shots $T/leaf4.txt $T/lf4 --size 1280 720 --frames 12 2>&1 | grep -i -E "tris,|error|fail"
