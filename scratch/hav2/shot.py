# shot.py VIEW ... : our own 4K picture of each view into c/o_FILM_SEC.png (the owner's photographs stay here, only the camera goes to the rented machine) (video_match, morningside)
import sys,os; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2'); import f2,film as F,cv2
F.size(3840,2160); e=F.v.Engine('/tmp/shot%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('FR',14)))
for q in A: f,s=F.view(q); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/hav2/c/o_%s_%s.jpg'%(f,s),e.shot('s',F.cam(f,s),F.preset(f,s)).rgb,[1,95])
e.close()
