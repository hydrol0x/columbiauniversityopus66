import sys,os,json,cv2,numpy as np
sys.path.insert(0,os.getcwd()+'/tools'); import video_match as V
P=json.load(open(os.environ['POSES'])); out=sys.argv[1]; pre=os.environ.get('PRE','overcast'); eng=V.Engine('/tmp/claude-0/s/948675706019/scratchpad/southwest/vm%d'%os.getpid(),tex=512,frames=6); rows=[]
G=json.load(open(sys.argv[0].replace('pairs.py','guess.json'))) if os.path.exists(sys.argv[0].replace('pairs.py','guess.json')) else {}
for s in sys.argv[2:]:
    cam=G.get(s) or P[s]; im=cv2.imread(f"{os.environ['FRAMES']}/f_{int(s)//2+1:04d}.jpg"); u=V.undistort(im,V.FOV,V.K1); w=eng.shot('p',np.array(cam),pre); cv2.putText(u,s,(8,24),0,.8,(0,0,255),2); rows.append(np.hstack([u,w.rgb]))
eng.close(); n=len(rows)
if n>3: 
    if n%2: rows.append(np.zeros_like(rows[0]))
    rows=[np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]
cv2.imwrite(out,np.vstack(rows),[1,92])
