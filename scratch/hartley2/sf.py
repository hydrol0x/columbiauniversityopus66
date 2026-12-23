# sf.py NAME T0 T1 anchors(comma) [model] : the trees helper's film-motion solver with my folders
import sys,json,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees'); os.environ['OPENBLAS_NUM_THREADS']='2'
import sfm
H='/tmp/claude-0/s/948675706019/scratchpad/hartley2'; sfm.B=H; sfm.W=H+'/sfw'; os.makedirs(sfm.W,exist_ok=True)
a=sys.argv; P=json.load(open(H+'/anch.json')); json.dump({s.split(':')[0]:P[s.split(':')[0]] for s in a[4].split(',')},open(sfm.W+'/poses_mine.json','w'))
sfm.SG.update({q.split(':')[0]:float(q.split(':')[1]) for q in a[4].split(',') if ':' in q})
sfm.run(a[1],float(a[2]),float(a[3]),10,model='model' in a)
