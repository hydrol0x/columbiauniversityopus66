#!/bin/bash
# quick.sh N : N pairs of short timings without / with weathering, every pass on the full picture, to quick.log
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-abe7721b2ac920149; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh
timeout 1700 $S/r bash -c 'for i in $(seq '$1'); do for d in 1 0; do if [ $d = 1 ]; then export NOWEATHER=1; else unset NOWEATHER; fi; echo "== NOWEATHER=$d"; QUICK=40 xvfb-run -a -s "-screen 0 1920x1080x24" ./build/morningside --tex 1024 --bench --size 1920 1080 2>&1 | sed -n "/^GPU ms/,\$p"; done; done' > $S/weather/quick.log 2>&1; grep -c "== NOW" $S/weather/quick.log
