from gl import *
import unwrap as U
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
if __name__=='__main__':
    out=sys.argv[1]; m=campus(); a=[]
    for s in map(int,sys.argv[2].split(',')):
        cam=U.K[str(s)]; f=U.frame(s); c,h=render(m,cam); 
        # brightness: median of the picture where our geometry stands
        w=(h>.99); k=np.median(lin(f[...,::-1]/255.)[w]@[.3,.59,.11])/np.median(c[w]@[.3,.59,.11]); g=show(c,k); g[h<.5]=60; a.append(np.hstack([f,g])); print(s,round(float(k),2))
    cv2.imwrite(out,np.vstack(a))
