import cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trees/'
for r in ('lbold/',''):
  for n in [l.split()[0] for l in open(T+'lodc.txt')]:
    b=[cv2.resize(cv2.cvtColor((cv2.imread(T+r+f'lb_{k}/{n}.jpg')/255).astype(np.float32),cv2.COLOR_BGR2LAB),(32,18),interpolation=cv2.INTER_AREA) for k in ('1','1.25')]; d=np.sqrt(((b[0]-b[1])**2).sum(-1)); print(r or 'now',n,'mean %.2f p98 %.1f max %.1f'%(d.mean(),np.percentile(d,98),d.max()))
f=lambda r,n,x,y:cv2.resize(cv2.imread(T+r+'lb_1/%s.jpg'%n)[y:y+360,x:x+480],(960,720),interpolation=cv2.INTER_CUBIC)
cv2.imwrite(T+'g1.jpg',np.vstack([np.hstack([f(r,'clear_52',240,120) for r in ('lbold/','')]),np.hstack([f(r,'clear_1428',300,120) for r in ('lbold/','')]),np.hstack([f(r,'clear_434',500,100) for r in ('lbold/','')])]))
