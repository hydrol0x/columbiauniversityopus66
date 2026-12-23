import sys; sys.path.insert(0,'tools'); import cook_shrubs as c, numpy as np, cv2
o=[]
for t in (c.yew(2,0),c.yew(7,1)):
    q,a=c.tile(t); q=c.soften(q); o.append(np.clip(q*a[...,None]+.03*(1-a[...,None]),0,1)); print(round(float(a.mean()),2))
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/shrubs/k/tile.png',(np.hstack(o)[...,::-1]*255).astype(np.uint8))
