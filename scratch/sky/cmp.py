import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; 
def film(s):
    p=S+f'full/{s}.png'
    if os.path.exists(p): return cv2.imread(p)[:,:640]
    return cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg')
def sheet(out,secs,dirs=('before','after'),w=640,q=88):
    rows=[]
    for s in secs:
        r=[film(s)] if s[0].isdigit() else []
        for d in dirs: r.append(cv2.imread(S+f'sky/{d}/{s}.jpg'))
        r=[cv2.resize(x,(w,w*9//16),interpolation=cv2.INTER_AREA) for x in r]
        cv2.putText(r[0],s,(8,24),0,.7,(0,0,255),2); rows.append(np.hstack(r))
    cv2.imwrite(S+'sky/'+out,np.vstack(rows),[1,q])
def stats(secs,d):
    for s in secs:
        z=np.load(S+f'full/{s}.npz')['z'] if os.path.exists(S+f'full/{s}.npz') else None
        if z is None: continue
        m=cv2.erode((z==0).astype(np.uint8),np.ones((9,9)))>0; 
        if m.sum()<3000: continue
        f=film(s)[:,:,::-1].astype(float); r=cv2.resize(cv2.imread(S+f'sky/{d}/{s}.jpg'),(640,360),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(float); g=cv2.erode((z!=0).astype(np.uint8),np.ones((9,9)))>0
        fm=lambda a:'(%3.0f,%3.0f,%3.0f)'%tuple(a.mean(0)); L=lambda a:a@[.2126,.7152,.0722]
        print(s,'sky%%%3.0f'%(m.mean()*100),'film',fm(f[m]),'sd%5.1f'%L(f[m]).std(),'|',d,fm(r[m]),'sd%5.1f'%L(r[m]).std(),'| ground film',fm(f[g]),'ours',fm(r[g]))
if __name__=='__main__':
    if sys.argv[1]=='stat': stats(sys.argv[3:],sys.argv[2])
    else: sheet(sys.argv[1],sys.argv[2:])
