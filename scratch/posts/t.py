import subprocess,numpy as np,cv2
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
for s in (124,544,1284,2160):
    t0=s-2.5; p=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t','5','-i',V,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; A=np.frombuffer(p,np.uint8).reshape(-1,360,640,3).astype(np.int16)
    f=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)).astype(np.int16); d=np.abs(A-f).mean((1,2,3)); i=d.argmin(); print(s,i,len(A),'offset',t0+i/29.97-s,d[i])
