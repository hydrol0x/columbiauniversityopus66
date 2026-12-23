#!/bin/bash
# the search for gaps needs about 12 GB: start it alone, when there is room, and keep that room free meanwhile
S=/tmp/claude-0/s/948675706019/scratchpad; exec 9>/run/lock/gaps; flock -w 500 9; echo 13 > /run/lock/reserve; trap 'echo 0 > /run/lock/reserve' EXIT
for i in $(seq 400); do a=$(awk '$1=="anon"||$1=="shmem"{s+=$2} END{print int(s/1e9)}' /sys/fs/cgroup/memory.stat); [ $a -lt 44 ] && break; sleep 1; done
./build/morningside --gaps > $S/edge/gaps.txt 2> $S/edge/gaps.err; tail -1 $S/edge/gaps.err; head -40 $S/edge/gaps.txt | cut -c1-90
