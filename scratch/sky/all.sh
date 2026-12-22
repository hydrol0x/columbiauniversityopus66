#!/bin/bash
# build, bake, shoot, sheets
S=/tmp/claude-0/s/948675706019/scratchpad; W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151; . $S/env.sh; cd $W
$S/sky/rt.sh ninja -C build 2>&1 | grep -E "error|Linking"; true; [ -n "$1" ] && for p in $1; do timeout 120 $S/sky/rt.sh ./build/morningside --bake sky_$p 2>&1 | tail -1; done
rm -rf $S/sky/after; $S/sky/rt.sh $S/sky/shoot.sh $W $S/sky/film.txt $S/sky/after 960 540 8 | head -1; date; cd $S/sky
python3 cmp.py c1.jpg 0006 0010 0016 0096 0128 0150; python3 cmp.py c2.jpg 0160 0168 0216 0228 0382 0436; python3 cmp.py c3.jpg 0800 0980 1060 1136 1168 1240; python3 cmp.py c4.jpg 1306 1336 1780 1800 1862 1894;python3 cmp.py c5.jpg 2176 2188 2198 2248 2264 2312; python3 cmp.py c6.jpg golden_S golden_N golden_R golden_B clear_S clear_N clear_R clear_B; python3 cmp.py c7.jpg dusk_S dusk_N dusk_R dusk_B summer_S summer_N summer_R summer_B
python3 cmp.py stat after $(ls before | grep -o '^[0-9]*' | sort -u) > stat_after.txt; python3 cmp.py stat before $(ls before | grep -o '^[0-9]*' | sort -u) > stat_before.txt
python3 - <<'P'
import re,numpy as np
for f in ('before','after'):
    r=[[float(x) for x in re.findall(r'-?\d+\.?\d*',l)] for l in open(f'stat_{f}.txt')]; a=np.array(r); d=np.abs(a[:,2:5]-a[:,6:9]).mean(1); g=np.abs(a[:,10:13]-a[:,13:16]).mean(1); day=a[:,0]<1000
    print(f,'sky mean abs error day %.1f evening %.1f | ground %.1f %.1f | sd film %.1f ours %.1f'%(d[day].mean(),d[~day].mean(),g[day].mean(),g[~day].mean(),np.median(a[:,5]),np.median(a[:,9])))
P
