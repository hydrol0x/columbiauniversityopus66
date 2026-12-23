import sys,glob,os,numpy as np; sys.path.insert(0,'tools'); import light_fit as F
from multiprocessing import Pool
D=sys.argv[1]
def one(f):
    s=int(os.path.basename(f)[:4]); c=D+'/al_%04d.npz'%s
    if os.path.exists(c): return
    n=np.load(f); film,seen=F.align(n['film'],n['rgb']); np.savez_compressed(c,f=film,s=seen)
if __name__=='__main__':
    L=[f for f in sorted(glob.glob(D+'/*.npz')) if 'al_' not in f]
    with Pool(3) as p: p.map(one,L,chunksize=1)
    print(len(glob.glob(D+'/al_*.npz')))
