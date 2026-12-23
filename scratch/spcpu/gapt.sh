S=/tmp/claude-0/s/948675706019/scratchpad; $S/spcpu/b.sh || exit 1; cp assets/world/caps.txt /dev/shm/caps0
python3 - $S <<'P'
import subprocess,sys,time,resource,os,hashlib
S=sys.argv[1]
for b in ("build/morningside",):
    t=time.time(); p=subprocess.Popen([b,'--assets',os.getcwd(),'--gaps'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); o=p.stdout.read(); _,st,ru=os.wait4(p.pid,0)
    print(b[-40:],'%.0f s, most %d MB'%(time.time()-t,ru.ru_maxrss>>10),hashlib.md5(open('assets/world/caps.txt','rb').read()).hexdigest(),hashlib.md5(o).hexdigest(),flush=True)
P
cp /dev/shm/caps0 assets/world/caps.txt
