cd $1 && xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex 2048 --shots /tmp/claude-0/s/948675706019/scratchpad/texpaving/mv.txt $2 --size 1280 720 --frames -1 2>&1 | tail -1
