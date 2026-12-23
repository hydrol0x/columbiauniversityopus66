#!/bin/bash
# edges for close.py (morningside)
EDGEDUMP=/tmp/claude-0/s/948675706019/scratchpad/softedge/edges.bin ./build/morningside --walk tests/walks.txt 2>&1 | tail -1
