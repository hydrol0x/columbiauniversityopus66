S=/tmp/claude-0/s/948675706019/scratchpad
$S/speed/keep.sh m && cat /dev/shm/ninja.log | grep -c warning; date -u
$S/edge/es.sh; echo es done; date -u
xvfb-run -a ./build/morningside --walk tests/walks.txt 2>&1 | tail -4; date -u
$S/speed/binshots.sh m m
