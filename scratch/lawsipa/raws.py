# video_match: runs far.  raws.py VIEW ... : film frames with the lens removed, 2576 wide jpg
import sys,cv2,multiprocessing as mp
W='/tmp/claude-0/s/948675706019/scratchpad/lawsipa/'
A=sys.argv; import importlib.util; sp=importlib.util.spec_from_file_location('film',W+'film.py'); sys.argv=['x']; film=importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(film)
except SystemExit: pass
def one(q): f,s=film.view(q); i=film.film(f,s); cv2.imwrite(f'{W}r_{f}_{s}.jpg',cv2.resize(i,(2576,1449),interpolation=cv2.INTER_AREA),[1,88])
with mp.Pool(6) as p: p.map(one,A[1:])
