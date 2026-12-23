# video_match
import os,time,json
p='/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json'; print(time.ctime(os.path.getmtime(p)),{k:json.load(open(p))[k] for k in ('304','1616')}); print(time.ctime())
