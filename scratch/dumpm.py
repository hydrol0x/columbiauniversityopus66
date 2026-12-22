import os,sys,json,math,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as f; v=f.v
if __name__=='__main__':
    os.makedirs(S+'lens',exist_ok=True); film,part,n,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; P={int(k):w for k,w in json.load(open(S+f'refvid/{film}.poses.json')).items()}; e=v.Engine('/tmp/dm%d'%part); ss=sorted(P); ss=ss[::max(1,len(ss)//int(sys.argv[5]))][part::n]; D={}
    for s in ss:
        w=e.shot('p',P[s]); c=w.cam.copy(); c[3:5]=np.degrees(c[3:5]); c[6]=math.degrees(c[6]); p,q,_=v.match(w.rgb,f.pic(film,s))
        if len(p)<100: continue
        xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; g=(z>.5)&(z<400); D[f'P{s}']=v.unproject(p[g],z[g],c).astype(np.float32); D[f'u{s}']=q[g].astype(np.float32); D[f'c{s}']=c; D[f'i{s}']=w.id[yi,xi][g]; D[f'g{s}']=np.array(w.ground)
    e.close(); np.savez(f'{S}lens/{out}_{part}.npz',**D); print(part,len(D)//5)
