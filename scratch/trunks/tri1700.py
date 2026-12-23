import sys; sys.argv=['film.py']; S='/tmp/claude-0/s/948675706019/scratchpad/'; exec(open(S+'film.py').read().split("if __name__")[0]); lens('tour'); size(3840,2160)
def ray(s,x,y): 
    c=cam('tour',str(s)); r=np.array([(x-v.W/2)/v.focal(c[5]),(y-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def und(s,x,y): # raw pixel -> undistorted: film() shows undistorted; crops of raw frames need this, approximate by searching
    f=v.focal(v.FOV); return x,y
def meet(q):
    A=np.zeros((3,3));b=np.zeros(3)
    for s,x,y in q: o,d=ray(s,x,y); P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    p=np.linalg.solve(A,b); return p,[np.linalg.norm(np.cross(p-ray(*k)[0],ray(*k)[1])) for k in q]
