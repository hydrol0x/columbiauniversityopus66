# film.sh SEC ZGROUND LOD x0 y0 x1 y1 K < plants : film left, plants right, same camera, cropped
S=/tmp/claude-0/s/948675706019/scratchpad; s=$1; cat > $S/shrubs/pl.txt
c=$(python3 -c "
import json; c=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a/poses_mine.json'))['$s']; print(*c[:6])")
GZ=$2 bash $S/shrubs/pv/run.sh fv$s 1280 720 $c $3 < $S/shrubs/pl.txt
cd $S/shrubs; python3 - $s $4 $5 $6 $7 $8 <<'P'
import sys; sys.path.insert(0,'.'); from grid import *
s,x0,y0,x1,y1=map(int,sys.argv[1:6]); K=float(sys.argv[6])
a=und(s)[y0:y1,x0:x1]; b=cv2.imread('fv%d.jpg'%s); m=(b.astype(int)-np.array([0,0,0])); b=b[2*y0:2*y1,2*x0:2*x1]
a=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
cv2.imwrite('cmp%d.jpg'%s,np.vstack([a,b]) if a.shape[1]>1000 else np.hstack([a,b]))
P
