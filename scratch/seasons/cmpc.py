import json,subprocess
S='/tmp/claude-0/s/948675706019/scratchpad/'; o=json.load(open(S+'seasons/crowns.json')); F=json.load(open('assets/world/features.json'))['trees']
r=subprocess.run([S+'seasons/dump'],input='\n'.join('%d\t%f\t%f\t%f\t%s'%(q,t[0],t[1],t[2],t[3]) for q,t in enumerate(F))+'\n',capture_output=True,text=True).stdout
D={int(l.split()[0]):l.split()[1:] for l in r.split('\n') if l}; json.dump(D,open(S+'seasons/ours.json','w'))
for q in list(range(89,201)):
    t=F[q]; c=o.get(str(q)); d=D[q]; print('%4d (%.1f,%.1f) %-32s ours %-9s h %4s R %4s base %3s | lidar %s'%(q,t[0],t[1],t[3][:32],d[0],d[2],d[3],d[4],'h %.1f R %.1f base %.1f off %.1f %.1f'%(c['h'],c['R'],c['base'],c['cx'],c['cy']) if c else '-'))
