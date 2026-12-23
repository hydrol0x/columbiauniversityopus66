#!/bin/bash
# half.sh: the ground half dry after rain, from a private copy of the shaders
S=/tmp/claude-0/s/948675706019/scratchpad; D=$(mktemp -d /tmp/dirthalf.XXXX); ln -s "$PWD/assets" $D/assets; cp -r shaders $D/shaders; sed -i 's/#define WET uMisc.y/#define WET .5/' $D/shaders/frame.glsl
xvfb-run -a ./build/morningside --assets $D --tex 1024 --shots $S/dirt/v6.txt $S/dirt/half --size 1920 1080 --frames 14 2>&1 | grep -iE "error|missing|^[a-z_]+: "; rm -rf "$D"
