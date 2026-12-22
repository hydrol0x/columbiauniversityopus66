#!/bin/bash
# shot.sh OUTPREFIX SHOTFILE W H FRAMES
export LP_NUM_THREADS=6; ./build/morningside --tex 2048 --shots $2 $1 --size $3 $4 --frames $5 2>&1 | grep -E "error|ERROR|corners" | head
