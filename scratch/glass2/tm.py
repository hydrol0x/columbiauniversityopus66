import subprocess,time,os
for v in ('PICS','NOPICS'):
    a=time.time(); e=dict(os.environ,__GL_SHADER_DISK_CACHE='0',QUICK='5'); e[v]='1'; r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1920x1080x24','./build/morningside','--bench','--tex','1024','--size','1920','1080'],env=e,capture_output=True,text=True); print(v,'whole run %.0f s'%(time.time()-a),'load',open('/proc/loadavg').read().split()[0],[l for l in (r.stdout+r.stderr).split('\n') if 'pictures' in l],flush=True)
