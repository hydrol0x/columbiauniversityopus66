S=/tmp/claude-0/s/948675706019/scratchpad; xvfb-run -a ./build/morningside --tex 1024 --shots $S/edge/cath.txt $S/edge/m4c --size 1000 666 --frames 6 2>&1 | grep -iE 'error|undecl|fail|no proto'
