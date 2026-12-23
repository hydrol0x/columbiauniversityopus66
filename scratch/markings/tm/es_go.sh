ES=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $1 $2 --size 960 540 --frames 4 2>&1 | grep -iE "error|warn|fail|markings" | head
