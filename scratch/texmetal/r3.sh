S=/tmp/claude-0/s/948675706019/scratchpad; export SLOT=$S/slot
$SLOT ninja -C build 2>&1 | tail -1
$SLOT xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 2048 --shots $S/texmetal/n3.txt $S/texmetal/n3 --size 1280 720 --frames 16 2>&1 | grep -i "error\|hamcop"; cd $S/texmetal/n3; python3 ../grid.py ../g17.jpg 3 $(ls *.jpg)
