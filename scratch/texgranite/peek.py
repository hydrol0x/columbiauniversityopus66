import sys,json,io,concurrent.futures as cf
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec'; sys.path.insert(0,W+'/tools'); S='/tmp/claude-0/s/948675706019/scratchpad/'
import fetch_scans as F, numpy as np, cv2
from PIL import Image, ImageFile; ImageFile.LOAD_TRUNCATED_IMAGES=True; Image.MAX_IMAGE_PIXELS=None
for r in json.load(open(S+'texgranite/src/index.json')): F.IDX.setdefault(r['name'],r)
def one(n):
    try:
        b=F.grab(n,'basecolor',2600000); im=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')); g=im.reshape(im.shape[0],-1).std(1); k=int(np.argmax(g==0)) if (g==0).any() else im.shape[0]; k=max(k-2,1); cv2.imwrite(S+f'texgranite/peek/{n}.jpg',im[:min(k,1400),:2000,::-1]); return n,im.shape,k
    except Exception as e: return n,repr(e)[:80]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,sys.argv[1:]): print(r,flush=True)
