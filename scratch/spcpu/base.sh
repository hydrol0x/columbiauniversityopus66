#!/bin/bash
# base.sh NAME: build the untouched sources in spcpu/base and draw the views with this tree's assets and shaders
S=/tmp/claude-0/s/948675706019/scratchpad; T=$PWD; D=/dev/shm/sc_$1; mkdir -p $D; rm -f $D/*
cd $S/spcpu/base && $S/spcpu/b.sh || exit 1; cd $T
LOSSLESS=1 xvfb-run -a $S/spcpu/base/build/morningside --assets $T --shots ${VIEWS:-$S/spcpu/views.txt} $D --size 1920 1080 --frames 16 > $D/log 2>&1; echo "exit $?"; grep -iE "error|undecl|missing" $D/log | head -5; ls $D/*.png | wc -l; grep "world built\|gpu setup" $D/log
