#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/mudd/env.sh
timeout 280 python3 $O/nt/tools/video_match.py rank $O/r4 588 616 584 632 590 600 536 520
