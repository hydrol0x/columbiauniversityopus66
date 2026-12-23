#!/bin/bash
export VGL_READBACK=none SILTAB=1; xvfb-run -a ./build/morningside_ab --bench --size 1920 1080 > /tmp/dirt_ab.txt 2>&1; echo "exit $?"; grep -E "^SILT|rror" /tmp/dirt_ab.txt || tail -5 /tmp/dirt_ab.txt | cut -c1-300
