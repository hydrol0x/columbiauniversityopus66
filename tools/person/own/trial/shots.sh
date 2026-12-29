#!/bin/bash
# shots.sh people|tree LIST OUT W H [more]: natively, only what stands near the place of the portraits
cd /work/face/engine; export NEARONLY=${NEAR:-0,-80,60} LOSSLESS=1; B=$1; L=$2; O=$3; W=$4; H=$5; shift 5; mkdir -p $O
exec heavy xvfb-run -a -s "-screen 0 1280x1024x24" $B/build/morningside --assets $B --city ${CITY:--2} --shots $L $O --size $W $H --frames ${FRAMES:-12} --tex 512 "$@" > $O.log 2>&1
