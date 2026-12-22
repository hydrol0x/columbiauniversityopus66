cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0bfdba890d5ebb32; O=/tmp/claude-0/s/948675706019/scratchpad/avcourt/mdl; P=/tmp/claude-0/s/948675706019/scratchpad/avcourt/pv
f() { blender -b --python tools/blender/$1.py -- $O ${@:2} --shot $P 2>&1 | grep -E "MODEL|Error|error|line|Trace" ; }
[ -n "$FW" ] && f b_fayerweather $FW; [ -n "$SC" ] && f b_schermerhorn $SC; [ -n "$AV" ] && f b_avery $AV; true
