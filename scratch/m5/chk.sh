M=/tmp/claude-0/s/948675706019/scratchpad/m5
ninja -C build 2>&1 | grep -E "error|FAILED"
shot(){ xvfb-run -a ./build/morningside --shots $M/$1 $M/$2 --size 1512 900 --frames 64 --scale 1 > $M/$2.log 2>&1; }
shot E.txt Enew; shot D.txt D1; DETAIL=3 shot D.txt D3; echo done
