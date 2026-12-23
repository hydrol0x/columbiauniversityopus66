#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; ./build/morningside --gaps > $S/texglass/gaps_$1.txt 2> $S/texglass/gaps_$1.err; tail -1 $S/texglass/gaps_$1.err; head -40 $S/texglass/gaps_$1.txt | cut -c1-90
