. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
[ build/morningside -nt src/main.cpp ] || ninja -C build | tail -1
mkdir -p $S/texstone/$1; xvfb-run -a -s "-screen 0 1280x800x24" ${3:-./build/morningside} --tex 2048 --shots $S/texstone/$2 $S/texstone/$1 --size 1280 720 --frames 8
