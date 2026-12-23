M=/tmp/claude-0/s/948675706019/scratchpad/m5
ninja -C build 2>&1 | grep -E "error|FAILED"
xvfb-run -a ./build/morningside --shots $M/E.txt $M/Ehalf --size 1512 900 --frames 64 --scale .7071 > $M/Ehalf.log 2>&1
for v in "" "--scale 1"; do QUICK=24 xvfb-run -a ./build/morningside --bench --size 3024 1800 $v > "$M/F$v.log" 2>&1; done; echo done
