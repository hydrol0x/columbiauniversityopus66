# rsswatch.py SECONDS CMD...: most and last resident memory of the morningside started by CMD
import subprocess,sys,time,os,glob
lim=float(sys.argv[1]); t=time.time(); p=subprocess.Popen(sys.argv[2:],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); pid=None; hwm=now=0; tr=[]
def kids(q):
    out=[q]
    for f in glob.glob('/proc/%d/task/*/children'%q):
        try: out+=[y for x in open(f).read().split() for y in kids(int(x))]
        except OSError: pass
    return out
while p.poll() is None and time.time()-t<lim:
    for q in kids(p.pid):
        try:
            if 'morningside' in open('/proc/%d/comm'%q).read():
                pid=q; s=open('/proc/%d/status'%q).read(); now=int(s.split('VmRSS:')[1].split()[0])>>10; hwm=int(s.split('VmHWM:')[1].split()[0])>>10; tr.append(now)
        except (OSError,IndexError): pass
    time.sleep(.25)
print('most %d MB, last %d MB, after %.0f s'%(hwm,now,time.time()-t))
if p.poll() is None and pid: os.kill(pid,15)
