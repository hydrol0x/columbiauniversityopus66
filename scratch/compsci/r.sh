#!/bin/bash
# r.sh OUT VIEW U V W H : film | ours, retries a flaky send. (runs video_match through fx.py)
S=/tmp/claude-0/s/948675706019/scratchpad; for k in 1 2 3; do $S/slot python3 $S/compsci/fx.py crop "$@" > $S/compsci/r.log 2>&1 && exit 0; sleep 6; done; tail -4 $S/compsci/r.log
