import sys,json,os,subprocess,cv2,numpy as np
A='/tmp/claude-0/s/948675706019/scratchpad/avery'; args=sys.argv[1:]; sys.argv=['x']
from und import crop
W=960
# cmp.py TAG BIN SEC... : renders the seconds in one run and pairs them with the lens-corrected frames
def run(tag,binp,secs,extra=[]):
    P=json.load(open(os.environ.get('CPOSES',A+'/poses_fx.json'))); d=f'{A}/r_{tag}'; os.makedirs(d,exist_ok=True)
    L=[f's{s} overcast '+' '.join('%.4f'%v for v in P[str(s)]) for s in secs]+extra; open(d+'/list.txt','w').write('\n'.join(L)+'\n')
    subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24',binp,'--shots',d+'/list.txt',d,'--size',str(W),str(W*9//16),'--frames',os.environ.get('FR','8')],check=False,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT)
def pair(tag,s,box=(0,0,640,360),sc=1.5):
    r=None
    for e in ('.png','.jpg'):
        f=f'{A}/r_{tag}/s{s}{e}'
        if os.path.exists(f): r=cv2.imread(f)
    v=crop(s,*box,sc); u0,v0,u1,v1=[int(x*W/640) for x in box]; r=cv2.resize(r[v0:v1,u0:u1],(v.shape[1],v.shape[0]),interpolation=cv2.INTER_CUBIC); return np.hstack([v,r])
if __name__=='__main__':
    tag,binp=args[:2]; secs=[a for a in args[2:] if ' ' not in a]; run(tag,binp,secs,[a for a in args[2:] if ' ' in a])
