import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
o=rect('feb21',720,(37.05,173.42),0,3.1,4.95,55.0,56.4,1.6,0); cv2.imwrite(S+'mudd4k/b1.jpg',o)
g=rect('feb21',720,(37.05,173.42),0,3.2,4.85,54.0,58.6,2.,0,label=False).astype(float).mean(2); r=g.mean(1)-g.mean(); f=abs(np.fft.rfft(r*np.hanning(len(r)))); k=np.arange(len(f)); lo=30; j=lo+f[lo:120].argmax(); print('course cm',100*4.6/j, [(round(100*4.6/i,2),int(f[i])) for i in range(j-3,j+4)])
g=rect('kid',1160,(37.05,173.42),0,6.6,8.2,57.2,61.8,2.,0,label=False).astype(float).mean(2); r=g.mean(1)-g.mean(); f=abs(np.fft.rfft(r*np.hanning(len(r)))); j=lo+f[lo:120].argmax(); print('kid course cm',100*4.6/j)
im=rect('feb21',720,(37.05,173.42),0,3.2,4.85,54.0,58.6,2.,0,label=False); print('mean BGR',im.reshape(-1,3).mean(0))
