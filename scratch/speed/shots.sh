#!/bin/bash
# shots.sh NAME: build, then the views, 1920x1080, 16 frames, lossless, into /dev/shm/sp_NAME; stops at the first error
export __GL_SHADER_DISK_CACHE_PATH=/dev/shm/glcache __GL_SHADER_DISK_CACHE_SIZE=3000000000 __GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1; mkdir -p /dev/shm/glcache
S=/tmp/claude-0/s/948675706019/scratchpad; D=/dev/shm/sp_$1; mkdir -p $D
cmake -S . -B build >/dev/null; ninja -C build > /dev/shm/ninja.log 2>&1 || { grep -E "error" /dev/shm/ninja.log | head; echo "$1: BUILD FAILED, nothing drawn"; exit 1; }
LOSSLESS=1 xvfb-run -a ./build/morningside --shots ${VIEWS:-$S/speed/views.txt} $D --size 1920 1080 --frames 16 > /dev/shm/shots.log 2>&1 || { tail -5 /dev/shm/shots.log; echo "$1: PROGRAM FAILED"; exit 1; }
if grep -iE "error|undecl|incompat|missing" /dev/shm/shots.log | head -8 | grep .; then echo "$1: ERRORS, pictures not valid"; exit 1; fi; echo "$1: $(find $D -name '*.png' -newer /dev/shm/ninja.log | wc -l) new pictures; $(grep 'gpu setup' /dev/shm/shots.log)"
