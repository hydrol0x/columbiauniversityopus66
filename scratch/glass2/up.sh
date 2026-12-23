# build here, end the old engine, start the new one: up.sh ENV=...
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a769e9501d16d1a15
$S/r bash -c "[ -d /tmp/gl2 ] && echo quit > /tmp/gl2/req0; ninja -C build 2>&1 | grep -E 'error|undefined|Linking' | head; ninja -C build > /dev/null 2>&1 || echo BUILD FAILED"
nohup $S/r python3 $S/glass2/srv.py 0 "$@" > $S/glass2/srv.log 2>&1 &
sleep 12
