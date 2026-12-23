S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; $S/spcpu/base.sh base; $S/spcpu/rv.sh new
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_new $S/spcpu/cmp.jpg 4 | grep -v "mean 0.000"
grep -h "instanced tris" /dev/shm/sc_base/log | head -3;  grep -h "instanced tris" /dev/shm/sc_new/log | head -3
