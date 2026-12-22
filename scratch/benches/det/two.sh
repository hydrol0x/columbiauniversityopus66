#!/bin/bash
# morningside films
D=/tmp/claude-0/s/948675706019/scratchpad/benches/det
for f in tour feb21 kid; do python3 $D/det.py $f 1 $D/$f.json | tail -1; done
