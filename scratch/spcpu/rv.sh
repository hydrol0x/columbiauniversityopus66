#!/bin/bash
# rv.sh NAME [W H F]: render the 36 views of this tree, lossless, into /dev/shm/sc_NAME (environment decides the variant)
S=/tmp/claude-0/s/948675706019/scratchpad; D=/dev/shm/sc_$1; mkdir -p $D; rm -f $D/*; W=${2:-1920}; H=${3:-1080}; F=${4:-16}
LOSSLESS=1 xvfb-run -a ./build/morningside --shots ${VIEWS:-$S/spcpu/views.txt} $D --size $W $H --frames $F > $D/log 2>&1; grep -iE "error|undecl|link|missing|WARN" $D/log | head -5; grep -E "static .* instanced" $D/log | awk '{s+=$3; i+=$6; d+=$9} END {printf "sum static %.1fM instanced %.1fM draws %d over %d views\n", s/1e6, i/1e6, d, NR}'; rm -f $D/*.jpg
