import sys,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
v=sys.argv[1]; f,s=v.split(':'); F.lens(f); i=cv2.resize(F.film(f,int(s)),(3840,2160)); r=cv2.resize(cv2.imread(S+f'butler4k/o/{f}_{s}.jpg'),(3840,2160))
for a in sys.argv[2:]:
    n,x,y,w,h=a.split(','); x,y,w,h=map(int,(x,y,w,h)); p=[np.median(q[y:y+h,x:x+w].reshape(-1,3),0)[::-1] for q in (i,r)]; print(f'{n:10s} film {p[0].astype(int)} r/b {p[0][0]/p[0][2]:.2f}   ours {p[1].astype(int)} r/b {p[1][0]/p[1][2]:.2f}  ratio {np.round(p[0]/p[1],2)}')
