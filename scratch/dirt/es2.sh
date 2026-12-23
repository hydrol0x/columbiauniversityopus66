#!/bin/bash
# es2.sh LIST: GLSL ES check, whole messages; second: the same with the shaders of plain mrg
ES=1 xvfb-run -a ./build/morningside --shots $1 /tmp/dirtes --size 640 400 --frames 2 2>&1 | grep -B4 -A2 -iE "error|static \+" | head -30 | cut -c1-300
