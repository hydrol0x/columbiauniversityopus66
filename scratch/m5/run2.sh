S=/tmp/claude-0/s/948675706019/scratchpad
$S/r --r-light ninja -C build 2>&1 | grep -E "error|FAILED"
$S/r xvfb-run -a ./build/morningside --shots $S/m5/R.txt $S/m5/R --size 3024 1800 --frames 48 > $S/m5/R.log 2>&1
for v in "" "--scale 1"; do $S/r env QUICK=24 xvfb-run -a ./build/morningside --bench --size 3024 1800 $v > "$S/m5/B$v.log" 2>&1; done
$S/r env QUICK=24 WHOLE=1 xvfb-run -a ./build/morningside --bench --size 3024 1800 --scale 1 > "$S/m5/Bwhole.log" 2>&1
