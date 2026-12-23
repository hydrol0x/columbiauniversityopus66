import numpy as np,json,cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=S+'refvid/'
z=np.load(R+'index.npz'); out=[]
for f in ('tour','oct23','feb21','kid'):
    if f+'_s' not in z: print('no',f); continue
    P=json.load(open(R+f+'.poses.json')); X=z[f+'_x']
    for i,s in enumerate(z[f+'_s']):
        c=P.get(str(s)); 
        if c is None: continue
        q=X[i]; d=np.linalg.norm(q-np.array(c[:3]),axis=2); g=(q[...,2]<c[2]-1.2)&(q[...,2]>c[2]-2.3)&(d<7)
        out.append((g.mean(),f,int(s),c[0],c[1],c[4]))
out.sort(reverse=True)
sel=[]
for o in out:
    if sum(1 for t in sel if t[1]==o[1])>=(26 if o[1]=='tour' else 14): continue
    if o[2]>2010: continue
    if any(t[1]==o[1] and (abs(t[2]-o[2])<8 or (t[3]-o[3])**2+(t[4]-o[4])**2<100) for t in sel): continue
    sel.append(o)
for o in sel: print('%s:%d near ground %.2f at %.0f %.0f pitch %.1f'%(o[1],o[2],o[0],o[3],o[4],o[5]))
json.dump([(o[1],o[2]) for o in sel],open('sel.json','w'))
th=[]
for o in sel:
    im=cv2.imread(R+'%s/f_%04d.jpg'%(o[1],o[2]//2+1)); im=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA); cv2.putText(im,'%s:%d'%(o[1],o[2]),(5,18),0,.6,(0,255,255),2); th.append(im)
while len(th)%4: th.append(th[0]*0)
rows=[np.hstack(th[i:i+4]) for i in range(0,len(th),4)]; n=len(rows)
cv2.imwrite('pick0.jpg',np.vstack(rows[:n//2]),[1,88]); cv2.imwrite('pick1.jpg',np.vstack(rows[n//2:]),[1,88])
