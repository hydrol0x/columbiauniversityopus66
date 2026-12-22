import cv2,sys,json
C='/tmp/claude-0/s/948675706019/scratchpad/chapelcourt/'
X0,Y0,X1,Y1,f=[float(v) for v in sys.argv[2:7]]; a=cv2.imread(C+'aer_main.jpg'); k=12
c=a[int((70-Y1)*k):int((70-Y0)*k), int((X0-15)*k):int((X1-15)*k)]; c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC); s=k*f
d=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/assets/world/features.json')) if len(sys.argv)>7 else None
for x in range(int(X0//5*5+5),int(X1),5): X=int((x-X0)*s); cv2.line(c,(X,0),(X,c.shape[0]),(0,255,255),1); cv2.putText(c,str(x),(X+2,12),0,.45,(0,255,255),1)
for y in range(int(Y0//5*5+5),int(Y1),5): Y=int((Y1-y)*s); cv2.line(c,(0,Y),(c.shape[1],Y),(0,255,0),1); cv2.putText(c,str(y),(2,Y-2),0,.45,(0,255,0),1)
cv2.imwrite(C+sys.argv[1],c); print(c.shape)
