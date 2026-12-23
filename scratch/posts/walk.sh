S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c
for k in $(seq 1 60); do [ -f $S/posts/build_ok ] && break; sleep 4; done
[ -f $S/posts/build_ok ] || { echo "build not finished"; exit 3; }
timeout 500 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --walk tests/walks.txt > $S/posts/walk.log 2>&1; echo "rc $?"; tail -5 $S/posts/walk.log
