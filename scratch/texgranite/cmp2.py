from gl import *
import unwrap as U
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
R={168:(0,170,640,330),188:(150,205,640,270),216:(210,240,520,355),256:(395,260,635,350),254:(400,285,640,355),264:(0,230,300,350)}
if __name__=='__main__':
    m=campus(); a=[]
    for s in map(int,sys.argv[2].split(',')):
        cam=U.K[str(s)]; f=U.frame(s); c,h=render(m,cam); x0,y0,x1,y1=R[s]; F=lin(f[...,::-1]/255.)[y0:y1,x0:x1]; G=c[y0:y1,x0:x1]; w=h[y0:y1,x0:x1]>.99; L=np.array([.3,.59,.11]); k=np.median(F[w]@L)/np.median(G[w]@L)
        q=lambda X:np.percentile(np.log(X[w]@L+1e-4)-np.log(np.median(X[w]@L)),(5,20,80,95)).round(2); r=F[w].mean(0)/F[w].mean(0)@L if False else F[w].mean(0)/(F[w].mean(0)@L); g=G[w].mean(0)/(G[w].mean(0)@L); print(s,'film lum pct',q(F),'ours',q(G),'colour film/ours',(r/g).round(3))
        z=640/(x1-x0); v=lambda i:cv2.resize(i[y0:y1,x0:x1],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); a.append(np.hstack([v(f),v(show(c,k))]))
    cv2.imwrite(sys.argv[1],np.vstack(a))
