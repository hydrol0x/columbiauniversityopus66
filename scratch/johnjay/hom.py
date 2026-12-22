# plane pictures of the two street faces from the 2026 photograph: homography fitted to the corner lines and the storey rows
import numpy as np,cv2,glob
from scipy.optimize import least_squares
I=cv2.imread(glob.glob('/tmp/claude-0/s/948675706019/scratchpad/loc/img/nurses*23616r.jpg')[0]); Z1,HH=51.93,2.878
def fit(vert,cols,hor,n):
    # unknown image->plane homography G (t,z from u,v); vert: (u,v,t); cols: list of [(u,v,k)..]; hor: (u,v,name)
    names=sorted({h[2] for h in hor}); 
    def G(q,u,v): d=q[6]*(u-180)/100+q[7]*(v-60)/100+1; return (q[0]+q[1]*(u-180)/100+q[2]*(v-60)/100)/d,(q[3]+q[4]*(u-180)/100+q[5]*(v-60)/100)/d
    def res(q):
        r=[]; 
        for u,v,t in vert: r.append(G(q,u,v)[0]-t)
        for k,c in enumerate(cols):
            for u,v,row in c: a=G(q,u,v); r+= [a[0]-q[8+k],a[1]-(Z1+row*HH)]
        for u,v,nm in hor: r.append(G(q,u,v)[1]-q[8+len(cols)+names.index(nm)])
        return r
    s=least_squares(res,[0,8*(1 if n=='E' else -1),0,50,0,-8,0,0]+[8.]*len(cols)+[48.]*len(names),max_nfev=9000); q=s.x
    print(n,'rms m',np.sqrt(np.mean(np.square(s.fun))).round(3),'cols',q[8:8+len(cols)].round(2),dict(zip(names,q[8+len(cols):].round(2)))); return lambda u,v:G(q,u,v),q
E_,qe=fit([(177.8,0,0),(177.2,60,0),(176.2,150,0),(320.7,2,16.87),(320.5,60,16.87),(320,125,16.87),(358.7,160,23.81),(358.9,153,23.81)],[[(228.5,50.3,0),(229,14.8,1)],[(252.5,62.5,0),(253,29,1)],[(273.5,71.3,0),(274,39.7,1),(274.5,7,2)],[(291.7,78.5,0),(292.5,49.5,1),(293,19.2,2)]],[(190,70.6,'sb'),(313.7,110,'sb'),(190,65,'st'),(313.7,104.7,'st'),(200,103.7,'belt'),(282.5,125,'belt'),(313.7,131.2,'belt')],'E')
S_,qs=fit([(177.8,0,0),(177.2,60,0),(176.2,150,0),(54.2,5,11.74),(53,70,11.74)],[[(143,36.3,0),(144,-3,1)],[(114.5,39,0),(115,1.5,1)],[(86.5,42.2,0),(87,4.5,1)]],[(166,99.4,'belt'),(107.5,102.2,'belt'),(166,62,'st'),(64,69.5,'st'),(166,67,'sb'),(64,75,'sb')],'S')
def show(G,pts,n): print(n,[(p,tuple(np.round(G(*p),2))) for p in pts])
show(E_,[(207,131),(243.5,137),(283.5,145),(306,149),(331.5,154),(346.5,157),(200,148),(214.5,148),(277,158),(290.5,161.5),(300,161),(312,164),(326.5,164),(336,167),(342.5,167),(351.5,168.5),(283,195),(306,196),(207,192),(243,195),(190,115),(190,122.5),(190,195),(260,197)],'E pts')
show(S_,[(146.5,127),(110.5,128),(158,140),(135,140),(119.5,140),(101,140),(146,190),(166,103),(166,119),(166,123),(166,195),(125,196),(93,142)],'S pts')
def rect(G,q,t0,t1,z0,z1,ppm,flip):
    # invert numerically
    d=np.array([[q[1]/100,q[2]/100,q[0]-1.8*q[1]-.6*q[2]],[q[4]/100,q[5]/100,q[3]-1.8*q[4]-.6*q[5]],[q[6]/100,q[7]/100,1-1.8*q[6]-.6*q[7]]]); 
    W=int((t1-t0)*ppm);H=int((z1-z0)*ppm); A=np.array([[ -1/ppm if flip else 1/ppm,0,t1 if flip else t0],[0,-1/ppm,z1],[0,0,1]]); M=np.linalg.inv(d)@A
    return cv2.warpPerspective(I,M,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP)
def ruler(im,t0,z1,ppm,flip,t1):
    h,w=im.shape[:2]
    for k in range(int(np.ceil(t0)),int(t1)+1): x=int(((t1-k) if flip else (k-t0))*ppm); cv2.line(im,(x,0),(x,h if k%5==0 else 8),(0,255,255),1); cv2.putText(im,str(k),(x+2,18),0,.4,(0,255,0),1)
    for z in range(int(z1-h/ppm)+1,int(z1)+1): y=int((z1-z)*ppm); cv2.line(im,(0,y),(w if z%5==0 else 8,y),(0,255,255),1); cv2.putText(im,str(z),(10,y+4),0,.4,(0,255,0),1)
    return im
if __name__=='__main__':
    cv2.imwrite('re.jpg',ruler(rect(E_,qe,-.5,25,38.5,58,55,False),-.5,58,55,False,25)); cv2.imwrite('rs.jpg',ruler(rect(S_,qs,-.5,18,38.5,56,70,True),-.5,56,70,True,18))
