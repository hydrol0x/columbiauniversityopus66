#!/bin/bash
# keep.sh NAME: build the tree and keep program (build/bin_NAME) and shaders (/dev/shm/bin_NAME)
cmake -S . -B build >/dev/null; ninja -C build > /dev/shm/ninja.log 2>&1 || { grep -E "error" /dev/shm/ninja.log | head; echo "$1: BUILD FAILED, not kept"; exit 1; }
D=/dev/shm/bin_$1; mkdir -p $D/shaders; cp build/morningside build/bin_$1; cp shaders/* $D/shaders/; ln -sfn $PWD/assets $D/assets; echo kept $1
