# film crop with pixel grid: gr.py OUT SEC U V W H [step]
import sys,cv2,subprocess
o,s,U,V,W,H=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); st=int(sys.argv[7]) if len(sys.argv)>7 else 100
subprocess.run(['python3','/tmp/claude-0/s/948675706019/scratchpad/film.py','raw',o,'tour:'+s,str(U),str(V),str(W),str(H)],stdout=subprocess.DEVNULL)
i=cv2.imread(o); k=i.shape[1]/W
f=min(1920/W,1500/H); i=cv2.resize(i,(int(W*f),int(H*f)))
for u in range((U//st+1)*st,U+W,st): x=int((u-U)*f); cv2.line(i,(x,0),(x,i.shape[0]),(0,255,255),1); cv2.putText(i,str(u),(x+2,12),0,.42,(0,255,0),1)
for v in range((V//st+1)*st,V+H,st): y=int((v-V)*f); cv2.line(i,(0,y),(i.shape[1],y),(0,255,255),1); cv2.putText(i,str(v),(2,y-2),0,.42,(0,255,0),1)
cv2.imwrite(o,i)
