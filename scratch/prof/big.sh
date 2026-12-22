cd /home/user/columbiauniversityopus66; S=/tmp/claude-0/s/948675706019/scratchpad; python3 - <<'P'
import json
K=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); 
with open('/tmp/claude-0/s/948675706019/scratchpad/prof/many.txt','w') as f:
    for s in ('42','154','300','480','560','640','720','912','1136','1360','1504','1600','1744','1880','2100','2196','2260','2344'):
        if s in K: c=K[s]; f.write(f'm{s} overcast {c[0]} {c[1]} {c[2]} {c[3]} {c[4]} {c[5]} {c[6] if len(c)>6 else 0}\n')
P
DRAWSTATS=1 xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/prof/many.txt $S/prof --size 160 90 --frames 1 | grep -E " lod |instanced" 
