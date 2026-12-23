#!/bin/bash
# before | after of the same shots: shot2.sh SHOTFILE OUTDIR W H
export LP_NUM_THREADS=6; mkdir -p $2; NOCORNERS=1 ./build/morningside --tex 2048 --shots $1 $2/o --size $3 $4 --frames 14 2>&1 | grep -E "error|ERROR" & ./build/morningside --tex 2048 --shots $1 $2/n --size $3 $4 --frames 14 2>&1 | grep -E "error|ERROR|corners"; wait
