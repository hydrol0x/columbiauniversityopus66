import sys,re,hashlib,os,urllib.parse,cv2,numpy as np
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a95c76ccbf10630c0/tools/fetch_refs.py').read().rsplit('main()',1)[0]; exec(src)
out='/tmp/claude-0/s/948675706019/scratchpad/refs/hamilton'; os.makedirs(out,exist_ok=True)
L="""2014 Columbia University Hamilton Hall entrance facade.jpg
Hamilton Hall, renamed "Hind's Hall".jpg
Hamiltonhall1.JPEG
Columbia University, NYC (June 2014) - 05.JPG
NYPD raiding Hind's Hall occupation of Hamilton Hall at Columbia University.jpg
Hind's Hall banner behind Hamilton statue.jpg
Hind's Hall banners.jpg
Hamiltonhall2.jpg
KIF 0050.JPG
Columbia University, NYC (June 2014) - 06.JPG
Columbia University, NYC (June 2014) - 03.JPG
Columbia University (6435262649).jpg
Columbia University 1910.jpg
Columbia Walk Panorama.jpg
ColumbiaCampusSunset.JPG
NYPD preparing to raid Hind's Hall occupation of Hamilton Hall at Columbia University.jpg
WSTM Headcases 0115.jpg""".split('\n')
for k,n in enumerate(L):
    f=f'{out}/{k:02d}.jpg'
    if os.path.exists(f): continue
    u=n.replace(' ','_'); h=hashlib.md5(u.encode()).hexdigest(); b=get(f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/'+urllib.parse.quote(u))
    im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if b else None
    if im is None: print('no',n,flush=True); continue
    if im.shape[1]>2400: im=cv2.resize(im,(2400,im.shape[0]*2400//im.shape[1]),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f,im); open(out+'/index.txt','a').write(f'{k:02d}.jpg  {n}\n'); print(k,n,im.shape,flush=True)
