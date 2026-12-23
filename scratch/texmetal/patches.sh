#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; export REPO=$PWD; Q=144,152,236,254,256,260,264,276,286,308,446,910,912,930,984,992
for m in ${@:-SLATE COPPER VERDIGRIS BRONZE}; do echo "== $m"; for k in b:fsub a:shots; do FULL=$S/texmetal/${k#*:}/ python3 $S/patch.py $m $S/texmetal/p${k%%:*}_$m.jpg 6 $Q 2>&1 | grep -E "ratio|usable|^s" | cut -c1-330 | tail -${T:-1}; done; done
