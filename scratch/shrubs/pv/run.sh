# run.sh NAME W H cam... lod < plants
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a; n=$1; shift; $S/shrubs/pv/preview $S/shrubs/$n.ppm "$@" 2>&1 | grep -v "^shrubs"; python3 -c "
import cv2; i=cv2.imread('$S/shrubs/$n.ppm'); cv2.imwrite('$S/shrubs/$n.jpg',i)"; rm $S/shrubs/$n.ppm
