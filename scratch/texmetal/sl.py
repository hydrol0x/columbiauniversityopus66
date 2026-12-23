import sys; sys.path.insert(0,'tools'); import cook_walls as W,numpy as np,cv2
W.SCAN='/tmp/claude-0/s/948675706019/scratchpad/walls/src'; n='th_roof_slates_003'
H=W.integrate(W.rd(n,'normal',4096),420); c=W.lin(W.rd(n,'basecolor',4096)); print(H.std(),H.min(),H.max())
np.save('/tmp/claude-0/s/948675706019/scratchpad/texmetal/slH.npy',H.astype(np.float16))
g=np.clip((H-np.percentile(H,2))/(np.percentile(H,98)-np.percentile(H,2)),0,1); a=(g[1000:2000,1000:2400]*255).astype(np.uint8); b=(W.srgb(c[1000:2000,1000:2400])*255).astype(np.uint8)[...,::-1]
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/texmetal/sl.jpg',np.vstack([cv2.cvtColor(a,cv2.COLOR_GRAY2BGR),b]))
