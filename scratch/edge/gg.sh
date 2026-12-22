#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; ./build/morningside --gaps > $S/edge/gaps.txt 2> $S/edge/gaps.err; tail -1 $S/edge/gaps.err; head -40 $S/edge/gaps.txt | cut -c1-90
