# triangle count: runs build/morningside --gaps
import subprocess,os,sys
r=subprocess.run(['xvfb-run','-a','./build/morningside','--gaps'],env=dict(os.environ,MASONRY_STATS='1'),capture_output=True,text=True); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if any(k in l for k in ('noco','gaps:','1084477','Northwest','error'))))
