W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a938e2baeba3cbbba; S=/tmp/claude-0/s/948675706019/scratchpad; cd $W; . $S/env.sh; export POSES=$W/poses_mine.json
python3 tools/video_match.py rank $S/noco/after 500 508 516 524 528 536 2344 2346 > $S/noco/after.txt 2>&1
cat > $S/noco/dusk.txt <<'L'
corner_d dusk -131 210 38.1 -40.1 16.5 75
lobby_d dusk -84 158 48.7 144.5 11 75
bway_d dusk -137 142 40.2 57.6 14 65
in overcast -122.5 203.5 38.0 -48 8 75
yard2 overcast -66 128 48.6 156 14 70
gap overcast -96 214 37.6 -78 22 75
L
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/noco/dusk.txt $S/noco/shots --size 960 540 --frames 6 > $S/noco/dusk.log 2>&1
cd $S/noco; python3 cmp.py 526 2332 509 2348 lobby > cmp.log 2>&1
echo done > job.done
