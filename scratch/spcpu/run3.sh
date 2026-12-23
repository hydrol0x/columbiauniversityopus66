S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; $S/spcpu/rv.sh lod; grep -h "^static" /dev/shm/sc_lod/log
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_lod $S/spcpu/cmp.jpg 8 | grep -v "mean 0.000"
