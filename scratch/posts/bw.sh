# build, then the walk test, in one turn of the light lane
S=/tmp/claude-0/s/948675706019/scratchpad/posts; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; rm -f $S/build_ok
cmake -S . -B build -G Ninja > $S/cm.log 2>&1 && timeout 1200 ninja -C build > $S/nj.log 2>&1 && touch $S/build_ok || { grep -E "error|FAILED" $S/nj.log | head; exit 2; }
tail -1 $S/nj.log; timeout 500 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt > $S/walk.log 2>&1; echo "walk rc $?"; tail -5 $S/walk.log
