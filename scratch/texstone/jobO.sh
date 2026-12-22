. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
[ build/morningside -nt src/main.cpp ] || ninja -C build | tail -1
mkdir -p $S/texstone/clold; cd $S/texstone/oldroot; MORNINGSIDE_CACHE=$REPO/assets/cache xvfb-run -a -s "-screen 0 1280x800x24" $REPO/build/morningside --tex 2048 --shots $S/texstone/clo.txt $S/texstone/clold --size 1280 720 --frames 8
