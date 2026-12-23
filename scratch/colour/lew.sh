S=/tmp/claude-0/s/948675706019/scratchpad; L=$(python3 -c "
import json; P=sorted(map(int,json.load(open('$S/refvid/tour.poses.json')))); print(','.join(str(k) for k in P if 2196<=k<=2276))"); echo $L; rm -rf $S/colour/g/lew; python3 $S/colour/cg.py tour $S/colour/g/lew $L 2>&1 | tail -3
