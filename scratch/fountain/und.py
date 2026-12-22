import sys,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as f
for q in sys.argv[1:]:
    a,s=f.view(q); cv2.imwrite(f'/tmp/claude-0/s/948675706019/scratchpad/fountain/u_{a}_{s}.jpg',f.film(a,s),[1,93]); print(q,f.poses(a).get(s))
