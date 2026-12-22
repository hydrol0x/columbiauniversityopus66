. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
[ build/morningside -nt src/main.cpp ] || ninja -C build | tail -1
FRAMES=5 python3 $S/reshoot.py $S/texstone/shots $@
