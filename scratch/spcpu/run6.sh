S=/tmp/claude-0/s/948675706019/scratchpad; head -9 $S/spcpu/views.txt > /dev/shm/v9.txt; export SHADOWKEEP=1 VIEWS=/dev/shm/v9.txt; $S/spcpu/base.sh kbase; $S/spcpu/rv.sh knew
python3 $S/spcpu/cmp.py /dev/shm/sc_kbase /dev/shm/sc_knew | tail -3; unset SHADOWKEEP; rm -rf /dev/shm/sc_kbase /dev/shm/sc_knew
export VGL_READBACK=none QUICK=1; uptime
for k in 1 2; do for b in $S/spcpu/base/build/morningside ./build/morningside; do echo $b; xvfb-run -a $b --assets $PWD --bench --size 1920 1080 2>&1 | grep -E "^GPU ms|\| [0-9.]+ [0-9.]+$|error|undecl|refused|unknown"; done; done
