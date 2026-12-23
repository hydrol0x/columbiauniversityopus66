S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; for w in 8; do LODWIDE=$w $S/spcpu/rv.sh lod; grep -h "^static" /dev/shm/sc_lod/log
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_lod $S/spcpu/cmp$w.jpg 6 | grep -v "mean 0.00"; done
