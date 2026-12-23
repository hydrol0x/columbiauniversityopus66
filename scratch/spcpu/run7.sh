S=/tmp/claude-0/s/948675706019/scratchpad; export VIEWS=$S/spcpu/v12.txt; [ -x build/morningside ] || $S/spcpu/b.sh || exit 1; $S/spcpu/base.sh base; $S/spcpu/rv.sh new
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_new $S/spcpu/cmp.jpg 4; rm -rf /dev/shm/sc_base /dev/shm/sc_new
export SHADOWKEEP=1; $S/spcpu/base.sh kbase; $S/spcpu/rv.sh knew; python3 $S/spcpu/cmp.py /dev/shm/sc_kbase /dev/shm/sc_knew | tail -1; rm -rf /dev/shm/sc_kbase /dev/shm/sc_knew; unset SHADOWKEEP
