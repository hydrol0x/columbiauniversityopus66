# mont.sh TAG: film | ours, whole pictures, for a list of views
cd /tmp/claude-0/s/948675706019/scratchpad/edging
i=0; for q in 1304 1332 1336 1706 312 394 402 1232 432 522 1850 1878; do python3 comp.py mm_$q.jpg tour:$q 1920 1400 3000 1500 $1; done
