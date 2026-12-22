import sys,re,html,os,numpy as np,cv2
src=open('tools/fetch_refs.py').read().split('def main')[0]; exec(src)
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
T=[]
for l in open(sys.argv[2]):
    u=html.unescape(l.strip()).split('?')[0]
    if not u: continue
    b=get(u); im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if b else None
    n=os.path.basename(u); print(n,None if im is None else im.shape,flush=True)
    if im is None: continue
    f='%02d.jpg'%len([q for q in os.listdir(out) if q[:2].isdigit()]); cv2.imwrite(f'{out}/{f}',im); open(f'{out}/index.txt','a').write(f'{f} {n}\n')
