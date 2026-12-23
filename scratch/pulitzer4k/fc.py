# fc.py OUT VIEW,U,V,W,H,K ...  film crops stacked, each beside ours (tag h0) when 'o' is appended
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,cv2,numpy as np,os
TAG=os.environ.get('TAG','h0')
def c(q):
    v,U,V,W,H,K=q.split(',')[:6]; U,V,W,H=map(int,(U,V,W,H)); K=float(K); f,s=film.view(v); r=[film.film(f,s)]
    if q.endswith('o'): r.append(cv2.imread(f'../pz4k_r/{TAG}/{f}_{s}.jpg'))
    return np.hstack([cv2.copyMakeBorder(cv2.resize(a[V:V+H,U:U+W],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC),0,6,0,6,cv2.BORDER_CONSTANT) for a in r])
l=[c(q) for q in sys.argv[2:]]; w=max(i.shape[1] for i in l); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(i,0,0,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in l]),[1,90])
