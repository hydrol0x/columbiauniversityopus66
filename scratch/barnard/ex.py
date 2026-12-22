import cv2,sys
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
c=cv2.VideoCapture(V); print(c.get(3),c.get(4),c.get(5),c.get(7))
fps=c.get(5)
import os
os.makedirs('/tmp/claude-0/s/948675706019/scratchpad/barnard/fr',exist_ok=True)
def run(a,b,step):
    c.set(cv2.CAP_PROP_POS_FRAMES,int(a*fps)); n=int(a*fps)
    while n<=b*fps:
        ok,f=c.read()
        if not ok: break
        if (n-int(a*fps))%step==0: cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/barnard/fr/%07.2f.png'%(n/fps),f)
        n+=1
run(2270,2275,5); run(2280,2286,5); run(2293,2303,3); run(2313.5,2321,3)
