. /tmp/claude-0/s/948675706019/scratchpad/northplaza/env.sh
bash $N/cook.sh > $N/cook.txt 2>&1
cd $WT; timeout 400 python3 tools/video_match.py rank $N/rk2 476 480 484 488 498 508 512 516 518 522 528 536 564 576 660 > $N/rk2.txt 2>&1
