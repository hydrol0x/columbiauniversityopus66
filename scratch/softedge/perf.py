"""perf.py: milliseconds per pass with and without the edges (video_match, morningside, xvfb-run)"""
import subprocess,os,re,sys,collections
V=[('walk','-60 -106.5 43.4 5 -12 55'),('lawn','-41.4 -107.5 43.3 -40 -25 55'),('low','-33 57 48 60 -20 55'),('butler','0 -205 41.5 -90 -8 55'),('revson','128 -33.5 49.8 -87 -8 55'),('street','-128 -60 42.5 90 -10 55')]
import tempfile; d='/tmp/perf%d'%os.getpid(); os.makedirs(d,exist_ok=True)
sys.path.insert(0,'tools'); import video_match as v
for name,env in (('with',{}),('no edges',{'NOEDGES':'1'}),('no litter',{'NOLITTER':'1'})):
    p=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24','build/morningside','--tex','1024','--shots','-',d,'--size','2560','1440','--frames','24'],input=''.join(f'{n} overcast {c} 0\n' for n,c in V),env={**os.environ,'PASSTIME':'1',**env},capture_output=True,text=True,timeout=200); L=[l for l in (p.stderr+p.stdout).splitlines() if re.search(r'geom|gbuf|static|passes',l)]; print(name); print('\n'.join(l[:260] for l in L[-22:]),flush=True)
