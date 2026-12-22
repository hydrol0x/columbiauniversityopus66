import sys,subprocess
from PIL import Image
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
out=sys.argv[1]; cols=int(sys.argv[2]); T=[float(x) for x in sys.argv[3:]]
ims=[]
for i,t in enumerate(T):
    f='/tmp/claude-0/s/948675706019/scratchpad/agentB/f/_%s_%d.png'%(out.split('/')[-1],i); subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',V,'-frames:v','1',f]); ims.append(Image.open(f))
W=Image.new('RGB',(640*cols,360*((len(ims)+cols-1)//cols)))
for i,m in enumerate(ims): W.paste(m,((i%cols)*640,(i//cols)*360))
W.save(out,quality=92)
