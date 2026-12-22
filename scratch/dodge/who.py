import json,glob,math
seen={}
for f in glob.glob('/home/user/columbiauniversityopus66/.claude/worktrees/*/poses_mine.json')+['/tmp/claude-0/s/948675706019/scratchpad/poses.json']:
    for s,p in json.load(open(f)).items(): seen.setdefault(float(s),p)
print(len(seen))
for s in sorted(seen):
    x,y,z,yaw=seen[s][:4]
    if y<-70: continue
    best=None
    for tx in (-115,-100,-86,-70,-57):
        a=math.degrees(math.atan2(-71.5-y,tx-x)); d=(a-yaw+180)%360-180
        if abs(d)<46 and math.hypot(tx-x,-71.5-y)<140: best=(tx,round(d),round(math.hypot(tx-x,-71.5-y)))
    if best: print(s,[round(v) for v in seen[s][:4]],best)
