#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd $S/bakewt; cmake -S . -B build -G Ninja > /dev/null; SLOT_HELD=1 ninja -C build 2>&1 | tail -1
time nice -n 6 xvfb-run -a ./build/morningside --bake all 2>&1 | tail -4
