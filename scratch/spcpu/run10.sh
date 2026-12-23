S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; xvfb-run -a ./build/morningside --walk tests/walks.txt 2>&1 | tail -1
export VGL_READBACK=none QUICK=1; uptime
for k in 1 2 3; do for b in $S/spcpu/base/build/morningside ./build/morningside; do echo "== $b"; xvfb-run -a $b --assets $PWD --bench --size 1920 1080 2>&1 | grep -E "\| [0-9.]+ [0-9.]+$|error|undecl|refused|unknown"; done; done > $S/spcpu/bench8.txt; uptime
