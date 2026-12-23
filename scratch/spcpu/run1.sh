S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; $S/spcpu/base.sh base; NOLOD=1 $S/spcpu/rv.sh plain; $S/spcpu/rv.sh lod; grep -h "^static\|coarser" /dev/shm/sc_plain/log /dev/shm/sc_lod/log
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_plain | tail -1; python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_lod $S/spcpu/cmp.jpg 8
