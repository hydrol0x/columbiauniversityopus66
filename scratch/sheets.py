import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/full/'; sc={int(l.split()[0]):l.split()[1:] for l in open(S+'scores.txt')}; k=sorted(sc); n=int(sys.argv[1]); per=24; L=[]
for s in k[n*per:(n+1)*per]:
    i=cv2.resize(cv2.imread(S+f'{s:04d}.png'),(640,180),interpolation=cv2.INTER_AREA); cv2.putText(i,f"{s} {sc[s][0]} {sc[s][1]}",(4,14),0,.45,(0,255,255),1); L.append(i)
while len(L)%3: L.append(np.zeros_like(L[0]))
cv2.imwrite(S+f'sheet{n}.jpg',np.vstack([np.hstack(L[a:a+3]) for a in range(0,len(L),3)]),[1,88])
