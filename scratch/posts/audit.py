# audit.py OUT DUMP [regex of lamps region x0 y0 x1 y1] : for each lamp up to 3 film crops with the model drawn in thin lines
import sys,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/'; S='/tmp/claude-0/s/948675706019/scratchpad/'
P=json.load(open(W+'poses_mine.json'));P.update(json.load(open(S+'posts/fix.json')))
H={'campus_lamp':5.10,'campus_lamp_b':4.2,'campus_lamp_c':4.2,'campus_lamp_bronze':3.41,'plaza_lamp':3.75}
x0,y0,x1,y1=map(float,sys.argv[3:7]); far=float(sys.argv[7]) if len(sys.argv)>7 else 26; nv=int(sys.argv[8]) if len(sys.argv)>8 else 3; rows=[]; Z=float(__import__('os').environ.get('Z','1')); TW,TH=int(240*Z),int(260*Z)
for l in open(sys.argv[2]):
    d=l.split()
    if d[0] not in H: continue
    x,y,z=map(float,d[1:4]); sc=float(d[5])
    if not(x0<x<x1 and y0<y<y1): continue
    c=[]
    for s,p in P.items():
        if not s.isdigit(): continue
        r=np.hypot(x-p[0],y-p[1])
        if r<4 or r>far: continue
        q=np.array([[x,y,z],[x,y,z+H[d[0]]*sc]],float); uv,zz=v.project(q,p,v.K1)
        if min(zz)<1 or not(30<uv[0][0]<610 and 0<uv[0][1]<358 and 2<uv[1][1]<330): continue
        c.append((r,s,uv))
    c.sort(key=lambda t:t[0]); sel=[]; 
    for t in c:
        if all(abs(int(t[1])-int(q[1]))>5 for q in sel): sel.append(t)
        if len(sel)>=nv: break
    if not sel: print('unseen',d[0],x,y); continue
    ims=[]
    for r,s,uv in sel:
        f=cv2.imread(S+'all/f_%04d.jpg'%(int(s)//2+1)); f=v.undistort(f,P[s][5],v.K1) if f.shape[1]==640 else cv2.resize(f,(640,360))
        h=abs(uv[0][1]-uv[1][1]); cy=(uv[0][1]+uv[1][1])/2; cx=(uv[0][0]+uv[1][0])/2; k=230*Z/(h*1.35); M=np.float32([[k,0,120*Z-k*cx],[0,k,130*Z-k*cy]]); im=cv2.warpAffine(f,M,(TW,TH),flags=cv2.INTER_CUBIC)
        a=(int(k*uv[0][0]+M[0,2])+0,int(k*uv[0][1]+M[1,2])); b=(int(k*uv[1][0]+M[0,2]),int(k*uv[1][1]+M[1,2])); cv2.line(im,(a[0]-int(34*Z),a[1]),(a[0]+int(34*Z),a[1]),(0,255,255),1); cv2.line(im,(b[0]-int(34*Z),b[1]),(b[0]+int(34*Z),b[1]),(0,255,255),1); cv2.line(im,(a[0]-int(34*Z),a[1]),(b[0]-int(34*Z),b[1]),(0,255,255),1)
        cv2.putText(im,'%s r%.0f'%(s,r),(4,TH-6),0,.45,(255,255,0),1,cv2.LINE_AA); ims.append(im)
    while len(ims)<nv: ims.append(np.zeros((TH,TW,3),np.uint8))
    cv2.putText(ims[0],'%.1f,%.1f %s'%(x,y,d[0][11:] or 'A'),(4,14),0,.45,(0,255,0),1,cv2.LINE_AA); rows.append(np.hstack(ims))
n=max(1,(1440//(TW*nv))); 
while len(rows)%n: rows.append(np.zeros_like(rows[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(rows[i:i+n]) for i in range(0,len(rows),n)]),[1,90]); print(len(rows))
