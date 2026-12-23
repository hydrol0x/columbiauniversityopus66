# draws with morningside through tools/video_match.py
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6
F=/tmp/claude-0/s/948675706019/scratchpad/texstreetj/f
while read n v u w m; do [ -n "$1" ] && [[ " $* " != *" $n "* ]] && continue; python3 /tmp/claude-0/s/948675706019/scratchpad/film.py flat $F/$n.jpg $v $u $w $m $(python3 -c "print($m*1000/900)") 2>&1 | tail -1; done < $F/list.txt
