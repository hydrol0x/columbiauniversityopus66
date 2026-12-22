import cv2,numpy as np,re
S='/tmp/claude-0/s/948675706019/scratchpad/texstreetj/shots/'; names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
for s in (1040,2226,2244,2256,2268):
    i=cv2.imread(S+f'{s:04d}.png'); n=np.load(S+f'{s:04d}.npz')['id']; n=(n[...,0] if n.ndim==3 else n).astype(int)-1; w=n.shape[1]; f,o=i[:,:w],i[:,w:w*2]; r=[]
    for m in ('M_ASPHALT','M_SIDEWALK'):
        q=cv2.erode((n==names.index(m)).astype(np.uint8),np.ones((7,7),np.uint8))>0; r+=[np.median(f[q],0)[::-1],np.median(o[q],0)[::-1]]
    print(s,'asphalt film',r[0],'ours',r[1],'| sidewalk film',r[2],'ours',r[3],'| asphalt/sidewalk linear: film %.2f ours %.2f'%((r[0][1]/r[2][1])**2.2,(r[1][1]/r[3][1])**2.2))
