. /tmp/claude-0/s/948675706019/scratchpad/northplaza/env.sh; cd $1; F="${@:3}"
[ "$2" = bfB ] && F="476 488 532 556 584"
case $2 in af*) cd $N/after;; esac
timeout 330 python3 tools/video_match.py rank $N/$2 $F > $N/$2.txt 2>&1
