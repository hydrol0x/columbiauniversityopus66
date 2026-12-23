# cm.py DIR IDS... : local only. photograph | ours by material, in the sun and in the shade
import sys,json,re,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; J=json.load(open(S+'ownphotos/list.json')); D=sys.argv[1]; ids=sys.argv[2:]; T='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a6fea89aec3864285/'
src=open(T+'src/world.h').read(); e=src[src.index('enum Mat'):]; e=re.sub(r'//.*','',e[e.index('{')+1:e.index('}')]); names=[]
for w in e.replace('\n',' ').split(','):
    w=w.strip()
    if not w or w=='M_LAYERS': continue
    names.append(w.split('=')[0].strip()[2:])
LUM=np.array([.2126,.7152,.0722]); s2l=lambda s:np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)
def lab(rgb): return cv2.cvtColor(rgb.astype(np.float32),cv2.COLOR_RGB2LAB)
def load(i,d=D):
    z=np.load(S+'skytime/'+d+'/p%s.npz'%i); o=cv2.imread(S+'skytime/'+d+'/p%s.jpg'%i)[...,::-1]/255.; H,W=o.shape[:2]; a=cv2.imread(S+'ownphotos/img/'+J[int(i)][1])[...,::-1]; h,w=a.shape[:2]
    fit=json.load(open(S+'skyphoto/allcams.json'))[str(int(i))]['fit']; p=np.zeros_like(o); m=np.zeros((H,W),bool)
    if fit=='w':
        if w/h<W/H: c=int(w*H/W); y=(h-c)//2; p=cv2.resize(a[y:y+c],(W,H),interpolation=cv2.INTER_AREA)/255.; m[:]=True
        else: nh=int(round(h*W/w)); y=(H-nh)//2; p[y:y+nh]=cv2.resize(a,(W,nh),interpolation=cv2.INTER_AREA)/255.; m[y:y+nh]=True
    else: k=H/h; a=cv2.resize(a,(int(w*k+.5),H),interpolation=cv2.INTER_AREA)/255.; wa=min(W,a.shape[1]); x=(a.shape[1]-wa)//2; x0=(W-wa)//2; p[:,x0:x0+wa]=a[:,x:x+wa]; m[:,x0:x0+wa]=True
    r=z['msr'].tobytes(); q=np.frombuffer(r,np.uint8,W*H*4,8+32).reshape(H,W,4); dep=np.frombuffer(r,np.float32,W*H,8+32+W*H*4).reshape(H,W); return z,o,p,m,q,dep
if __name__=='__main__':
    log=[l.split() for l in open(S+'skytime/'+D+'.log') if l.startswith('LIGHT')]; lst=[l.split() for l in open(S+'skytime/'+D+'.txt') if l.strip()]; gain={l[0][1:]:float(g[2]) for l,g in zip(lst,log)}
    for i in ids:
        z,o,p,m,q,dep=load(i); on=z['on'].astype(np.float32); off=z['off'].astype(np.float32); alb=z['alb'].astype(np.float32); L=on@LUM; Lo=off@LUM; sh=np.clip((L-Lo)/np.maximum(L,1e-6),0,1); t,iso,N=float(J[int(i)][5]),float(J[int(i)][6]),float(J[int(i)][7]); g=gain[i]
        K=.65*t*iso/(N*N*10)*1000/g; labp=lab(p); labo=lab(o); mat=q[...,0]; pl=s2l(p); print('photo',i,J[int(i)][0],'gain %.2f'%g,'sky q %.2f photo %.2f'%(np.median((L*K)[m&(dep==0)])*.18 if (m&(dep==0)).any() else 0,np.median((pl@LUM)[m&(dep==0)]) if (m&(dep==0)).any() else 0))
        for k in np.unique(mat[m&(dep>0)]):
            for nm,c in (('sun',sh>.5),('shade',sh<.06)):
                b=(m&(dep>0)&(dep<300)&(mat==k)&c).astype(np.uint8); b=cv2.erode(b,np.ones((3,3)))>0; n=b.sum()
                if n<600: continue
                a=np.median(labp[b],0); c2=np.median(labo[b],0); al=np.median(alb[b],0); f=lambda v:'%5.1f %5.1f %5.1f'%tuple(v)
                print('  %-14s %-5s %6d | photo Lab %s sp %4.1f | ours %s sp %4.1f | q %.3f photo %.3f | alb %.3f %.3f %.3f'%(names[k-1] if 0<k<=len(names) else str(k),nm,n,f(a),labp[b][:,0].std(),f(c2),labo[b][:,0].std(),np.median((L*K)[b])*.18,np.median((pl@LUM)[b]),*al))
