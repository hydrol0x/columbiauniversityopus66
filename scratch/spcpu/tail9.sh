S=/tmp/claude-0/s/948675706019/scratchpad; export VIEWS=$S/spcpu/v12.txt; $S/spcpu/b.sh || exit 1; $S/spcpu/base.sh base; PASSTIME=1 $S/spcpu/rv.sh new
python3 $S/spcpu/cmp.py /dev/shm/sc_base /dev/shm/sc_new $S/spcpu/cmp.jpg 1 | grep average; grep -E "MB \(most|corners|gpu setup" /dev/shm/sc_new/log | head -14; rm -rf /dev/shm/sc_base /dev/shm/sc_new
for b in ./build/morningside $S/spcpu/base/build/morningside; do python3 $S/spcpu/rsswatch.py 80 xvfb-run -a -s '-screen 0 1920x1080x24' $b --assets $PWD --size 1600 900 2>&1 | tail -1; done
