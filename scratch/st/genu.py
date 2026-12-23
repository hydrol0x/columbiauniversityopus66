# undistorted film frames for al.sh (looks at the film like video_match.py)
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); sys.argv=['x']; import alv as A,cv2
for f,s in (('tour','234'),('tour','266'),('kid','206'),('feb21','248')): m=A.img(f,s); print(f,s,m.shape); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/st/u_%s%s.jpg'%(f,s),m,[1,92])
