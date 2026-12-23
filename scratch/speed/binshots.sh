#!/bin/bash
# binshots.sh BIN NAME: the views drawn by a kept program
export __GL_SHADER_DISK_CACHE_PATH=/dev/shm/glcache __GL_SHADER_DISK_CACHE_SIZE=3000000000 __GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1; mkdir -p /dev/shm/glcache
S=/tmp/claude-0/s/948675706019/scratchpad; D=/dev/shm/sp_$2; mkdir -p $D; touch /dev/shm/mark_$2
LOSSLESS=1 xvfb-run -a ./build/bin_$1 --assets /dev/shm/bin_$1 --shots ${VIEWS:-$S/speed/views.txt} $D --size 1920 1080 --frames 16 > /dev/shm/shots_$2.log 2>&1 || { tail -5 /dev/shm/shots_$2.log; echo "$2: PROGRAM FAILED"; exit 1; }
if grep -iE "error|undecl|incompat|missing" /dev/shm/shots_$2.log | head -8 | grep .; then echo "$2: ERRORS, pictures not valid"; exit 1; fi; echo "$2: $(find $D -name '*.png' -newer /dev/shm/mark_$2 | wc -l) new pictures"
