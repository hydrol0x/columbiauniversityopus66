import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,cv2,numpy as np,pzfix
# pr.py OUT DIR VIEW U V W H K [h|v] top-left origin
o,d,v,U,V,W,H,K=sys.argv[1:9]; U,V,W,H=map(int,(U,V,W,H)); K=float(K); f,s=film.view(v); a=film.film(f,s); r=cv2.imread(f'../pz4k_r/{d}/{f}_{s}.jpg'); p=[cv2.resize(i[V:V+H,U:U+W],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC) for i in (a,r)]
cv2.imwrite(o,(np.hstack if W<H*1.45 else np.vstack)(p),[1,90])
