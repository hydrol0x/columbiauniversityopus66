import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,numpy as np; v=F.v; F.size(2000,1125)
C=json.load(open('phcams.json'))
def ray(n,u,q):
    c=np.array(C[n]); o=c[:3]; P=[]
    # numeric: solve direction by least squares from project
    from scipy.optimize import least_squares
    y0=np.radians(c[3]); p0=np.radians(c[4])
    f=lambda a:(v.project((o+np.array([np.cos(a[1])*np.cos(a[0]),np.cos(a[1])*np.sin(a[0]),np.sin(a[1])]))[None],c)[0][0]-[u,q])
    a=least_squares(f,[y0,p0]).x; return o,np.array([np.cos(a[1])*np.cos(a[0]),np.cos(a[1])*np.sin(a[0]),np.sin(a[1])])
def hit(n,u,q,ax,val): o,d=ray(n,u,q); return o+d*(val-o[ax])/d[ax]
def pj(n,p): return v.project(np.array(p,float)[None],np.array(C[n]))[0][0]
