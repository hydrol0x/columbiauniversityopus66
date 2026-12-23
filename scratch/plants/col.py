# col.py TAG VIEW,x0,y0,x1,y1[:x0,y0,x1,y1 ours] ...: mean linear colours x1000, film and ours
import sys,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/plants/r/'
def m(t,n,b): i=cv2.imread(D+t+'/'+n)[b[1]:b[3],b[0]:b[2],::-1].astype(float)/255; l=np.where(i<.04045,i/12.92,((i+.055)/1.055)**2.4).mean((0,1))*1000; return '%4.0f %4.0f %4.0f  g/r %.2f b/g %.2f  sd %.0f'%(*l,l[1]/l[0],l[2]/l[1],i[...,1].std()*255)
for q in sys.argv[2:]:
    a,*o=q.split('/'); v,*b=a.split(','); f,s=v.split(':'); n=f'{f}_{int(s)//2*2:04d}.jpg'; b=[*map(int,b)]; o=[*map(int,o[0].split(','))] if o else b
    print(q,'\n  film',m('film',n,b),'\n  ours',m(sys.argv[1],n,o))
