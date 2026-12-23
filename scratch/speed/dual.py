# dual.py W H N [ROUNDS] A B:VAR=1: times builds /dev/shm/bin_A and _B by turns, smallest time per place and pass
import sys,subprocess,os,re
os.environ.update({'__GL_SHADER_DISK_CACHE_PATH':'/dev/shm/glcache','__GL_SHADER_DISK_CACHE_SIZE':'3000000000','__GL_SHADER_DISK_CACHE_SKIP_CLEANUP':'1'}); os.makedirs('/dev/shm/glcache',exist_ok=True)
W,H,N,R=sys.argv[1:5]; names=sys.argv[5:]; best={n:{} for n in names}; cpu={n:{} for n in names}; hd=None
for r in range(int(R)):
    for n in names:
        b,*ev=n.split(':'); D='/dev/shm/bin_'+b; e=dict(os.environ,VGL_READBACK='none',QUICK=N,**dict(x.split('=') for x in ev))
        t=subprocess.run(['xvfb-run','-a',os.getcwd()+'/build/bin_'+b,'--bench','--assets',D,'--size',W,H],env=e,capture_output=True,text=True); 
        for l in (t.stdout+t.stderr).split('\n'):
            if l.startswith('GPU ms'): hd=l
            m=re.match(r'^(.{15})((?:\s+[\d.]+){13}) \|\s*([\d.]+)\s+([\d.]+)$',l)
            if m:
                v=[float(x) for x in m.group(2).split()]; k=m.group(1).strip(); o=best[n].get(k); best[n][k]=v if o is None else [min(a,b) for a,b in zip(o,v)]
                c=[float(m.group(3)),float(m.group(4))]; o=cpu[n].get(k); cpu[n][k]=c if o is None else [min(a,b) for a,b in zip(o,c)]
print('%sx%s, smallest of %s rounds of %s frames; "all" is the sum of the smallest passes'%(W,H,R,N)); print('%-22s'%''+'    all '+hd[hd.index('all')+3:] if hd else 'no output')
tot={n:0 for n in names}
for k in best[names[0]]:
    for n in names:
        v=best[n].get(k)
        if v: s=sum(v[1:]); tot[n]+=s; print('%-14s%-8s%7.2f '%(k,n,s)+' '.join('%7.2f'%x for x in v[1:])+' | %.2f %.2f'%tuple(cpu[n][k]))
print('sum of places:',' '.join('%s %.2f'%(n,tot[n]) for n in names))
