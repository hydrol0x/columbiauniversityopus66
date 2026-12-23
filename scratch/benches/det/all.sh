#!/bin/bash
# morningside films
D=/tmp/claude-0/s/948675706019/scratchpad/benches/det
for f in feb21 kid oct23; do python3 $D/det.py $f 2 $D/$f.json | tail -1; done; for f in alumni drone1 drone2; do python3 $D/det.py $f 1 $D/$f.json | tail -1; done
